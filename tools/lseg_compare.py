"""Compare LSEG VN30 / VN-Index (daily, up to 2023-12-29) with the project's consolidated free data.

Run it yourself in your own terminal (not through the AI assistant):
    python tools/lseg_compare.py

Prints ONLY aggregate statistics: counts, shares, buckets of relative differences, correlations,
and counts per year. It never prints a price, a volume or the date of an individual disagreement.

Holdout safety: LSEG files list the newest date first and run to 2026. Each row's date cell is read
first; rows dated after 2023-12-29 are skipped before any other cell of that row is touched.
The DNSE VN-Index file is read the same way (line text checked for the date before parsing numbers).
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
CUT = pd.Timestamp("2023-12-29")
LSEG_DIR = ROOT / "data" / "raw" / "LSEG"
CONSOLIDATED = ROOT / "data" / "vn_c_dev" / "vn30_to_2023.csv"
DNSE_VNI = ROOT / "data" / "raw" / "vietnam" / "VNINDEX_dnse.csv"
WANT = ("Close", "Open", "High", "Low")
KNOWN_DAYS = {"2019-07-09": "CafeF low error (deviation 1)", "2021-02-01": "CafeF close error"}


def _as_date(v) -> pd.Timestamp | None:
    if v is None or v == "":
        return None
    try:
        return pd.Timestamp(pd.to_datetime(v, format="%d-%b-%Y")) if isinstance(v, str) else pd.Timestamp(v)
    except (ValueError, TypeError):
        return None


def read_lseg(path: Path) -> pd.DataFrame:
    """History table of an LSEG Price History export, rows dated <= CUT only."""
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    cols, rows = None, []
    for row in ws.iter_rows():
        first = row[0].value if row else None
        if cols is None:
            if isinstance(first, str) and first.strip().lower() == "exchange date":
                cols = {str(c.value).strip(): j for j, c in enumerate(row) if c.value is not None}
            continue
        d = _as_date(first)
        if d is None or d > CUT:  # skip holdout rows before touching any price cell
            continue
        rows.append({"date": d, **{k: row[cols[k]].value for k in WANT if k in cols}})
    wb.close()
    if cols is None:
        raise ValueError(f"{path.name}: 'Exchange Date' header not found")
    df = pd.DataFrame(rows).set_index("date").sort_index()
    return df.apply(pd.to_numeric, errors="coerce")


def read_dnse_vni(path: Path) -> pd.Series:
    """DNSE VN-Index closes <= CUT; each line's date is checked before its numbers are parsed."""
    out = {}
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        i_date, i_close = header.index("date"), header.index("close")
        for line in reader:
            d = pd.Timestamp(line[i_date][:10])
            if d > CUT:
                continue
            out[d] = float(line[i_close])
    return pd.Series(out).sort_index()


def rel_buckets(a: pd.Series, b: pd.Series) -> dict:
    r = (a / b - 1.0).abs().dropna()
    return {"n": len(r), "<=0.05%": f"{(r <= 5e-4).mean():.1%}", "0.05-0.5%": int(((r > 5e-4) & (r <= 5e-3)).sum()),
            "0.5-1%": int(((r > 5e-3) & (r <= 1e-2)).sum()), ">1%": int((r > 1e-2).sum()),
            ">1% by year": {int(y): int(k) for y, k in (r > 1e-2).groupby(r.index.year).sum().items() if k}}


def section(title: str) -> None:
    print(f"\n=== {title}")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lseg-dir", type=Path, default=LSEG_DIR)
    ap.add_argument("--consolidated", type=Path, default=CONSOLIDATED)
    ap.add_argument("--dnse-vni", type=Path, default=DNSE_VNI)
    a = ap.parse_args(argv)

    lv = read_lseg(a.lseg_dir / "VN30 INDEX.xlsx")
    li = read_lseg(a.lseg_dir / "VNI.xlsx")
    con = pd.read_csv(a.consolidated, index_col="date", parse_dates=["date"], float_precision="round_trip")
    con = con.loc[:CUT]
    if lv.index.max() > CUT or li.index.max() > CUT:
        raise RuntimeError("a row after the cut was kept; stopping")

    section("1. Calendar (VN30, consolidated sample from 2012-02-06)")
    lv_s = lv.loc[con.index.min():]
    only_con, only_lseg = con.index.difference(lv_s.index), lv_s.index.difference(con.index)
    print(f"consolidated days: {len(con)}   LSEG days: {len(lv_s)}   common: {len(con.index.intersection(lv_s.index))}")
    print(f"days only in consolidated: {len(only_con)} (by year {pd.Series(1, only_con).groupby(only_con.year).sum().to_dict()})")
    print(f"days only in LSEG: {len(only_lseg)} (by year {pd.Series(1, only_lseg).groupby(only_lseg.year).sum().to_dict()})")
    print(f"LSEG VN30 rows before 2012-02-06 (backfill, not used): {int((lv.index < con.index.min()).sum())}")

    j = con.join(lv, how="inner")
    section("2. Close: consolidated vs LSEG")
    print("all days:", rel_buckets(j["close"], j["Close"]))
    for st in ("consensus", "arbitrated", "single"):
        g = j[j["status"] == st]
        print(f"status {st}:", rel_buckets(g["close"], g["Close"]))
    for src in ("cafef", "vci", "dnse"):
        c = f"close_{src}"
        if c in j:
            print(f"source {src} vs LSEG:", rel_buckets(j[c], j["Close"]))

    section("3. High / low: consolidated vs LSEG (days where both exist)")
    print("high:", rel_buckets(j["high"], j["High"]))
    print("low:", rel_buckets(j["low"], j["Low"]))
    if "n_range_sources" in j:
        none = j[j["n_range_sources"] == 0]
        print(f"days where no free source passed the range filter: {len(none)}; LSEG has high/low on {int(none['High'].notna().sum())} of them")

    section("4. Known problem days (agreement only, no values)")
    for d, what in KNOWN_DAYS.items():
        t = pd.Timestamp(d)
        if t in j.index:
            r = j.loc[t]
            agree = {k: (bool(abs(r[c] / r[L] - 1) <= 5e-4) if pd.notna(r[L]) else None)
                     for k, c, L in (("close", "close", "Close"), ("high", "high", "High"), ("low", "low", "Low"))}
            print(f"{d} ({what}): consolidated agrees with LSEG within 0.05%: {agree}")
        else:
            print(f"{d} ({what}): not in both")

    section("5. Daily log returns (close-to-close) on common consecutive days")
    rc, rl = np.log(j["close"]).diff(), np.log(j["Close"]).diff()
    d = (rc - rl).abs().dropna()
    print(f"n={len(d)}   correlation={rc.corr(rl):.6f}   |diff|>0.1%: {int((d > 1e-3).sum())}   |diff|>1%: {int((d > 1e-2).sum())}")
    print(f"variance ratio consolidated/LSEG: {rc.var() / rl.var():.4f}")

    section("6. VN-Index: DNSE (used to arbitrate) vs LSEG")
    if a.dnse_vni.exists():
        dv = read_dnse_vni(a.dnse_vni)
        jj = pd.concat([dv.rename("dnse"), li["Close"].rename("lseg")], axis=1, join="inner")
        print("close:", rel_buckets(jj["dnse"], jj["lseg"]))
    else:
        print("DNSE VN-Index file not found")


if __name__ == "__main__":
    main()
