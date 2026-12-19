"""Australia: download, cache and clean daily OHLC data for STW.AX (SPDR S&P/ASX 200 ETF).

Data decisions (see method1_bayes_forgetting/README.md, "Giả định"):
- Prices (primary): Morningstar DatAnalysis Premium via UTS Library, daily
  unadjusted OHLC, exported manually to data/raw/STW_datanalysis_daily_unadjusted.csv
  (licensed; cannot be fetched automatically). Its blank rows on ASX holidays
  (2021-06-14, 2022-06-13: only a carried-forward close) are dropped.
- Prices (fallback / cross-check) and dividend column: Yahoo Finance via yfinance.
  Yahoo and DatAnalysis agree to within 0.005 on 3,377 of 3,392 common days
  (15 differ); on the two largest gaps (2013-08-30, 2019-08-05) NAV sides with
  DatAnalysis. Yahoo misses 2025-10-24.
- Sample starts 2013-07-01. Before 2013 the open price is often stale (equal to the
  previous close on 20-30% of days), 2009 has bad prints, and Yahoo has no STW
  dividends before 2013-06-24.
- Holiday stub rows (volume 0 and high == low) are dropped.
- Bars dated on/after the last complete Sydney trading day are dropped
  (an intraday download returns a partial bar for today).
- Duplicate dividends (same amount again within 20 days) are removed: Yahoo
  lists the 2024-09-27 distribution twice (also on 2024-09-30). Verified against
  the issuer's distribution history (SSGA), which has one payment.
- Dividends from the issuer (australia/reference/stw_distributions_ssga.csv)
  replace Yahoo's inside the periods it covers (SSGA_DIV_COVERAGE). Yahoo puts the
  2016-09-29 ex-date on 2016-09-30 and has a slightly wrong 2018-09 amount.
- Optional cross-check against the issuer's daily NAV file (navhist-au-en-stw.xlsx
  from ssga.com, saved as data/raw/STW_nav.xlsx): reports trading days missing on
  either side and days where close differs from NAV by more than 1%.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from core import PROJECT_ROOT

RAW_DIR = PROJECT_ROOT / "data" / "raw"
TICKER = "STW.AX"
SAMPLE_START = "2013-07-01"
# Australian split dates (holdout start is shared: core.splits.HOLDOUT_START)
WARMUP_END = pd.Timestamp("2015-06-30")
DEV_START = pd.Timestamp("2015-07-01")
SYDNEY = ZoneInfo("Australia/Sydney")
# ASX closing auction finishes ~16:12; give Yahoo time to publish the final bar.
DAY_COMPLETE_AFTER = time(18, 0)

COLUMNS = ["open", "high", "low", "close", "volume", "dividend"]


def download(ticker: str = TICKER, start: str = "2008-01-01") -> pd.DataFrame:
    """Download raw daily bars from Yahoo. Returns columns COLUMNS, DatetimeIndex."""
    import yfinance as yf

    raw = yf.download(ticker, start=start, auto_adjust=False, actions=True, progress=False)
    if raw.empty:
        raise RuntimeError(f"Yahoo returned no data for {ticker}")
    if isinstance(raw.columns, pd.MultiIndex):
        raw = raw.xs(ticker, axis=1, level=1)
    df = pd.DataFrame(
        {
            "open": raw["Open"],
            "high": raw["High"],
            "low": raw["Low"],
            "close": raw["Close"],
            "volume": raw["Volume"],
            "dividend": raw["Dividends"] if "Dividends" in raw else 0.0,
        }
    )
    df.index = pd.DatetimeIndex(df.index).tz_localize(None).normalize()
    df.index.name = "date"
    return df.astype(float)


def cache_path(ticker: str = TICKER) -> Path:
    return RAW_DIR / f"{ticker.replace('.', '_')}.csv"


def load(ticker: str = TICKER, refresh: bool = False) -> pd.DataFrame:
    """Load cached raw data, downloading it first if missing or refresh=True."""
    path = cache_path(ticker)
    if refresh or not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        download(ticker).to_csv(path)
    return pd.read_csv(path, index_col="date", parse_dates=True)


DATANALYSIS_PATH = RAW_DIR / "STW_datanalysis_daily_unadjusted.csv"


def load_datanalysis(path: Path = DATANALYSIS_PATH) -> tuple[pd.DataFrame, list[str]]:
    """Read the DatAnalysis 'Price History' CSV export (unadjusted, daily).
    Returns (bars with columns open/high/low/close/volume, dates of dropped blank rows)."""
    d = pd.read_csv(path)
    d.index = pd.DatetimeIndex(pd.to_datetime(d["Date"], format="%d/%m/%Y"), name="date")
    d = d.rename(columns={"Open": "open", "High": "high", "Low": "low", "Close": "close", "Volume": "volume"})
    d = d[["open", "high", "low", "close", "volume"]].apply(pd.to_numeric, errors="coerce").sort_index()
    blank = d[["open", "high", "low"]].isna().any(axis=1)
    return d[~blank], [x.strftime("%Y-%m-%d") for x in d.index[blank]]


def compare_bars(a: pd.DataFrame, b: pd.DataFrame, tol: float = 0.005) -> dict:
    """Day-by-day OHLC comparison of two bar tables (report only)."""
    lo, hi = max(a.index.min(), b.index.min()), min(a.index.max(), b.index.max())
    a, b = a.loc[lo:hi], b.loc[lo:hi]
    j = a.join(b, rsuffix="_b", how="inner")
    cols = ["open", "high", "low", "close"]
    gap = np.abs(j[cols].to_numpy() - j[[c + "_b" for c in cols]].to_numpy()).max(axis=1)
    fmt = lambda idx: [x.strftime("%Y-%m-%d") for x in idx]  # noqa: E731
    return {
        "days_compared": int(len(j)),
        "only_in_first": fmt(a.index.difference(b.index)),
        "only_in_second": fmt(b.index.difference(a.index)),
        "days_ohlc_differ": int((gap > tol).sum()),
        "max_abs_diff": float(gap.max()),
    }


def load_prices(source: str = "datanalysis", refresh: bool = False) -> tuple[pd.DataFrame, dict]:
    """Raw bars + dividend column from the chosen price source.

    source="datanalysis": DatAnalysis OHLC; dividends taken from Yahoo (then
    corrected by the SSGA table in clean()). source="yahoo": Yahoo only.
    Returns (raw table with COLUMNS, info dict for the trial log)."""
    yahoo = load(refresh=refresh)
    if source == "yahoo":
        return yahoo, {"price_source": "yahoo"}
    if source != "datanalysis":
        raise ValueError(f"unknown source {source!r}")
    bars, blanks = load_datanalysis()
    div = yahoo["dividend"]
    div = div[div > 0].loc[bars.index.min() : bars.index.max()]
    missing = div.index.difference(bars.index)
    if len(missing):
        raise ValueError(f"Yahoo dividend dates not in DatAnalysis index: {list(missing)}")
    out = bars.copy()
    out["dividend"] = 0.0
    out.loc[div.index, "dividend"] = div.to_numpy()
    info = {
        "price_source": "datanalysis",
        "file": DATANALYSIS_PATH.name,
        "dropped_blank_rows": blanks,
        "vs_yahoo": compare_bars(bars, yahoo[["open", "high", "low", "close", "volume"]]),
    }
    return out, info


def last_complete_day(now: datetime | None = None) -> pd.Timestamp:
    """Last Sydney calendar date whose daily bar is final."""
    now = (now or datetime.now(SYDNEY)).astimezone(SYDNEY)
    today = pd.Timestamp(now.date())
    return today if now.time() >= DAY_COMPLETE_AFTER else today - pd.Timedelta(days=1)


@dataclass
class CleanReport:
    """What clean() removed or flagged. Printed by the run script and logged."""

    n_raw: int = 0
    dropped_before_start: int = 0
    dropped_incomplete: int = 0
    dropped_holiday_stubs: list[str] = field(default_factory=list)
    ohlc_violations: list[str] = field(default_factory=list)
    spike_reversals: list[str] = field(default_factory=list)
    dropped_duplicate_dividends: list[str] = field(default_factory=list)
    dividend_overrides: list[dict] = field(default_factory=list)
    nav_check: dict | None = None
    n_clean: int = 0


def clean(
    df: pd.DataFrame,
    start: str = SAMPLE_START,
    last_day: pd.Timestamp | None = None,
    reference_dividends: bool = True,
) -> tuple[pd.DataFrame, CleanReport]:
    """Apply the documented cleaning rules. Never modifies prices silently:
    rows are either dropped (and listed in the report) or kept and flagged."""
    rep = CleanReport(n_raw=len(df))
    out = df.sort_index()

    keep = out.index >= pd.Timestamp(start)
    rep.dropped_before_start = int((~keep).sum())
    out = out[keep]

    if last_day is not None:
        keep = out.index <= last_day
        rep.dropped_incomplete = int((~keep).sum())
        out = out[keep]

    stub = (out["volume"] == 0) & (out["high"] == out["low"])
    rep.dropped_holiday_stubs = [d.strftime("%Y-%m-%d") for d in out.index[stub]]
    out = out[~stub]

    bad = (out["high"] < out[["open", "close"]].max(axis=1) - 1e-9) | (
        out["low"] > out[["open", "close"]].min(axis=1) + 1e-9
    )
    rep.ohlc_violations = [d.strftime("%Y-%m-%d") for d in out.index[bad]]

    # Flag (not drop) one-day spikes that fully reverse the next day: typical bad prints.
    r = np.log(out["close"]).diff()
    spike = (r.abs() > 0.07) & (r * r.shift(-1) < 0) & ((r + r.shift(-1)).abs() < 0.01)
    rep.spike_reversals = [d.strftime("%Y-%m-%d") for d in out.index[spike]]

    out = out.copy()
    out["dividend"] = out["dividend"].fillna(0.0)

    # Remove a dividend that repeats the previous one's amount within 20 days.
    div = out.loc[out["dividend"] > 0, "dividend"]
    dup = (div.index.to_series().diff().dt.days < 20) & np.isclose(div, div.shift(1))
    rep.dropped_duplicate_dividends = [d.strftime("%Y-%m-%d") for d in div.index[dup.to_numpy()]]
    out.loc[div.index[dup.to_numpy()], "dividend"] = 0.0

    if reference_dividends and SSGA_DIV_PATH.exists():
        out = apply_reference_dividends(out, rep)

    rep.n_clean = len(out)
    return out, rep


NAV_PATH = RAW_DIR / "STW_nav.xlsx"
SSGA_DIV_PATH = Path(__file__).resolve().parent / "reference" / "stw_distributions_ssga.csv"
# Periods for which the SSGA table is complete (see australia/reference/README.md).
SSGA_DIV_COVERAGE = [("2014-06-01", "2026-09-30")]


def apply_reference_dividends(
    prices: pd.DataFrame,
    rep: CleanReport,
    path: Path = SSGA_DIV_PATH,
    coverage: list[tuple[str, str]] = SSGA_DIV_COVERAGE,
) -> pd.DataFrame:
    """Inside each coverage period, replace the dividend column by the issuer's
    table. Every change is recorded in rep.dividend_overrides."""
    ref = pd.read_csv(path, parse_dates=["ex_date"]).set_index("ex_date")["amount"]
    out = prices.copy()
    for a, b in coverage:
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        in_period = (out.index >= a) & (out.index <= b)
        new = pd.Series(0.0, index=out.index[in_period])
        r = ref.loc[a:b]
        r = r[(r.index >= out.index.min()) & (r.index <= out.index.max())]  # allow truncated samples
        missing = r.index.difference(out.index)
        if len(missing):
            raise ValueError(f"SSGA ex-dates not in price index: {list(missing)}")
        new.loc[r.index] = r.to_numpy()
        old = out.loc[in_period, "dividend"]
        for d in old.index[~np.isclose(old.to_numpy(), new.to_numpy(), atol=1e-5)]:
            rep.dividend_overrides.append(
                {"date": d.strftime("%Y-%m-%d"), "yahoo": float(old[d]), "ssga": float(new[d])}
            )
        out.loc[in_period, "dividend"] = new.to_numpy()
    return out


def load_nav(path: Path = NAV_PATH) -> pd.Series | None:
    """Issuer NAV history (SSGA xlsx: 3 title rows, then Date | NAV | ...). None if absent."""
    if not path.exists():
        return None
    nav = pd.read_excel(path, header=3)
    nav["Date"] = pd.to_datetime(nav["Date"], format="%d-%b-%Y")
    return nav.set_index("Date")["NAV"].astype(float).sort_index()


def check_against_nav(prices: pd.DataFrame, nav: pd.Series, tol: float = 0.01) -> dict:
    """Compare Yahoo bars with the issuer's NAV dates and levels (report only)."""
    nav = nav.loc[prices.index.min() : prices.index.max()]
    joined = pd.concat([prices["close"], nav.rename("nav")], axis=1, join="inner")
    prem = joined["close"] / joined["nav"] - 1.0
    fmt = lambda idx: [d.strftime("%Y-%m-%d") for d in idx]  # noqa: E731
    return {
        "days_compared": int(len(joined)),
        "premium_median": float(prem.median()),
        "premium_std": float(prem.std()),
        "price_days_without_nav": fmt(prices.index.difference(nav.index)),
        "nav_days_missing_in_prices": fmt(nav.index.difference(prices.index)),
        "close_vs_nav_over_tol": {d: round(float(v), 4) for d, v in zip(fmt(prem.index[prem.abs() > tol]), prem[prem.abs() > tol])},
    }
