"""Returns, variance proxy and HAR-type regressors, with explicit timing.

Timeline (one row per trading day t):

    open_t ...... close_t | evening t: DECIDE | open_{t+1}: TRADE ...... open_{t+2}
                                              |<------- held: y_{t+1} ------->|

- y_t     = log((open_{t+1} + div_{t+1}) / open_t): open-to-open log return of day t,
            dividend added on its ex-date. Known only at open_{t+1}.
- gk_t    = Garman-Klass intraday variance from (open, high, low, close) of day t.
            Known at close_t.
- on_t    = squared overnight log return close_t -> open_{t+1} (dividend-adjusted).
            Known at open_{t+1}.
- proxy_t = gk_t + on_t: a noisy but (approximately) unbiased proxy of Var(y_t).
- x_t     = log(proxy_t): the series the HAR models forecast.

At the decision time (evening of day t) we know gk_t and every x_s with s <= t-1,
but NOT x_t (it needs open_{t+1}). So the regressors of row t are

    const, log gk_t, x_{t-1}, mean(x_{t-5..t-2}), mean(x_{t-21..t-6})

(HAR components do not overlap), and the target of row t is x_{t+1}, the log
variance proxy of y_{t+1}, the return the position decided at t will earn.
The target of row t becomes known at open_{t+2}, i.e. by the decision of row t+2.
`TARGET_DELAY = 2` encodes that rule; walk-forward code must respect it.

Optional overnight signal (US market). If `overnight` is given (a Series indexed
by trading date D holding information that is public before the opening auction
of day D, e.g. the S&P 500 return of the previous US session), the decision for
row t moves to the morning of day t+1, before its opening auction, and row t
gets z_t = overnight[D = date of row t+1] plus the regressors
    zabs = |z_t|,   zneg = max(-z_t, 0)      (size of the shock; extra for falls)
The trade is still filled at open_{t+1}, so TARGET_DELAY stays 2: the target of
row t needs open_{t+2}, which is only set by the opening auction of day t+2.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

TARGET_DELAY = 2  # target of row t is usable from the decision at row t + 2
PROXY_FLOOR = 1e-7  # daily variance floor (~0.03% daily vol) to keep log() finite
REGRESSORS = ["const", "g", "d", "w", "m"]
US_REGRESSORS = ["zabs", "zneg"]  # appended after REGRESSORS when an overnight signal is used
IV_REGRESSORS = ["iv"]  # appended after US_REGRESSORS when implied volatility is used


def garman_klass(o, h, l, c) -> np.ndarray:
    """Garman-Klass (1980) intraday variance: 0.5*ln(H/L)^2 - (2ln2-1)*ln(C/O)^2.
    Always >= 0 because |ln(C/O)| <= ln(H/L)."""
    hl = np.log(np.asarray(h) / np.asarray(l))
    co = np.log(np.asarray(c) / np.asarray(o))
    return 0.5 * hl**2 - (2.0 * np.log(2.0) - 1.0) * co**2


def build(
    prices: pd.DataFrame, overnight: pd.Series | None = None, implied: pd.Series | None = None
) -> pd.DataFrame:
    """Build the per-day table used by every model.

    Output columns:
      y, gk, on, proxy, x           (day-t quantities, see module docstring)
      const, g, d, w, m             (regressors known at the evening of day t)
      z, zabs, zneg                 (only if `overnight` is given; known before open_{t+1})
      iv                            (only if `implied` is given: implied log daily variance,
                                     a Series indexed by date whose row-t value is known
                                     at the close of day t)
      x_next, y_next, proxy_next    (target quantities for day t+1)
    """
    o, h, l, c = (prices[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    div = prices["dividend"].to_numpy(float)

    o_next = np.r_[o[1:], np.nan]
    div_next = np.r_[div[1:], np.nan]

    f = pd.DataFrame(index=prices.index)
    f["y"] = np.log((o_next + div_next) / o)
    f["gk"] = garman_klass(o, h, l, c)
    f["on"] = np.log((o_next + div_next) / c) ** 2
    f["proxy"] = f["gk"] + f["on"]
    f["x"] = np.log(np.maximum(f["proxy"], PROXY_FLOOR))

    x = f["x"]
    f["const"] = 1.0
    f["g"] = np.log(np.maximum(f["gk"], PROXY_FLOOR))
    f["d"] = x.shift(1)
    f["w"] = x.shift(2).rolling(4).mean()  # x_{t-5..t-2}
    f["m"] = x.shift(6).rolling(16).mean()  # x_{t-21..t-6}

    if overnight is not None:
        # value for the NEXT trading date (the session whose open we trade at)
        next_date = pd.Series(prices.index, index=prices.index).shift(-1)
        z = next_date.map(overnight.reindex(prices.index).to_dict())
        f["z"] = z.astype(float)
        f["zabs"] = f["z"].abs()
        f["zneg"] = np.maximum(-f["z"], 0.0)

    if implied is not None:
        f["iv"] = implied.reindex(prices.index).astype(float)

    f["x_next"] = x.shift(-1)
    f["y_next"] = f["y"].shift(-1)
    f["proxy_next"] = f["proxy"].shift(-1)
    return f


CC_REGRESSORS = ["const", "d", "w", "m"]  # close-to-close markets: no intraday part known before the trade


def true_range_gk(prev_close, high, low, close) -> np.ndarray:
    """Garman-Klass over the whole close-to-close period, with the previous close as
    the 'open' and the range widened to contain both closes:
        H' = max(H, C_prev, C),  L' = min(L, C_prev, C),
        0.5 ln(H'/L')^2 - (2 ln2 - 1) ln(C/C_prev)^2.
    Always >= 0. Uses no open price (unreliable for Vietnamese indices).
    A missing (NaN) high/low means "no trusted range": the range is then the two closes."""
    pc, h, l, c = (np.asarray(a, float) for a in (prev_close, high, low, close))
    hh = np.fmax(np.fmax(h, pc), c)  # fmax ignores NaN in h / l
    ll = np.fmin(np.fmin(l, pc), c)
    return garman_klass(pc, hh, ll, c)


def build_close(prices: pd.DataFrame, overnight: pd.Series | None = None) -> pd.DataFrame:
    """Per-day table for a market traded at the CLOSING auction (Vietnam, ATC).

    Timeline (one row per trading day t):

        close_t | evening t (or morning t+1): DECIDE | close_{t+1}: TRADE (ATC) ...... close_{t+2}
                                                      |<------------ held: y_{t+1} ------------>|

    - y_t     = log(close_{t+1} / close_t). Known at close_{t+1}, the trade time of row t
                (same role as the open-to-open return in `build`). Index level: no dividends.
    - proxy_t = true-range Garman-Klass of day t+1 (period close_t -> close_{t+1});
                a proxy of Var(y_t), known at close_{t+1}.
    - x_t     = log(proxy_t).
    At the decision of row t we know x_s for s <= t-1 (x_{t-1} needs close_t). Regressors:
        const, d = x_{t-1}, w = mean(x_{t-5..t-2}), m = mean(x_{t-21..t-6})
    (as in `build`, without the intraday term g). Target of row t: x_{t+1}, known at
    close_{t+2}, so TARGET_DELAY = 2 holds unchanged.

    `overnight` (optional): Series indexed by trading date D, public before trading on D
    (e.g. the S&P 500 return of the previous US session, known ~03:00-04:00 Hanoi). The
    decision of row t then moves to the morning of day t+1 (still before its ATC), and
    row t gets z_t = overnight[D = date of row t+1], zabs = |z_t|, zneg = max(-z_t, 0).

    Input columns: close, high, low (high/low of the trading day).
    """
    c, h, l = (prices[k].to_numpy(float) for k in ("close", "high", "low"))
    c_next = np.r_[c[1:], np.nan]
    h_next = np.r_[h[1:], np.nan]
    l_next = np.r_[l[1:], np.nan]

    f = pd.DataFrame(index=prices.index)
    f["y"] = np.log(c_next / c)
    f["proxy"] = true_range_gk(c, h_next, l_next, c_next)
    f["x"] = np.log(np.maximum(f["proxy"], PROXY_FLOOR))

    x = f["x"]
    f["const"] = 1.0
    f["d"] = x.shift(1)
    f["w"] = x.shift(2).rolling(4).mean()  # x_{t-5..t-2}
    f["m"] = x.shift(6).rolling(16).mean()  # x_{t-21..t-6}

    if overnight is not None:
        next_date = pd.Series(prices.index, index=prices.index).shift(-1)
        z = next_date.map(overnight.reindex(prices.index).to_dict())
        f["z"] = z.astype(float)
        f["zabs"] = f["z"].abs()
        f["zneg"] = np.maximum(-f["z"], 0.0)

    f["x_next"] = x.shift(-1)
    f["y_next"] = f["y"].shift(-1)
    f["proxy_next"] = f["proxy"].shift(-1)
    return f
