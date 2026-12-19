"""Inspect the structure of LSEG Workspace "Price History" exports WITHOUT printing any price.

Run it yourself in your own terminal (not through the AI assistant):
    python tools/lseg_inspect.py

LSEG layout handled: a header block (title, RIC, interval, history period, statistics tables),
then a history table whose header row starts with "Exchange Date" (newest date first).

For every .xlsx / .csv file in data/raw/LSEG (or data/raw/lseg) it prints only:
- file name, sheet names, the title / RIC / interval / history-period lines of the header block;
- the row where the history table starts, its column NAMES and number of rows;
- the first date and the last date up to 2023-12-31, the number of rows after 2023-12-31
  (their dates are NOT printed), date order and duplicate dates;
- for each column, the share of empty cells (a count, not a value).
No price, rate, volume or other value is ever printed.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CUT = pd.Timestamp("2023-12-31")
FOLDERS = [ROOT / "data" / "raw" / "LSEG", ROOT / "data" / "raw" / "lseg"]
DATE_HEADERS = {"exchange date", "date", "trade date"}
META_PREFIXES = ("interval", "history period")


def header_info(raw: pd.DataFrame) -> tuple[list[str], int | None]:
    """Metadata lines (title, RIC, interval, period) and the index of the 'Exchange Date' header row."""
    meta, header_row = [], None
    first_col = raw.iloc[:, 0]
    for i, v in first_col.items():
        txt = str(v).strip() if pd.notna(v) else ""
        if txt.lower() in DATE_HEADERS:
            header_row = i
            break
        if i == 0 and txt:
            meta.append(f"title: {txt}")
        elif txt.lower().startswith(META_PREFIXES) or (txt.endswith("=") or (txt.startswith(".") and " " not in txt)):
            meta.append(txt)  # e.g. 'AUD=', '.VN30', 'Interval: Daily', 'History Period: ...'
        elif txt and " " not in txt and txt.isupper() and len(txt) <= 20:
            meta.append(f"code: {txt}")
    return meta, header_row


def parse_dates(s: pd.Series) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(s):
        return s
    d = pd.to_datetime(s, format="%d-%b-%Y", errors="coerce")
    if d.notna().mean() < 0.5:
        d = pd.to_datetime(s, errors="coerce", dayfirst=True)
    return d


def describe_table(tab: pd.DataFrame) -> None:
    date_col = tab.columns[0]
    dates = parse_dates(tab[date_col])
    tab = tab[dates.notna()]  # stop at notes / blank rows below the table
    dates = dates[dates.notna()]
    print(f"  columns: {[str(c) for c in tab.columns]}")
    print(f"  rows in history table: {len(tab)}")
    before = dates[dates <= CUT]
    after = int((dates > CUT).sum())
    if len(before):
        print(f"  first date: {before.min().date()}   last date up to 2023: {before.max().date()}   rows up to 2023: {len(before)}")
    else:
        print("  no rows on or before 2023-12-31")
    print(f"  rows after 2023-12-31: {after}" + ("   <-- holdout-period rows present" if after else ""))
    order = "newest first" if dates.is_monotonic_decreasing else "oldest first" if dates.is_monotonic_increasing else "NOT sorted"
    print(f"  date order: {order}   duplicate dates: {int(dates.duplicated().sum())}")
    empty = {str(c): f"{tab[c].isna().mean():.0%}" for c in tab.columns[1:]}
    print(f"  share of empty cells per column: {empty}")


def describe_sheet(raw: pd.DataFrame) -> None:
    meta, hdr = header_info(raw)
    for m in meta:
        print(f"  {m}")
    if hdr is None:
        print("  history table: 'Exchange Date' header NOT FOUND (tell the assistant the first-column labels only)")
        return
    print(f"  history table header at Excel row {hdr + 1}")
    tab = raw.iloc[hdr + 1:].copy()
    tab.columns = [str(c).strip() if pd.notna(c) else f"(blank {j})" for j, c in enumerate(raw.iloc[hdr])]
    tab = tab.loc[:, [c for c in tab.columns if not c.startswith("(blank")]]
    describe_table(tab.reset_index(drop=True))


def main() -> None:
    files = sorted({p.resolve() for f in FOLDERS if f.exists() for p in f.iterdir()
                    if p.suffix.lower() in (".xlsx", ".xls", ".csv") and not p.name.startswith("~$")})
    if not files:
        print("no .xlsx/.csv files found in data/raw/LSEG")
        return
    for p in files:
        print(f"\n=== {p.name}")
        try:
            if p.suffix.lower() == ".csv":
                describe_sheet(pd.read_csv(p, header=None, dtype=object))
            else:
                sheets = pd.read_excel(p, sheet_name=None, header=None)
                print(f"  sheets: {list(sheets)}")
                for sh, raw in sheets.items():
                    print(f"  -- sheet {sh!r}")
                    describe_sheet(raw)
        except Exception as e:  # report the error type only, never cell contents
            print(f"  could not read: {type(e).__name__}")


if __name__ == "__main__":
    main()
