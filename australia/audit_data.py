"""Data audit for the Australian pipeline. Run after any data refresh:

    python australia/audit_data.py

Prints PASS / WARN / FAIL lines. Nothing is modified.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from australia import au_vix, data, rates, us_signal  # noqa: E402
from core import features, splits  # noqa: E402

results: list[tuple[str, str, str]] = []


def check(name: str, ok: bool, detail: str = "", warn_only: bool = False) -> None:
    status = "PASS" if ok else ("WARN" if warn_only else "FAIL")
    results.append((status, name, detail))


def main() -> int:
    raw, info = data.load_prices("datanalysis")
    p, rep = data.clean(raw, last_day=data.last_complete_day())
    # Everything below uses data up to the end of dev only: the holdout (2024+) must not be
    # inspected, even descriptively, before it is unsealed.
    p = p.loc[: splits.DEV_END]
    o, h, l, c = p["open"], p["high"], p["low"], p["close"]

    # ---------- 1. ASX price bars ----------
    check("prices: no missing OHLC", not p[["open", "high", "low", "close"]].isna().any().any())
    check("prices: all OHLC > 0", bool((p[["open", "high", "low", "close"]] > 0).all().all()))
    bad = (h < np.maximum(o, c) - 1e-9) | (l > np.minimum(o, c) + 1e-9)
    check("prices: low <= open,close <= high", not bad.any(), f"{int(bad.sum())} violations")
    check("prices: dates strictly increasing, unique", p.index.is_monotonic_increasing and p.index.is_unique)
    gaps = p.index.to_series().diff().dt.days
    long_gaps = gaps[gaps > 5]  # 5 days is normal: Easter (Good Friday + Easter Monday), Christmas + Boxing Day
    check("prices: no calendar gap > 5 days", long_gaps.empty, str(long_gaps.to_dict()))
    weekend = p.index.dayofweek >= 5
    check("prices: no weekend dates", not weekend.any(), str(list(p.index[weekend])))
    for d in ("12-25", "12-26", "01-01"):
        hit = [x.strftime("%Y-%m-%d") for x in p.index if x.strftime("%m-%d") == d]
        check(f"prices: no trading on {d}", not hit, str(hit))
    hl0 = (h == l)
    check("prices: days with high == low (no range)", hl0.sum() <= 3, f"{int(hl0.sum())}: {list(p.index[hl0].strftime('%Y-%m-%d'))}", warn_only=True)
    r = np.log(c).diff()
    big = r[r.abs() > 0.06]
    check("prices: close-to-close moves > 6% (inspect)", True, str({k.strftime('%Y-%m-%d'): round(v, 3) for k, v in big.items()}))
    yrs = p.groupby(p.index.year).size()
    check("prices: 245-256 trading days per full year", bool(yrs.iloc[1:-1].between(245, 256).all()), str(yrs.to_dict()))
    vs = info["vs_yahoo"]
    check("prices: DatAnalysis vs Yahoo OHLC differ on <= 20 days", vs["days_ohlc_differ"] <= 20, str(vs))

    # ---------- 2. Dividends ----------
    div = p.loc[p["dividend"] > 0, "dividend"]
    per_year = div.groupby(div.index.year).size()
    check("dividends: count per year (2 to 2015, 4 from 2017)", True, str(per_year.to_dict()))
    ref = pd.read_csv(data.SSGA_DIV_PATH, parse_dates=["ex_date"]).set_index("ex_date")["amount"]
    in_cov = div.loc["2014-06-01":"2023-12-31"]
    ref = ref.loc["2014-06-01":"2023-12-31"]
    check("dividends: equal SSGA table inside coverage", in_cov.index.equals(ref.index) and np.allclose(in_cov, ref),
          f"{len(in_cov)} vs {len(ref)}")
    yld = (div / c.reindex(div.index)).groupby(div.index.year).sum()
    # 2020: COVID dividend cuts (~2.6%); 2022: large June 2022 distribution (~7%). Both genuine (SSGA table).
    check("dividends: annual yield 2-8% (full years)", bool(yld.loc[2014:2023].between(0.02, 0.08).all()), str(yld.round(4).to_dict()))
    # price drop on ex-date should be close to the dividend on average
    gap_ex = (c.shift(1) - o).reindex(div.index)
    check("dividends: mean (prev close - open) on ex-date ~ dividend", True,
          f"mean drop {gap_ex.mean():.3f} vs mean dividend {div.mean():.3f}")

    # ---------- 3. Features ----------
    z = us_signal.overnight_signal(p.index, us_signal.load_us_close())
    iv, iv_info = au_vix.implied_log_variance(p.index, au_vix.load_axvi())
    f = features.build(p, overnight=z, implied=iv)
    check("features: gk >= 0", bool((f["gk"] >= -1e-15).all()))
    check("features: proxy floor never hit", int((f["proxy"] < features.PROXY_FLOOR).sum()) == 0)
    gk0 = (f["gk"] <= 1e-12).sum()
    check("features: days with gk == 0", gk0 <= 3, str(int(gk0)), warn_only=True)
    ann = np.sqrt(f["proxy"].mean() * 252)
    ann_y = f["y"].std() * np.sqrt(252)
    ratio = (f["y"] ** 2).mean() / f["proxy"].mean()
    # Known: the proxy is ~13% below mean(y^2) on average (heavy-tail days dominate mean(y^2)); see README "Giới hạn"
    check("features: mean(y^2)/mean(proxy) in [0.8, 1.25]", 0.8 <= ratio <= 1.25,
          f"ratio {ratio:.3f}; vol {ann:.3f} (proxy) vs {ann_y:.3f} (y)", warn_only=True)
    regs = features.REGRESSORS + features.US_REGRESSORS + features.IV_REGRESSORS
    nan_rows = f.loc[data.DEV_START:, regs].iloc[:-1].isna().any(axis=1).sum()  # last row has no next day
    check("features: no NaN regressors from dev start", nan_rows == 0, str(int(nan_rows)))

    # ---------- 4. US signal ----------
    us = us_signal.load_us_close()
    us_gap = us.loc["2013":"2023"].index.to_series().diff().dt.days  # 2012-10 Hurricane Sandy closure is before the sample
    check("US: no gap > 4 days in S&P 500 closes (2013+)", bool((us_gap.dropna() <= 4).all()), str(us_gap[us_gap > 4].to_dict()))
    check("US: |z| < 15%", bool((z.abs().dropna() < 0.15).all()), f"max {z.abs().max():.3f}")
    gap = np.log(o / c.shift(1))
    cz = {lag: z.corr(gap.shift(-lag)) for lag in (-1, 0, 1)}
    check("US: z_D explains ASX gap of D (not D+-1)", cz[0] > 0.4 and abs(cz[1]) < 0.1 and abs(cz[-1]) < 0.1, str({k: round(v, 3) for k, v in cz.items()}))

    # ---------- 5. A-VIX ----------
    v = au_vix.load_axvi()
    dv = np.log(v).diff().reindex(p.index)
    cc = np.log(c / c.shift(1))
    cv = {lag: dv.corr(cc.shift(-lag)) for lag in (-1, 0, 1)}
    check("A-VIX: moves with same-day ASX return (not next day)", cv[0] < -0.3 and abs(cv[1]) < 0.1, str({k: round(x, 3) for k, x in cv.items()}))
    check("A-VIX: all ASX days covered after ffill", iv_info["asx_days_still_missing"] == 0, str(iv_info))

    # ---------- 6. Cash ----------
    tri = rates.load_cash_tri()
    cash = rates.cash_return_next(p.index, tri)
    a = (1 + cash.loc["2016":"2016"]).prod() - 1
    check("cash: 2016 cash return ~ RBA cash rate (1.5-1.75%)", 0.013 < a < 0.019, f"{a:.4f}")
    check("cash: no negative daily cash return", bool((cash.dropna() >= -1e-12).all()))

    for status, name, detail in results:
        print(f"[{status}] {name}" + (f"  | {detail}" if detail else ""))
    n_fail = sum(s == "FAIL" for s, _, _ in results)
    print(f"\n{len(results)} checks: {n_fail} FAIL, {sum(s == 'WARN' for s, _, _ in results)} WARN")
    return 1 if n_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
