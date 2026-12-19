"""Overnight US signal for ASX decisions: S&P 500 return(s) known before the ASX open.

Timing. The US cash session of US date u closes at 16:00 New York time, which is
06:00-08:00 Sydney time on calendar date u+1 (depending on both daylight-saving
regimes). The ASX opening auction ends ~10:00-10:10 Sydney time. So for an ASX
trading date D, a US session u is public before D's opening auction iff u <= D-1.
It was NOT already public before the previous ASX opening auction (date P) iff
u >= P. Hence the new US information at the open of D is

    z_D = sum of S&P 500 log returns of US sessions u with P <= u <= D-1

Examples: Monday D (P = Friday): the US Friday session. Tuesday after an ASX
Monday holiday (P = Friday): US Friday + US Monday. A US holiday the day before
D: no new session, z_D = 0.

Source: Yahoo Finance index ^GSPC (daily close), cached in data/raw/GSPC.csv.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from australia.data import RAW_DIR

US_TICKER = "^GSPC"
US_CACHE = RAW_DIR / "GSPC.csv"


def load_us_close(refresh: bool = False, start: str = "2012-01-01") -> pd.Series:
    """Daily S&P 500 closes indexed by US trading date (cached)."""
    if refresh or not US_CACHE.exists():
        import yfinance as yf

        raw = yf.download(US_TICKER, start=start, auto_adjust=False, progress=False)
        if raw.empty:
            raise RuntimeError("Yahoo returned no S&P 500 data")
        close = raw["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        close.index = pd.DatetimeIndex(close.index).tz_localize(None).normalize()
        US_CACHE.parent.mkdir(parents=True, exist_ok=True)
        close.rename("close").rename_axis("date").to_csv(US_CACHE)
    s = pd.read_csv(US_CACHE, index_col="date", parse_dates=True)["close"].astype(float)
    return s.sort_index()


def overnight_signal(asx_dates: pd.DatetimeIndex, us_close: pd.Series) -> pd.Series:
    """z_D for every ASX date D (see module docstring). The first ASX date gets NaN."""
    us_ret = np.log(us_close).diff().dropna()
    us_dates = us_ret.index.values
    csum = np.r_[0.0, np.cumsum(us_ret.to_numpy())]  # csum[k] = sum of first k returns
    asx = pd.DatetimeIndex(asx_dates).sort_values()
    out = np.full(len(asx), np.nan)
    last_us = pd.Timestamp(us_dates[-1])
    next_us_bday = last_us + pd.offsets.BDay(1)  # first US weekday after the cached data
    for k in range(1, len(asx)):
        prev_d, d = asx[k - 1], asx[k]
        lo = np.searchsorted(us_dates, np.datetime64(prev_d), side="left")  # first u >= P
        hi = np.searchsorted(us_dates, np.datetime64(d), side="left")  # first u >= D, i.e. u <= D-1 below
        if lo == 0 and us_dates[0] > np.datetime64(prev_d):
            continue  # US history does not reach back far enough
        if next_us_bday <= d - pd.Timedelta(days=1):
            continue  # US cache may be missing sessions before D: unknown, not 0

        out[k] = csum[hi] - csum[lo]
    return pd.Series(out, index=asx, name="z")
