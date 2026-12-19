"""Convert LSEG Workspace "Price History" exports into tidy CSV files. Prints no price.

Run it yourself in your own terminal:
    python tools/lseg_clean.py

Input : data/raw/LSEG/*.xlsx (never modified)
Output: data/raw/LSEG/clean/<name>.csv           one row per trading day, oldest first
        data/raw/LSEG/clean/<name>.meta.json     source file SHA-256, title, RIC, interval, period,
                                                 export time, rows written / dropped
        data/raw/LSEG/clean/sealed/<name>_2024on.csv   ONLY for Vietnamese equity series
                                                 (VN30, VN-Index, E1VFVN30): rows after 2023-12-31.
                                                 Do not open before the VN holdout is opened.

Tidy format: column `date` (YYYY-MM-DD) then snake_case columns, e.g. open, high, low, close,
volume, turnover. FX files (Bid/Ask, no Close) also get `mid` = (bid + ask) / 2.
Rows whose price columns are all empty (e.g. weekend lines in the ETF export) are dropped and counted.
Quality checks (counts only, saved in the meta file): non-positive prices, close/open outside [low, high],
missing high/low, daily jumps above 7% (VN equity, the HOSE limit) or 5% (others), runs of unchanged
prices, calendar gaps over 7 days, weekend rows. For VN equity series they cover rows up to 2023 only.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "LSEG"
OUT = RAW / "clean"
SEALED = OUT / "sealed"
CUT = pd.Timestamp("2023-12-31")
# Vietnamese equity series whose 2024+ rows belong to the sealed VN holdout
SEAL_PATTERNS = ("VNI30", "VN30", ".VNI", "VNI.", "E1VFVN30")
PRICE_HINTS = ("open", "high", "low", "close", "bid", "ask", "trade_price")


def snake(name: str) -> str:
    s = re.sub(r"[^0-9a-zA-Z]+", "_", str(name).strip()).strip("_").lower()
    return {"exchange_date": "date", "chg": "pct_chg", "turnover_vnd": "turnover"}.get(s, s)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_export(path: Path) -> tuple[dict, pd.DataFrame]:
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    meta, cols, rows = {"lines": []}, None, []
    for row in ws.iter_rows(values_only=True):
        first = row[0] if row else None
        if cols is None:
            txt = str(first).strip() if first is not None else ""
            if txt.lower() == "exchange date":
                cols = [snake(c) if c is not None else None for c in row]
            elif txt and not any(ch.isdigit() for ch in txt[:1]) and len(meta["lines"]) < 8 and (
                    "|" in txt or txt.endswith("=") or txt.startswith(".") or txt.lower().startswith(("interval", "history period"))
                    or (" " not in txt and txt.isupper())):
                meta["lines"].append(txt)  # title, RIC, interval, history period (no prices)
            continue
        rows.append(row)
    wb.close()
    if cols is None:
        raise ValueError("'Exchange Date' header not found")
    keep = [i for i, c in enumerate(cols) if c]
    df = pd.DataFrame([[r[i] if i < len(r) else None for i in keep] for r in rows], columns=[cols[i] for i in keep])
    d = df["date"]
    df["date"] = pd.to_datetime(d, format="%d-%b-%Y", errors="coerce") if d.map(type).eq(str).any() else pd.to_datetime(d, errors="coerce")
    df = df[df["date"].notna()].copy()
    for c in df.columns.drop("date"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return meta, df


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats = {"rows_read": int(len(df))}
    df = df.sort_values("date")
    dup = int(df["date"].duplicated().sum())
    df = df.drop_duplicates("date", keep="last")
    price_cols = [c for c in df.columns if any(c.startswith(h) for h in PRICE_HINTS)]
    empty = df[price_cols].isna().all(axis=1) if price_cols else pd.Series(False, index=df.index)
    df = df[~empty]
    if "close" not in df and {"bid", "ask"} <= set(df.columns):
        df.insert(df.columns.get_loc("bid"), "mid", (df["bid"] + df["ask"]) / 2)
    bad_range = 0
    if {"high", "low"} <= set(df.columns):
        bad_range = int((df["high"] < df["low"]).sum())
    stats.update(duplicate_dates_dropped=dup, empty_price_rows_dropped=int(empty.sum()),
                 rows_written=int(len(df)), rows_with_high_below_low=bad_range)
    return df.reset_index(drop=True), stats


def _by_year(mask: pd.Series, dates: pd.Series) -> dict:
    s = mask.groupby(dates.dt.year).sum()
    return {int(y): int(k) for y, k in s.items() if k}


def quality_checks(df: pd.DataFrame, jump_limit: float) -> dict:
    """Counts only (and counts per year); never values or individual dates.
    jump_limit: |daily log change of the main price| above which a day is flagged."""
    q, d = {}, df["date"]
    main = "close" if "close" in df else "mid" if "mid" in df else None
    prices = [c for c in ("open", "high", "low", "close", "bid", "ask", "mid") if c in df]
    q["nonpositive_price_cells"] = int((df[prices] <= 0).sum().sum())
    if {"high", "low"} <= set(df.columns):
        hl = df["high"].notna() & df["low"].notna()
        for c in ("close", "open", "mid"):
            if c in df:
                out = hl & df[c].notna() & ((df[c] > df["high"] * (1 + 1e-9)) | (df[c] < df["low"] * (1 - 1e-9)))
                q[f"{c}_outside_high_low"] = int(out.sum())
                q[f"{c}_outside_high_low_by_year"] = _by_year(out, d)
        if main:
            miss = df[main].notna() & (df["high"].isna() | df["low"].isna())
            q["missing_high_or_low_with_price"] = int(miss.sum())
            q["missing_high_or_low_by_year"] = _by_year(miss, d)
    if main:
        p = df[main].where(df[main] > 0)
        r = np.log(p).diff().abs()
        jump = r > jump_limit
        q["jump_limit"] = jump_limit
        q["jumps_above_limit"] = int(jump.sum())
        q["jumps_by_year"] = _by_year(jump, d)
        same = p.diff().eq(0)
        run = same.groupby((~same).cumsum()).cumsum()  # length of the current run of unchanged prices
        q["unchanged_price_runs_5plus_days"] = int((run == 4).sum())  # a run reaches 5 equal prices
        q["unchanged_price_days"] = int(same.sum())
    gap = d.diff().dt.days
    q["gaps_over_7_calendar_days"] = int((gap > 7).sum())
    q["gaps_over_7_by_year"] = _by_year(gap > 7, d)
    q["weekend_rows"] = int((d.dt.weekday >= 5).sum())
    return q


def main() -> None:
    files = sorted(p for p in RAW.glob("*.xlsx") if not p.name.startswith("~$"))
    if not files:
        print(f"no .xlsx files in {RAW}")
        return
    OUT.mkdir(exist_ok=True)
    for p in files:
        name = re.sub(r"[^0-9A-Za-z]+", "_", p.stem).strip("_")
        try:
            meta, raw = read_export(p)
            df, stats = clean(raw)
        except Exception as e:  # error type only, never cell contents
            print(f"{p.name}: FAILED ({type(e).__name__})")
            continue
        seal = any(s.lower() in (p.stem + " " + " ".join(meta["lines"])).lower() for s in SEAL_PATTERNS)
        info = {"source_file": p.name, "source_sha256": sha256(p), "header_lines": meta["lines"],
                "columns": list(df.columns), **stats, "sealed_split": seal}
        if seal:
            SEALED.mkdir(exist_ok=True)
            open_part, sealed_part = df[df["date"] <= CUT], df[df["date"] > CUT]
            open_part.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
            sealed_part.to_csv(SEALED / f"{name}_2024on.csv", index=False, date_format="%Y-%m-%d")
            info.update(rows_in_clean_file=int(len(open_part)), rows_in_sealed_file=int(len(sealed_part)),
                        first_date=str(open_part["date"].min().date()), last_date_in_clean_file=str(open_part["date"].max().date()))
            where = f"clean/{name}.csv (to 2023) + clean/sealed/{name}_2024on.csv ({len(sealed_part)} rows, do not open)"
        else:
            df.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
            info.update(rows_in_clean_file=int(len(df)), first_date=str(df["date"].min().date()),
                        last_date=str(df["date"].max().date()))
            where = f"clean/{name}.csv"
        # quality checks: for sealed series only on the part up to 2023 (nothing about 2024+ is summarised)
        checked = df[df["date"] <= CUT] if seal else df
        info["quality_checks_scope"] = "rows up to 2023-12-31" if seal else "all rows"
        info["quality_checks"] = quality_checks(checked.reset_index(drop=True), 0.07 if seal else 0.05)
        (OUT / f"{name}.meta.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"{p.name} -> {where}")
        print(f"   columns: {list(df.columns)}")
        print(f"   rows read {stats['rows_read']}, written {stats['rows_written']}, empty-price rows dropped "
              f"{stats['empty_price_rows_dropped']}, duplicate dates dropped {stats['duplicate_dates_dropped']}, "
              f"high<low rows {stats['rows_with_high_below_low']}")
        print(f"   checks ({info['quality_checks_scope']}): {info['quality_checks']}")
    (SEALED / "README.txt").write_text(
        "Rows after 2023-12-31 of Vietnamese equity series (VN30, VN-Index, E1VFVN30).\n"
        "They belong to the sealed VN holdout: do not open these files before the holdout is opened.\n",
        encoding="utf-8") if SEALED.exists() else None


if __name__ == "__main__":
    main()
