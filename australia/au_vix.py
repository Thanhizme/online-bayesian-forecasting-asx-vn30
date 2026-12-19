"""S&P/ASX 200 VIX (A-VIX, ASX code XVI): implied volatility of ASX 200 options.

Source: Yahoo Finance ^AXVI (no free official history: ASX publishes it in real
time only; DatAnalysis does not carry indices). Cached as data/raw/AXVI.csv.

Known Yahoo problems (checked 2026-11-19): one-day bad prints that reverse the
next day (e.g. 2018-06-04 = 7.39, the series minimum, then 12.01; 2024-06-26 =
7.80; 2024-11-07 = 7.61; 2020-03-12 = 22.98 on a -7% market day), and ~29 days
identical to the previous close. Pre-registered treatment (trial 3): use the
CAUSAL median of the last 3 available closes, which removes single-day bad prints
without using future data.

Timing: the A-VIX close of ASX date t is known after the close of day t, i.e.
before the decision for row t (made before the opening auction of t+1).
Regressor for row t: iv_t = log( (median3(AXVI)_t / 100)^2 / 252 ),
the implied daily variance on the same log scale as x.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from australia.data import RAW_DIR

VIX_TICKER = "^AXVI"
VIX_CACHE = RAW_DIR / "AXVI.csv"


def load_axvi(refresh: bool = False, start: str = "2008-01-01") -> pd.Series:
    if refresh or not VIX_CACHE.exists():
        import yfinance as yf

        raw = yf.download(VIX_TICKER, start=start, auto_adjust=False, progress=False)
        if raw.empty:
            raise RuntimeError("Yahoo returned no A-VIX data")
        close = raw["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        close.index = pd.DatetimeIndex(close.index).tz_localize(None).normalize()
        VIX_CACHE.parent.mkdir(parents=True, exist_ok=True)
        close.rename("close").rename_axis("date").to_csv(VIX_CACHE)
    return pd.read_csv(VIX_CACHE, index_col="date", parse_dates=True)["close"].astype(float).sort_index()


def implied_log_variance(asx_dates: pd.DatetimeIndex, axvi: pd.Series, max_ffill: int = 3) -> tuple[pd.Series, dict]:
    """iv_t for each ASX date (causal median of last 3 closes; forward-fill gaps up to max_ffill days)."""
    med = axvi.rolling(3, min_periods=1).median()
    aligned = med.reindex(med.index.union(asx_dates)).ffill(limit=max_ffill).reindex(asx_dates)
    raw_on_asx = axvi.reindex(asx_dates)
    info = {
        "asx_days_without_axvi_print": int(raw_on_asx.isna().sum()),
        "asx_days_still_missing": int(aligned.isna().sum()),
        "days_median_differs_gt_10pct": int((np.abs(med / axvi - 1) > 0.10).sum()),
    }
    iv = np.log((aligned / 100.0) ** 2 / 252.0)
    return iv.rename("iv"), info
