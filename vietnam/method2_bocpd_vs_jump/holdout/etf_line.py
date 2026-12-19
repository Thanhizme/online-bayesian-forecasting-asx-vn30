"""ETF line E1VFVN30 (HOLDOUT_PLAN §6.16): the VN-C signals applied to a tradable asset. Descriptive only: no test, not in the Holm family,
never in `vnc_forecast`. Source: the LSEG xlsx pinned in holdout_plan.json["etf"] (SHA-256). Local use only, aggregate numbers only.

Reader: openpyxl read_only. For every row the DATE cell (column 0) is read first; a row dated after the cut is skipped before any
other cell of it is indexed, so its price cell is never converted or even looked at by this code. (openpyxl itself decodes the cells of
a row when it yields it; a cell that openpyxl cannot decode at all would fail inside openpyxl, which this module cannot prevent.)
If the file is missing, its hash differs, or anything in the line fails, the line is dropped with a logged reason and the rest of the
holdout is unaffected (`build` never raises for that).
"""

from __future__ import annotations

import hashlib
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from core import backtest
from vietnam.method2_bocpd_vs_jump import economic

STRATEGIES = ("BOCPD-hyst", "JM-CV", "VT-A(R3)", "Mua-giữ ETF")


class EtfUnavailable(Exception):
    """The ETF line cannot be built (file missing, hash different, ...). The message is the logged reason."""


# ------------------------------------------------------------------ reading
def parse_date(v) -> pd.Timestamp | None:
    """A date cell: datetime/date, or text `dd-Mon-yyyy` / ISO. None if it is not a date (blank, footer text, number)."""
    if isinstance(v, datetime):
        return pd.Timestamp(v).normalize()
    if isinstance(v, date):
        return pd.Timestamp(v)
    if isinstance(v, str):
        s = v.strip()
        for fmt, n in (("%d-%b-%Y", 11), ("%Y-%m-%d", 10)):
            try:
                return pd.Timestamp(datetime.strptime(s[:n], fmt))
            except ValueError:
                pass
    return None


def scan_rows(rows, last: pd.Timestamp, close_name: str = "Close") -> tuple[pd.Series, dict]:
    """Close prices dated <= `last` from an iterable of row sequences (sheet rows). Column 0 is read first for every row; a row
    dated after `last` is skipped without indexing any other cell. Rows without a Close are dropped (weekend lines)."""
    last = pd.Timestamp(last)
    close_idx, closes = None, {}
    st = {"n_rows": 0, "n_after_cut_skipped": 0, "n_bad_date_rows": 0, "n_no_close": 0}
    for row in rows:
        st["n_rows"] += 1
        first = row[0] if len(row) else None
        if close_idx is None:  # header: the `Exchange Date` line; the lines above it are text
            if isinstance(first, str) and first.strip().lower() in ("exchange date", "date"):
                names = [str(c).strip().lower() if c is not None else "" for c in row]
                if close_name.lower() not in names:
                    raise ValueError(f"header has no {close_name} column")
                close_idx = names.index(close_name.lower())
            continue
        d = parse_date(first)
        if d is None:
            st["n_bad_date_rows"] += 1
            continue
        if d > last:  # decided on the date alone: the price cell of this row is not touched
            st["n_after_cut_skipped"] += 1
            continue
        v = row[close_idx] if close_idx < len(row) else None
        if v is None or (isinstance(v, str) and not v.strip()):
            st["n_no_close"] += 1
            continue
        c = float(v)
        if not np.isfinite(c) or c <= 0:
            raise ValueError(f"non-positive or non-finite Close on {d.date()}")
        if d in closes:
            raise ValueError(f"duplicate date {d.date()}")
        closes[d] = c
    if close_idx is None:
        raise ValueError("'Exchange Date' header not found")
    s = pd.Series(closes, dtype=float).sort_index().rename("close")
    s.index.name = "date"
    st["n_close"] = len(s)
    return s, st


def read_etf_close(path: Path, last: pd.Timestamp) -> tuple[pd.Series, dict]:
    from openpyxl import load_workbook

    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        return scan_rows(wb.worksheets[0].iter_rows(values_only=True), last)
    finally:
        wb.close()


def load_verified(root: Path, spec: dict, last: pd.Timestamp) -> tuple[pd.Series, dict]:
    """Hash check, then the read. Raises EtfUnavailable if the file is missing or its SHA-256 is not the pinned one."""
    p = Path(root) / spec["file"]
    if not p.exists():
        raise EtfUnavailable(f"file {spec['file']} not found")
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != spec["sha256"]:
        raise EtfUnavailable(f"SHA-256 of {spec['file']} differs from the plan ({h[:12]}... vs {spec['sha256'][:12]}...)")
    return read_etf_close(p, last)


# ------------------------------------------------------------------ mapping
def calendar(sig: pd.DataFrame) -> pd.DatetimeIndex:
    """The VN30 trading calendar implied by the signal table: every decision date and every outcome_end."""
    return pd.DatetimeIndex(sorted(set(sig["date"]) | set(sig["outcome_end"])))


def holding_returns(sig: pd.DataFrame, close: pd.Series) -> pd.Series:
    """ETF return of the holding period of each decision (index = decision date): log(C(outcome_end) / C(the day before outcome_end on
    the VN30 calendar)), with the ETF close forward-filled onto the VN30 calendar (last close on or before the day). NaN before the
    first ETF close."""
    cal = calendar(sig)
    cf = close.reindex(cal.union(close.index)).ffill().reindex(cal)
    pos = cal.get_indexer(pd.DatetimeIndex(sig["outcome_end"]))
    if (pos < 1).any():
        raise ValueError("an outcome_end is not on the calendar, or is its first day")
    num, den = cf.to_numpy()[pos], cf.to_numpy()[pos - 1]
    return pd.Series(np.log(num / den), index=pd.DatetimeIndex(sig["date"]), name="etf_ret")


def anomalies(r: pd.Series | np.ndarray, thr: float) -> np.ndarray:
    return np.abs(np.asarray(r, float)) > thr


def _openpyxl_version() -> str:
    """Not pinned by the plan (the file bytes are); recorded so a different reader version is visible in the results."""
    import openpyxl

    return str(openpyxl.__version__)


# ------------------------------------------------------------------ tables
def _metrics_rows(W: dict[str, np.ndarray], y: np.ndarray) -> pd.DataFrame:
    rows = []
    for c in economic.COSTS:
        for name, w in W.items():
            m = backtest.metrics(economic.net_returns(w, y, c))
            rows.append({"row": name, "cost_bps_side": c, "sharpe": m["sharpe"], "ann_return": m["ann_return"], "max_drawdown": m["max_drawdown"],
                         "turnover_yr": m["turnover_ann"], "cash_share": float((w == 0).mean()), "avg_weight": m["avg_weight"]})
    return pd.DataFrame(rows)


def _contrast(W: dict[str, np.ndarray], y: np.ndarray, seed: int, B: int) -> pd.DataFrame:
    ra = economic.net_returns(W["BOCPD-hyst"], y, economic.MAIN_COST)["ret"].to_numpy()
    rb = economic.net_returns(W["Mua-giữ ETF"], y, economic.MAIN_COST)["ret"].to_numpy()
    return pd.DataFrame([{"pair": "BOCPD-hyst - Mua-giữ ETF", **economic.sharpe_diff_bootstrap(ra, rb, blk, B, seed), "T": len(y)} for blk in economic.BLOCKS])


def etf_tables(sig_all: pd.DataFrame, hold: pd.DataFrame, w_r3: np.ndarray, close: pd.Series, spec: dict, seed: int,
               B: int = economic.BOOT_B, st: dict | None = None) -> dict[str, pd.DataFrame]:
    """`sig_all`: the whole continuous signal table (for the calendar); `hold`: its holdout rows (index = date; BOCPD-hyst, JM-CV,
    y_next); `w_r3`: VT-A(R3) weights on the holdout rows (as in the combined table)."""
    st = st or {}
    thr = float(spec["anomaly_abs_logret"])
    r_all = holding_returns(sig_all, close)
    r = r_all.reindex(hold.index)
    if r.isna().any():
        raise ValueError(f"{int(r.isna().sum())} holdout decisions have no ETF return")
    y_vn, T = hold["y_next"].to_numpy(), len(hold)
    ye = r.to_numpy()
    bad = anomalies(ye, thr)
    ys = np.where(bad, y_vn, ye)  # pre-specified sensitivity: VN30 return on the anomaly days
    W = {"BOCPD-hyst": hold["BOCPD-hyst"].to_numpy(float), "JM-CV": hold["JM-CV"].to_numpy(float), "VT-A(R3)": np.asarray(w_r3, float),
         "Mua-giữ ETF": np.ones(T)}
    bh = lambda y: backtest.metrics(economic.net_returns(np.ones(T), y, economic.MAIN_COST))["ann_return"]  # noqa: E731
    bh0 = lambda y: backtest.metrics(economic.net_returns(np.ones(T), y, 0.0))["ann_return"]  # noqa: E731
    pre = r_all[r_all.index < hold.index[0]].dropna()
    info = pd.DataFrame([{
        "status": "ok", "reason": "", "T": T, "first_etf_close": str(close.index.min().date()), "last_etf_close_used": str(close.index.max().date()),
        "anomaly_threshold_abs_logret": thr, "n_anomaly_days_holdout": int(bad.sum()), "n_anomaly_days_before_holdout": int(anomalies(pre, thr).sum()),
        "n_decisions_before_holdout_with_etf": len(pre),
        "tracking_diff_ann_gross": bh0(ye) - bh0(y_vn), "tracking_diff_ann_net_27_5": bh(ye) - bh(y_vn),
        "etf_bh_ann_return_net_27_5": bh(ye), "vn30_bh_ann_return_net_27_5": bh(y_vn),
        "openpyxl_version": _openpyxl_version(), "n_bad_date_rows": int(st.get("n_bad_date_rows", 0)),
        "note": "descriptive; Close not adjusted for dividends; cash earns 0; not in Holm"}])
    return {"etf_info": info, "etf_table": _metrics_rows(W, ye), "etf_contrast": _contrast(W, ye, seed, B),
            "etf_table_anomaly_sensitivity": _metrics_rows(W, ys), "etf_contrast_anomaly_sensitivity": _contrast(W, ys, seed, B)}


def dropped(reason: str) -> dict[str, pd.DataFrame]:
    return {"etf_info": pd.DataFrame([{"status": "dropped", "reason": reason}])}


def build(root: Path, plan: dict, sig_all: pd.DataFrame, hold: pd.DataFrame, w_r3: np.ndarray, B: int = economic.BOOT_B) -> dict[str, pd.DataFrame]:
    """The ETF tables for the statistics step, or the single `etf_info` row saying why the line was dropped. Never raises."""
    try:
        spec = plan.get("etf")
        if not spec:
            raise EtfUnavailable("the plan has no etf entry")
        close, st = load_verified(root, spec, pd.Timestamp(plan["holdout_end"]))
        return etf_tables(sig_all, hold, w_r3, close, spec, plan["seeds"]["bootstrap"], B, st)
    except EtfUnavailable as e:
        return dropped(str(e))
    except Exception as e:  # the line is descriptive: any failure drops it, with the reason on record
        return dropped(f"{type(e).__name__}: {e}")


def preflight_counts(root: Path, plan: dict, dev_sig: pd.DataFrame, last: pd.Timestamp) -> dict:
    """Part (b'): the reader on the real file cut at `last` (2023-12-29), mapped onto the dev calendar. Counts only; raises on any problem."""
    spec = plan["etf"]
    close, st = load_verified(root, spec, last)
    sig = dev_sig[dev_sig["outcome_end"] <= pd.Timestamp(last)]
    r = holding_returns(sig, close)
    ok = r.dropna()
    return {**st, "first_etf_date": str(close.index.min().date()), "last_etf_date": str(close.index.max().date()),
            "n_dev_decisions": len(sig), "n_decisions_with_etf_return": len(ok), "n_nan_returns_before_first_etf": int(r.isna().sum()),
            "n_anomaly_days": int(anomalies(ok, spec["anomaly_abs_logret"]).sum()), "n_nonfinite": int((~np.isfinite(ok)).sum()),
            "threshold": spec["anomaly_abs_logret"], "openpyxl_version": _openpyxl_version()}
