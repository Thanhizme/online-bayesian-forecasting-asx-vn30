"""VN-C data access. The only real price file is data/vn_c_dev/vn30_to_2023.csv.

Public loaders take NO path and NO hash: they read the two pinned files and nothing else.
`_load*` / `_read_results` (private) take a path and a hash so that tests can use synthetic files.
Guards (all raise ValueError): wrong SHA-256 (checked on the raw bytes BEFORE parsing), unparsable dates (NaT),
unsorted or duplicate dates, ANY date after 2023-12-31 (also outcome_end), non-positive / NaN prices, low > high.
The one other real file VN-C may read is the frozen VN-A dev forecast table (descriptive comparison M1); it is
also pinned by SHA-256 (equal to data_sha256 for the same table in vietnam/method1_bayes_forgetting/holdout_plan.json).
Never touches data/raw.
"""

from __future__ import annotations

import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd

from core import PROJECT_ROOT

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
DEV_FILE = PROJECT_ROOT / "data" / "vn_c_dev" / "vn30_to_2023.csv"
DEV_SHA256 = "69c631edb5b169b5ba85e97a029d1ea8b940975dd418eebdb0dbbd9644306e8a"
VN_A_FILE = PROJECT_ROOT / "data" / "frozen_vn_a" / "vn_a_forecasts_dev_daily.csv"
VN_A_SHA256 = "0f9fef8656d3dd8a65e431ea1b3dabcfddb263795301c7692112d20f21a8185e"
LAST_ALLOWED = pd.Timestamp("2023-12-31")


def _read_verified(path: Path | str, expected_sha256: str) -> bytes:
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256:
        raise ValueError(f"SHA-256 mismatch for {path}: got {digest}")
    return raw


def _check_dates(s: pd.Series, name: str, strictly_increasing: bool) -> None:
    if s.isna().any():
        raise ValueError(f"{name}: unparsable date (NaT)")
    if (s > LAST_ALLOWED).any():
        raise ValueError(f"{name}: data after {LAST_ALLOWED.date()} refused (latest {s.max().date()})")
    if strictly_increasing and not s.is_monotonic_increasing:
        raise ValueError(f"{name}: dates not sorted")
    if strictly_increasing and s.duplicated().any():
        raise ValueError(f"{name}: duplicate dates")


def _to_dates(col: pd.Series) -> pd.Series:
    return pd.to_datetime(col, errors="coerce", format="%Y-%m-%d")


def _load(path: Path | str, expected_sha256: str) -> pd.DataFrame:
    """Private (tests): parse a price file after verifying its hash. Index = date, columns close/low/high."""
    raw = _read_verified(path, expected_sha256)
    df = pd.read_csv(io.BytesIO(raw), usecols=["date", "close", "low", "high"], dtype={"date": str})
    df["date"] = _to_dates(df["date"])
    _check_dates(df["date"], "price file", strictly_increasing=True)
    px = df[["close", "low", "high"]]
    if px.isna().any().any() or (px <= 0).any().any():
        raise ValueError("bad price table (NaN or non-positive price)")
    if (df["low"] > df["high"]).any():
        raise ValueError("bad price table (low > high)")
    return df.set_index("date")


def load_vn30() -> pd.DataFrame:
    """The pinned VN30 dev file (date index; close, low, high)."""
    return _load(DEV_FILE, DEV_SHA256)


def log_returns_pct(close: pd.Series) -> pd.Series:
    """y_t = 100 * log(C_t / C_{t-1}) (percent units inside the models); first row dropped.
    Scores are converted back to log-return units with `+ log(100)` (see PLAN section 8.10)."""
    return 100.0 * np.log(close / close.shift(1)).dropna()


def _load_vn_a(path: Path | str, expected_sha256: str | None) -> pd.DataFrame:
    raw = Path(path).read_bytes() if expected_sha256 is None else _read_verified(path, expected_sha256)
    df = pd.read_csv(io.BytesIO(raw), dtype={"date": str, "outcome_end": str})
    for c in ("date", "outcome_end"):
        df[c] = _to_dates(df[c])
        _check_dates(df[c], f"VN-A {c}", strictly_increasing=False)
    return df


def load_vn_a_forecasts() -> pd.DataFrame:
    """Frozen VN-A dev forecasts (M1, descriptive): pinned file, every date and outcome_end <= 2023-12-31."""
    return _load_vn_a(VN_A_FILE, VN_A_SHA256)


def _read_results(path: Path | str, date_cols=("date",), unique_on=("date",), sorted_within=None) -> pd.DataFrame:
    """Guarded reader for a CSV written by run.py: same date rules as the loaders (no NaT, nothing after 2023-12-31 in
    any date column), the key columns `unique_on` must be unique, and the first date column must be STRICTLY increasing
    within each group of `sorted_within` columns (default: the `unique_on` columns other than the date column; an empty
    tuple means the whole file is one group)."""
    df = pd.read_csv(path, dtype={c: str for c in date_cols})
    for c in date_cols:
        df[c] = _to_dates(df[c])
        _check_dates(df[c], f"{Path(path).name}:{c}", strictly_increasing=False)
    if unique_on and df.duplicated(list(unique_on)).any():
        raise ValueError(f"{Path(path).name}: duplicate rows for {list(unique_on)}")
    keys = [c for c in unique_on if c not in date_cols] if sorted_within is None else list(sorted_within)
    groups = df.groupby(keys, sort=False)[date_cols[0]] if keys else [(None, df[date_cols[0]])]
    for _, s in groups:
        if len(s) > 1 and not (s.diff().dropna() > pd.Timedelta(0)).all():
            raise ValueError(f"{Path(path).name}: {date_cols[0]} not strictly increasing within {keys or 'the file'}")
    return df


def read_results(name: str, date_cols=("date",), unique_on=("date",), sorted_within=None) -> pd.DataFrame:
    """Public: a results/ CSV by file name (no directory)."""
    if Path(name).name != name:
        raise ValueError("file name only")
    return _read_results(RESULTS / name, date_cols, unique_on, sorted_within)
