"""Australian cash return from the Reserve Bank of Australia (official source).

Table F1 "Interest rates and yields - money market", series FIRMMCTRI
"Cash Rate Total Return Index" (daily, from 2011): the value of money left
in overnight cash at the RBA cash rate. https://www.rba.gov.au/statistics/tables/
Cached as data/raw/RBA_F1.csv.

The cash leg of a position held from open_{t+1} to open_{t+2} earns
TRI(date_{t+2}) / TRI(date_{t+1}) - 1 (index value on or before each date).
"""

from __future__ import annotations

import io
import urllib.request

import numpy as np
import pandas as pd

from australia.data import RAW_DIR

RBA_F1_URL = "https://www.rba.gov.au/statistics/tables/csv/f1-data.csv"
RBA_CACHE = RAW_DIR / "RBA_F1.csv"
TRI_SERIES = "FIRMMCTRI"


def load_cash_tri(refresh: bool = False) -> pd.Series:
    if refresh or not RBA_CACHE.exists():
        req = urllib.request.Request(RBA_F1_URL, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            RBA_CACHE.parent.mkdir(parents=True, exist_ok=True)
            RBA_CACHE.write_bytes(r.read())
    lines = RBA_CACHE.read_text(encoding="utf-8-sig").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("Series ID"))
    df = pd.read_csv(io.StringIO("\n".join(lines[start:])))
    df = df.rename(columns={df.columns[0]: "date"})
    df["date"] = pd.to_datetime(df["date"], format="%d-%b-%Y")
    return df.set_index("date")[TRI_SERIES].astype(float).dropna().sort_index()


def cash_return_next(dates: pd.DatetimeIndex, tri: pd.Series) -> pd.Series:
    """For each row t: cash return over the holding period date_{t+1} -> date_{t+2}."""
    # forward-fill over weekends/holidays only (<= 5 rows); a stale cache gives NaN, not 0
    level = tri.reindex(tri.index.union(dates)).ffill(limit=5).reindex(dates)
    level[level.index > tri.index.max()] = np.nan
    nxt = level.shift(-1)  # TRI at date_{t+1}
    nxt2 = level.shift(-2)  # TRI at date_{t+2}
    return (nxt2 / nxt - 1.0).rename("cash_next")
