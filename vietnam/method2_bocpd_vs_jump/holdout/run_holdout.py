"""VN-C holdout (2024-01-01 .. 2026-11-20): hai bước khóa một lần. Kế hoạch: HOLDOUT_PLAN.md (§6 thắng §0-§5).

    python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --compute-plan      # ghi holdout_plan.json (rho, MDE tính từ dev)
    python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --preflight         # chỉ dữ liệu <= 2023 + dữ liệu giả lập
    python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --write-freeze      # trước 2026-12-20, sau tag
    python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --step vnc_forecast [--resume-reason "..."]
    python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --step vnc_statistics [--resume-reason "..."]

Thứ tự trong mỗi bước: guard.check -> preflight -> guard.begin (ghi bản ghi) -> ghi trials.jsonl (start) -> nạp giá ->
tính -> lưu file -> ghi trials.jsonl (end) -> guard.finish -> in. `vnc_forecast` chỉ in số dòng và mã băm.

Không file nào của VN-C ở commit 4ad5500 bị sửa: `run.assemble` và các hàm của `economic.py`, `significance.py` được gọi nguyên
bản; chỉ gán lại hằng trong tiến trình (REASSIGNMENTS) và khôi phục sau khi dùng.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from core import backtest, trials  # noqa: E402
from vietnam import data  # noqa: E402
from vietnam.method2_bocpd_vs_jump import data_vnc, economic, provenance, run, significance  # noqa: E402
from vietnam.method2_bocpd_vs_jump.holdout import etf_line, guard  # noqa: E402

# Design constants of the holdout live in holdout_plan.json (covered by design_sha256); the code reads them from the plan it is given.
# PLAN_DEFAULTS is used only to WRITE the plan (--compute-plan) and by the synthetic scaffolding; a test checks it equals the real plan.
PLAN_DEFAULTS = {"holdout_start": "2024-01-01", "tol": 1e-12, "seeds": {"bootstrap": economic.BOOT_SEED}}
DEV_LAST_DECISION = pd.Timestamp("2023-12-27")  # decisions 2023-12-28/29 belong to neither dev nor holdout (§6.9)
DEV_LAST_PRICE_DAY = pd.Timestamp("2023-12-29")
RHO_START = pd.Timestamp("2017-01-01")
MODEL_A = "BayesHAR(lam=1.0)+US+cal"
SIGMA_STAR_A = 0.011551184542165865
VN_A_BACKTEST = "vietnam/method1_bayes_forgetting/results/vn_a_backtest_holdout.csv"
VN_A_PLAN = "vietnam/method1_bayes_forgetting/holdout_plan.json"
RAW_KEYS = ("data/raw/vietnam/VN30INDEX.csv", "data/raw/vietnam/VN30_vci.csv", "data/raw/vietnam/VN30_dnse.csv",
            "data/raw/vietnam/VNINDEX_dnse.csv")
DEV_FILES = {"data/vn_c_dev/vn30_to_2023.csv": data_vnc.DEV_SHA256,
             "data/frozen_vn_a/vn_a_forecasts_dev_daily.csv": data_vnc.VN_A_SHA256}
DEV_RESULT_SHA = {"forecasts_daily.csv": "f789468e81290c6abbb43430c5f07ec11ddea70c1a857b3c626152dd706284c7",
                  "signals_daily.csv": "f9618d9db77a56dde648334f8ac326ada01c66e653d6f5aeef83c0fe10d5a18d",
                  "diagnostics.json": "5ea2ef1b96937bc40c308bf98b0bb648253f95a5b5eb874f2790833552be3d56"}
# ETF line (HOLDOUT_PLAN §6.16). Not in data_sha256 on purpose: the lock must not refuse the whole holdout if this file is gone; the
# hash is checked by etf_line.load_verified (missing or different => the line is dropped, logged). It is in the plan, so design_sha256 covers it.
ETF_SPEC = {"file": "data/raw/LSEG/E1VFVN30.HM.xlsx", "sha256": "810eea2ffbe610dcb7eaf0059dd6b646b541e758c51db449876b14e3dff64bfa",
            "anomaly_abs_logret": 0.07, "close_column": "Close"}
DEV_TABLES = ("forecasts_daily.csv", "signals_daily.csv")
_dev_override = None  # (fc, sig, diagnostics), set only by synthetic_end_to_end while the sandbox is active
Z_MDE = 1.96 + 0.84
TAG = "pre-holdout-vn-c"
# The only constants this module reassigns in process (HOLDOUT_PLAN §6.1a); nothing is edited on disk.
REASSIGNMENTS = {"run.LAST_OUTCOME": "holdout_end + 1 day (2026-11-21)",
                 "economic.ECON_START": "2024-01-01 (only while the economics are computed)"}
WORKERS = 4
SYNTHETIC_DATA_SEED = 20261126  # seed of the simulated TEST prices only (preflight c and tests); not a design seed, not the bootstrap seed
load_prices = lambda last_day: load_vn30_text_cut(last_day)  # noqa: E731  (tests replace it)
EXPECTED = "Kỳ vọng ghi trước (theo dev): D1 dương, D2 không rõ, D3 ~ 0, D4 âm; mọi CI của bảng ghép chứa 0; C-main ~ SW-C."


# ------------------------------------------------------------------ small helpers
def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def holdout_start(plan: dict) -> pd.Timestamp:
    return pd.Timestamp(plan["holdout_start"])


def _cut_text(path: Path, last: pd.Timestamp) -> str:
    """The header and the lines of a raw CSV whose date (first field, ISO) is <= `last`. The text of a later line is never
    parsed as a number: only its first ten characters are compared as a date string."""
    last_s = pd.Timestamp(last).strftime("%Y-%m-%d")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or not lines[0].startswith("date,"):
        raise ValueError(f"{path.name}: the first column must be `date`")
    keep = [lines[0]]
    for x in lines[1:]:
        if not x.strip():
            continue
        d = x[:10]
        if len(x) < 11 or x[10] != "," or not (d[:4].isdigit() and d[4] == "-" and d[5:7].isdigit() and d[7] == "-" and d[8:].isdigit()):
            raise ValueError(f"{path.name}: unreadable date at the start of a line")
        if d <= last_s:
            keep.append(x)
    return "\n".join(keep) + "\n"


def load_vn30_text_cut(last_day: pd.Timestamp) -> pd.DataFrame:
    """data.load_vn30(last_day=...) with the cut applied to the TEXT of each raw file before any price is parsed: lines after
    `last_day` never reach a float parser, in any step (preflight cut 2023-12-29, holdout cut 2026-11-20). Reads, sorts, cuts and
    consolidates exactly as data.load_source / data.load_vn30 do (HOLDOUT_PLAN §6.14)."""
    last = pd.Timestamp(last_day)
    src = {}
    for name, (fname, _) in data.SOURCES.items():
        path = data.RAW_DIR / fname
        if not path.exists():
            raise FileNotFoundError(path)
        src[name] = pd.read_csv(io.StringIO(_cut_text(path, last)), index_col="date", parse_dates=["date"]).sort_index().loc[:last]
    return data.consolidate(src, last)


def read_csv_exact(path: Path, **kw) -> pd.DataFrame:
    """Round-trip float parsing (the default parser is 1 ulp off for some prices)."""
    return pd.read_csv(path, float_precision="round_trip", **kw)


def read_dev_prices() -> pd.DataFrame:
    """The pinned dev file (SHA-256 checked first), parsed exactly (close, low, high; date index)."""
    data_vnc._read_verified(data_vnc.DEV_FILE, data_vnc.DEV_SHA256)
    return read_csv_exact(data_vnc.DEV_FILE, usecols=["date", "close", "low", "high"], parse_dates=["date"],
                          index_col="date")


def mde(rho: float, T: int) -> float:
    """Minimum detectable Sharpe difference (80% power, 5% two-sided, Sharpe set to 0, i.i.d. approximation)."""
    return float(Z_MDE * np.sqrt(252) * np.sqrt(2 * (1 - rho) / T))


def holdout_T(end: pd.Timestamp) -> int:
    """Number of holdout decisions, from the calendar of the sources (dates only, no price): trading days are the dates
    present in >= 2 of the 4 sources (data.consolidate's rule); decision day k needs day k+2 <= end."""
    cnt = Counter(d for n in data.SOURCES for d in set(data.source_dates(n)))
    days = sorted(d for d, c in cnt.items() if c >= 2 and data.SAMPLE_START <= d <= end)
    start = pd.Timestamp(PLAN_DEFAULTS["holdout_start"])
    return int(sum(1 for k, d in enumerate(days) if d >= start and k <= len(days) - 3))


@contextlib.contextmanager
def _assemble_env(end: pd.Timestamp):
    old = run.LAST_OUTCOME
    run.LAST_OUTCOME = pd.Timestamp(end) + pd.Timedelta(days=1)
    try:
        yield
    finally:
        run.LAST_OUTCOME = old


@contextlib.contextmanager
def _economic_env(start: pd.Timestamp):
    old = economic.ECON_START
    economic.ECON_START = pd.Timestamp(start)
    try:
        yield
    finally:
        economic.ECON_START = old


def assemble(df: pd.DataFrame, end: pd.Timestamp, workers: int | None = None):
    """run.assemble unchanged, with LAST_OUTCOME reassigned in process. No file is read or written."""
    workers = WORKERS if workers is None else workers
    with _assemble_env(end):
        if workers:
            with ProcessPoolExecutor(max_workers=workers) as ex:
                return run.assemble(df, ex)
        return run.assemble(df)


def lambda_table(ctx: dict) -> pd.DataFrame:
    jm, dates = ctx["jm"], ctx["dates"]
    return pd.Series(jm["_chosen"]).rename_axis("decision_idx").rename("lambda").to_frame().assign(
        date=lambda d: dates[d.index.to_numpy()])


# ------------------------------------------------------------------ dev reproduction (preflight b, and continuity in c)
def compare_with_dev(fc: pd.DataFrame, sig: pd.DataFrame, dev_fc: pd.DataFrame, dev_sig: pd.DataFrame, tol: float) -> dict:
    """Rows with decision date <= 2023-12-27 of a (longer) run must equal the stored dev tables: numbers within `tol`, the 0/1
    signals identical. Raises ValueError on any difference; returns the largest differences."""
    a = fc[fc["date"] <= DEV_LAST_DECISION]
    m = dev_fc.merge(a, on=["date", "model"], how="outer", suffixes=("_dev", "_new"), indicator=True, validate="one_to_one")
    if (m["_merge"] != "both").any():
        raise ValueError(f"forecast rows differ from dev: {m['_merge'].value_counts().to_dict()}")
    if not (m["outcome_end_dev"] == m["outcome_end_new"]).all():
        raise ValueError("outcome_end differs from dev")
    out = {}
    for c in ("var", "logscore", "y_next", "proxy_next"):
        x, y = m[c + "_dev"].to_numpy(float), m[c + "_new"].to_numpy(float)
        if (np.isnan(x) != np.isnan(y)).any():
            raise ValueError(f"forecast column {c}: NaN pattern differs from dev")
        out[c] = float(np.nanmax(np.abs(x - y)))
    b = sig[sig["date"] <= DEV_LAST_DECISION]
    s = dev_sig.merge(b, on="date", how="outer", suffixes=("_dev", "_new"), indicator=True, validate="one_to_one")
    if (s["_merge"] != "both").any():
        raise ValueError(f"signal rows differ from dev: {s['_merge'].value_counts().to_dict()}")
    if not (s["outcome_end_dev"] == s["outcome_end_new"]).all():
        raise ValueError("signal outcome_end differs from dev")
    for c in dev_sig.columns:
        if c in ("date", "outcome_end"):
            continue
        x, y = s[c + "_dev"].to_numpy(float), s[c + "_new"].to_numpy(float)
        if c in ("y_next", "VolTarget"):
            out["sig:" + c] = float(np.max(np.abs(x - y)))
        else:  # long/cash signals (0/1, BOCPD-half has 0.5): identical
            out["sig:" + c] = float(np.max(np.abs(x - y)))
            if not np.array_equal(x, y):
                raise ValueError(f"signal {c} is not identical to dev")
    bad = {k: v for k, v in out.items() if not v <= tol}
    if bad:
        raise ValueError(f"differences from dev above {tol}: {bad}")
    out["n_forecast_rows"], out["n_signal_rows"] = len(m), len(s)
    return out


def _dev_result_path(name: str) -> Path:
    """The frozen copy of a dev result file when a freeze exists, else the live file in run.RESULTS; hash checked."""
    p = guard.dev_result_copy(name) or run.RESULTS / name
    if not p.exists() or sha(p) != DEV_RESULT_SHA[name]:
        raise RuntimeError(f"dev result {name} differs from the frozen hash")
    return p


def read_diagnostics() -> dict:
    return _dev_override[2] if _dev_override is not None else json.loads(_dev_result_path("diagnostics.json").read_text(encoding="utf-8"))


def read_dev_results() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The dev tables, from the copies kept at freeze time when they exist (a later dev rerun cannot change them)."""
    if _dev_override is not None:
        return _dev_override[0], _dev_override[1]
    fc = read_csv_exact(_dev_result_path("forecasts_daily.csv"), parse_dates=["date", "outcome_end"])
    sg = read_csv_exact(_dev_result_path("signals_daily.csv"), parse_dates=["date", "outcome_end"])
    return fc, sg


def resolve_dev_inputs() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Dev tables and diagnostics, resolved (frozen copies if a freeze exists) in the REAL repository, i.e. before any sandbox."""
    fc, sg = read_dev_results()
    return fc, sg, read_diagnostics()


# ------------------------------------------------------------------ rho and MDE (§6.7) from dev
def dev_rho(sig: pd.DataFrame, va: pd.DataFrame, sigma_a: float = SIGMA_STAR_A, cost: float = economic.MAIN_COST) -> dict:
    """Correlation of daily net returns (cost per side `cost`) over the common decision days 2017-01-01 .. 2023-12-27 for the
    pairs (SW-C, VT-A(R3)) and (BOCPD-hyst, JM-CV). sig: dev signal table with a `date` column; va: VN-A dev forecasts."""
    s = sig[(sig["date"] >= RHO_START) & (sig["date"] <= DEV_LAST_DECISION)]
    a = va[(va["model"] == MODEL_A) & (va["date"] >= RHO_START) & (va["date"] <= DEV_LAST_DECISION)]
    m = s.merge(a[["date", "outcome_end", "var", "y_next"]], on=["date", "outcome_end"], suffixes=("", "_a"), validate="one_to_one")
    gap = float(np.abs(m["y_next"] - m["y_next_a"]).max())
    if gap > 1e-10:
        raise ValueError(f"y_next differs between VN-C and VN-A: {gap}")
    y = m["y_next"].to_numpy()
    r = lambda w: economic.net_returns(np.asarray(w, float), y, cost)["ret"].to_numpy()  # noqa: E731
    w_r3 = backtest.positions(m["var"].to_numpy(), backtest.BacktestConfig(sigma_a, **backtest.RULES["R3"]))
    c1 = float(np.corrcoef(r(m["BOCPD-hyst"]), r(w_r3))[0, 1])
    c2 = float(np.corrcoef(r(m["BOCPD-hyst"]), r(m["JM-CV"]))[0, 1])
    return {"SW-C_vs_VT-A(R3)": c1, "BOCPD-hyst_vs_JM-CV": c2, "n_common_days": len(m), "n_vnc": len(s), "n_vna": len(a),
            "first": str(m["date"].min().date()), "last": str(m["date"].max().date()), "cost_bps_side": cost}


def make_plan() -> dict:
    """The frozen plan. rho and MDE are computed from dev only; T from source_dates (dates only)."""
    vn_a = json.loads((guard.ROOT / VN_A_PLAN).read_text(encoding="utf-8"))
    raw = {k: vn_a["data_sha256"][k] for k in RAW_KEYS}
    for k, h in raw.items():
        if guard.sha256(guard.ROOT / k) != h:
            raise RuntimeError(f"raw file {k} differs from VN-A's frozen hash")
    if vn_a["sigma_star"] != SIGMA_STAR_A:
        raise RuntimeError("sigma* of VN-A changed")
    fc, sg = read_dev_results()
    diag = read_diagnostics()
    va = pd.read_csv(data_vnc.VN_A_FILE, parse_dates=["date", "outcome_end"], float_precision="round_trip")
    if guard.sha256(data_vnc.VN_A_FILE) != data_vnc.VN_A_SHA256:
        raise RuntimeError("VN-A dev file differs from its frozen hash")
    rho = dev_rho(sg, va)
    end = pd.Timestamp(vn_a["holdout_end"])
    T = holdout_T(end)
    return {
        "frozen_tag": TAG, "not_before": "2026-12-20", **PLAN_DEFAULTS, "holdout_end": vn_a["holdout_end"],
        "primary_source": "consolidated", "sigma_star_A": SIGMA_STAR_A, "sigma_star_vnc": diag["sigma_star"],
        "data_sha256": {**raw, **DEV_FILES,
                        **{f"vietnam/method2_bocpd_vs_jump/results/{k}": v for k, v in DEV_RESULT_SHA.items()}},
        "environment": guard.environment(), "etf": ETF_SPEC,
        "T_holdout": T, "rho": {k: rho[k] for k in ("SW-C_vs_VT-A(R3)", "BOCPD-hyst_vs_JM-CV")},
        "rho_info": {k: rho[k] for k in ("n_common_days", "n_vnc", "n_vna", "first", "last", "cost_bps_side")},
        "mde": {"SW-C_vs_VT-A(R3)": mde(rho["SW-C_vs_VT-A(R3)"], T), "BOCPD-hyst_vs_JM-CV": mde(rho["BOCPD-hyst_vs_JM-CV"], T)},
        "mde_formula": "(1.96 + 0.84) * sqrt(252) * sqrt(2 (1 - rho) / T); i.i.d. approximation, Sharpe set to 0",
        "reassignments": REASSIGNMENTS,
    }


# ------------------------------------------------------------------ combined table (§4, §6.12)
def match_vn_a(sig_h: pd.DataFrame, va: pd.DataFrame, start: pd.Timestamp, model: str = MODEL_A) -> np.ndarray:
    """h_t aligned (by reindex) to the holdout decision rows of VN-C, in the order of sig_h (index = date). Stops on a missing row,
    a duplicate date, a different outcome_end or |y_next gap| > 1e-10."""
    a = va[(va["model"] == model) & (va["date"] >= start)]
    if a["date"].duplicated().any():
        raise ValueError("VN-A table has duplicate decision dates")
    a = a.set_index("date")
    missing, extra = sig_h.index.difference(a.index), a.index.difference(sig_h.index)
    if len(missing) or len(extra):
        raise ValueError(f"decision sets differ: {len(missing)} rows missing in VN-A, {len(extra)} extra")
    a = a.reindex(sig_h.index)
    if not (a["outcome_end"].to_numpy() == sig_h["outcome_end"].to_numpy()).all():
        raise ValueError("outcome_end differs between VN-C and VN-A")
    gap = float(np.abs(a["y_next"].to_numpy() - sig_h["y_next"].to_numpy()).max())
    if gap > 1e-10:
        raise ValueError(f"y_next differs between VN-C and VN-A by {gap}")
    h = a["var"].to_numpy(float)
    if not (np.isfinite(h).all() and (h > 0).all()):
        raise ValueError("VN-A variance forecast is not positive and finite")
    return h


def combo_weights(s: np.ndarray, h: np.ndarray, sigma_a: float = SIGMA_STAR_A) -> dict[str, np.ndarray]:
    """Weights of the rows of the combined table. VT-A and C-main positions are recomputed from the first holdout decision
    (virtual position 0, k = 0), like VN-A does."""
    cfg = lambda **k: backtest.BacktestConfig(sigma_star=sigma_a, **k)  # noqa: E731
    u = backtest.positions(h, cfg())
    s = np.asarray(s, float)
    return {"SW-C": s.copy(), "VT-A(R3)": backtest.positions(h, cfg(**backtest.RULES["R3"])),
            "VT-A(R0) [chọn theo dev]": backtest.positions(h, cfg(**backtest.RULES["R0"])), "C-main": s * u,
            "Mua-giữ": np.ones(len(s))}


def check_vn_a_r3(w_r3: np.ndarray, y: np.ndarray, stored: pd.DataFrame, tol: float = 1e-10) -> dict:
    """VT-A(R3) at 27.5 bps per side must reproduce the number VN-A stored (§6.12)."""
    row = stored[(stored["model"] == MODEL_A) & (stored["rule"] == "R3") & (np.isclose(stored["cost_bps_rt"], 55.0))]
    if len(row) != 1:
        raise ValueError(f"VN-A backtest file has {len(row)} rows for {MODEL_A} R3 at 55 bps round trip")
    m = backtest.metrics(economic.net_returns(w_r3, y, economic.MAIN_COST))
    gaps = {k: abs(float(row.iloc[0][k]) - float(m[k])) for k in m}
    bad = {k: v for k, v in gaps.items() if not v <= tol}
    if bad:
        raise ValueError(f"VT-A(R3) differs from the stored VN-A figures by more than {tol}: {bad}")
    return gaps


def combo_tables(sig_h: pd.DataFrame, h: np.ndarray, plan: dict, vn_a_backtest: pd.DataFrame | None = None,
                 B: int = economic.BOOT_B) -> dict[str, pd.DataFrame]:
    """Descriptive tables of the combined comparison. `sig_h`: holdout decision rows (index date) with y_next, outcome_end and
    BOCPD-hyst; `h`: VN-A variance forecasts aligned to them."""
    y = sig_h["y_next"].to_numpy()
    seed = plan["seeds"]["bootstrap"]
    W = combo_weights(sig_h["BOCPD-hyst"].to_numpy(), h, plan["sigma_star_A"])
    if vn_a_backtest is not None:
        check_vn_a_r3(W["VT-A(R3)"], y, vn_a_backtest)
    rows = []
    for c in economic.COSTS:
        for name, w in W.items():
            m = backtest.metrics(economic.net_returns(w, y, c))
            rows.append({"row": name, "cost_bps_side": c, "sharpe": m["sharpe"], "ann_return": m["ann_return"], "ann_vol": m["ann_vol"],
                         "max_drawdown": m["max_drawdown"], "avg_weight": m["avg_weight"], "cash_share": float((w == 0).mean()),
                         "switches_yr": economic.switches_per_year(w), "turnover_yr": m["turnover_ann"]})
    r = {n: economic.net_returns(w, y, economic.MAIN_COST)["ret"].to_numpy() for n, w in W.items()}
    T = len(y)
    rho_h = float(np.corrcoef(r["SW-C"], r["VT-A(R3)"])[0, 1])
    con = []
    for block in economic.BLOCKS:
        con.append({"pair": "SW-C - VT-A(R3)", **economic.sharpe_diff_bootstrap(r["SW-C"], r["VT-A(R3)"], block, B, seed),
                    "T": T, "rho_dev_plan": plan["rho"]["SW-C_vs_VT-A(R3)"], "mde_plan": plan["mde"]["SW-C_vs_VT-A(R3)"],
                    "rho_holdout": rho_h, "mde_holdout": mde(rho_h, T)})
    vs = []
    for name in ("SW-C", "VT-A(R3)", "VT-A(R0) [chọn theo dev]", "C-main"):
        wbar = float(W[name].mean())
        rc = economic.net_returns(np.full(T, wbar), y, economic.MAIN_COST)["ret"].to_numpy()  # enters from cash, no rebalancing
        for block in economic.BLOCKS:
            vs.append({"row": name, "avg_exposure": wbar, "vs": "constant weight w-bar", **economic.mean_diff_bootstrap(r[name], rc, block, B, seed)})
    corr = pd.DataFrame(np.corrcoef(np.vstack([r[n] for n in W])), index=list(W), columns=list(W)).reset_index(names="row")
    return {"combo_table": pd.DataFrame(rows), "combo_contrast": pd.DataFrame(con), "combo_vs_constant": pd.DataFrame(vs),
            "combo_return_corr": corr}


# ------------------------------------------------------------------ holdout statistics
def holdout_rows(fc: pd.DataFrame, end: pd.Timestamp, start: pd.Timestamp) -> pd.DataFrame:
    return fc[(fc["date"] >= start) & (fc["outcome_end"] <= end)]


def density_tables(fc: pd.DataFrame, end: pd.Timestamp, start: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """D1-D4 on holdout decisions (date >= 2024-01-01, outcome_end <= end); DM h = 2, lag 7 (21 as sensitivity), Holm over the 4."""
    sub = holdout_rows(fc, end, start)
    if sub[["logscore", "var", "proxy_next"]].isna().any().any():
        raise ValueError("NaN in holdout forecasts")
    ls, ql = significance.scores_from_frame(sub)
    ex = significance.extra_tables(ls, ql)
    return {"dm_main": significance.d_table(ls), "dm_yearly": ex["yearly"].reset_index(names="year"),
            "dm_qlike": ex["qlike"], "dm_all_models": ex["all_models"]}


def economic_tables(sig: pd.DataFrame, lam: pd.DataFrame, start: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Economics from the first decision >= 2024-01-01; every signal comes from the continuous run since 2012 (§6.4)."""
    s = sig.set_index("date").drop(columns=[c for c in sig.columns if c.startswith("JM-lam")])  # no ex-post fixed-lambda Sharpes (§6.6)
    lam = lam[lam["date"] >= start]
    with _economic_env(start):
        out = economic.run_all(s)
        ph = economic.posthoc(s, lam, None)
    return {f"economic_{k}": v for k, v in out.items()} | {f"economic_{k}": v for k, v in ph.items()}


def statistics_tables(fc, sig, lam, va, bt, plan: dict, B: int = economic.BOOT_B) -> dict[str, pd.DataFrame]:
    end, start = pd.Timestamp(plan["holdout_end"]), holdout_start(plan)
    hold = sig[sig["date"] >= start]  # the economics get the whole table: the state before 2024 is carried over
    out = density_tables(fc, end, start)
    out |= economic_tables(sig, lam, start)
    h = match_vn_a(hold.set_index("date"), va, start)
    out |= combo_tables(hold.set_index("date"), h, plan, bt, B)
    hs = hold.set_index("date")
    w_r3 = combo_weights(hs["BOCPD-hyst"].to_numpy(), h, plan["sigma_star_A"])["VT-A(R3)"]
    out |= etf_line.build(guard.ROOT, plan, sig, hs, w_r3, B)  # descriptive; dropped (reason logged) if the file is missing or different
    return out


# ------------------------------------------------------------------ steps
def _hashes(paths) -> dict[str, str]:
    return {Path(p).name: sha(p) for p in paths}


def _code_hashes() -> dict[str, str]:
    return {**provenance.code_hashes(), **{"holdout/" + k: v for k, v in provenance.code_hashes(HERE).items()}}


def _log(name: str, reason: str, config: dict, results: dict, code: dict, note: str) -> None:
    trials.log_trial(guard.TRIALS, name, {"reason": reason, **config}, "holdout", results, note=note, code=code)


def forecast_step(plan: dict, resume_reason: str = "") -> dict:
    """Runs between guard.begin and guard.finish. Returns the printable summary (counts and hashes only)."""
    warnings.filterwarnings("ignore")
    code = trials.code_state()
    why = "VN-C holdout, step vnc_forecast" + (f" [restart: {resume_reason}]" if resume_reason else "")
    _log("vnc_holdout_forecast:start", why, {"plan_sha256": provenance.verify_plan(), "py_sha256": _code_hashes(),
                                             "reassignments": REASSIGNMENTS}, {}, code, "start of run (no results yet)")
    end, start = pd.Timestamp(plan["holdout_end"]), holdout_start(plan)
    df = load_prices(end)
    dev = read_dev_prices()
    head = df.loc[:DEV_LAST_PRICE_DAY, ["close", "low", "high"]]
    if not head.index.equals(dev.index) or not (head.to_numpy() == dev[["close", "low", "high"]].to_numpy()).all():
        raise RuntimeError("prices up to 2023-12-29 differ from data/vn_c_dev/vn30_to_2023.csv")
    if df.index.max() != end or not df["close"].gt(0).all() or df["close"].isna().any():
        raise RuntimeError(f"price table must end on {end.date()} with positive closes")
    out = assemble(df, end)
    ctx = out.ctx
    if abs(ctx["sigma_star"] - plan["sigma_star_vnc"]) > 1e-15:
        raise RuntimeError("sigma* of VolTarget differs from the dev value")
    dev_fc, dev_sig = read_dev_results()
    cont = compare_with_dev(out.forecasts, out.signals, dev_fc, dev_sig, plan["tol"])
    fc, sig, lam = out.forecasts, out.signals, lambda_table(ctx)
    hold_fc, hold_sig = fc[fc["date"] >= start], sig[sig["date"] >= start]
    if hold_fc[["var", "logscore", "y_next", "proxy_next"]].isna().any().any() or hold_sig.isna().any().any():
        raise RuntimeError("NaN in the holdout forecasts or signals")
    if fc["outcome_end"].max() != end or sig["outcome_end"].max() != end:
        raise RuntimeError("the last outcome is not the holdout end")
    res = guard.RESULTS
    res.mkdir(parents=True, exist_ok=True)
    files = [res / "vnc_forecasts_holdout_daily.csv", res / "vnc_signals_holdout_daily.csv", res / "vnc_jm_cv_lambda_holdout_daily.csv"]
    fc.to_csv(files[0], index=False)
    sig.to_csv(files[1], index=False)
    lam.to_csv(files[2])
    summary = {"n_forecast_rows": len(fc), "n_holdout_forecast_rows": len(hold_fc), "n_signal_rows": len(sig),
               "n_holdout_decisions": len(hold_sig), "n_models": fc["model"].nunique(), "sha256": _hashes(files),
               "continuity_max_abs_diff": cont}
    _log("vnc_holdout_forecast:end", why, {"reassignments": REASSIGNMENTS}, summary, code,
         "forecasts and signals saved; no result is printed or logged (PLAN §6.8)")
    guard.finish("vnc_forecast", files)
    return summary


def _print_forecast(s: dict) -> None:
    print("vnc_forecast done (counts and hashes only)")
    for k in ("n_forecast_rows", "n_holdout_forecast_rows", "n_signal_rows", "n_holdout_decisions", "n_models"):
        print(f"  {k}: {s[k]}")
    for k, v in s["sha256"].items():
        print(f"  sha256 {k}: {v}")


def statistics_step(plan: dict, resume_reason: str = "", B: int = economic.BOOT_B) -> dict[str, pd.DataFrame]:
    warnings.filterwarnings("ignore")
    code = trials.code_state()
    why = "VN-C holdout, step vnc_statistics" + (f" [restart: {resume_reason}]" if resume_reason else "")
    done = guard.vn_a_done()
    _log("vnc_holdout_statistics:start", why, {"plan_sha256": provenance.verify_plan(), "py_sha256": _code_hashes(),
                                               "inputs_sha256": done["outputs_sha256"], "reassignments": REASSIGNMENTS}, {}, code,
         "start of run (no results yet)")
    res = guard.RESULTS
    fc = read_csv_exact(res / "vnc_forecasts_holdout_daily.csv", parse_dates=["date", "outcome_end"])
    sig = read_csv_exact(res / "vnc_signals_holdout_daily.csv", parse_dates=["date", "outcome_end"])
    lam = read_csv_exact(res / "vnc_jm_cv_lambda_holdout_daily.csv", parse_dates=["date"])
    va = read_csv_exact(guard.ROOT / guard.VN_A_FORECASTS, parse_dates=["date", "outcome_end"])
    if VN_A_BACKTEST not in done["outputs_sha256"]:
        raise RuntimeError(f"VN-A done record lacks {VN_A_BACKTEST}")
    bt = pd.read_csv(guard.ROOT / VN_A_BACKTEST)
    tabs = statistics_tables(fc, sig, lam, va, bt, plan, B)
    files = []
    for name, t in tabs.items():
        p = res / f"vnc_{name}_holdout.csv"
        t.to_csv(p, index=False)
        files.append(p)
    _log("vnc_holdout_statistics:end", why, {"reassignments": REASSIGNMENTS, "boot": [B, economic.BLOCKS, economic.BOOT_SEED, plan["seeds"]["bootstrap"]],
                                             "holm": "alpha 0.05 two-sided, D1-D4 holdout only", "expected": EXPECTED},
         {k: json.loads(v.to_json(orient="records")) for k, v in tabs.items()}, code,
         "descriptive except D1-D4 (Holm over 4); CIs not multiplicity-adjusted; no causal claim")
    guard.finish("vnc_statistics", files)
    return tabs


def _print_statistics(tabs: dict[str, pd.DataFrame], plan: dict) -> None:
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(EXPECTED)
    print(f"MDE (plan, T = {plan['T_holdout']}): {plan['mde']}")
    for k, v in tabs.items():
        print(f"\n== {k}")
        print(v.round(4).to_string(index=False))


def check_seeds(plan: dict) -> None:
    """One bootstrap seed for the whole holdout (§6.13): the seeds the imported modules use must equal the plan's."""
    want = plan["seeds"]["bootstrap"]
    if not (significance.BOOT_SEED == economic.BOOT_SEED == want):
        raise RuntimeError(f"bootstrap seeds differ from the plan: significance {significance.BOOT_SEED}, economic {economic.BOOT_SEED}, plan {want}")


def run_step(step: str, resume_reason: str = "", today: date | None = None, preflight_on: bool = True, B: int = economic.BOOT_B):
    plan = guard.check(step, resume_reason, today)
    check_seeds(plan)  # before preflight and before the begin record: a wrong seed must not open anything (§6.13)
    if preflight_on:
        preflight(plan)
    plan = guard.begin(step, resume_reason, today)  # recorded BEFORE any 2024+ price is loaded
    try:
        result = forecast_step(plan, resume_reason) if step == "vnc_forecast" else statistics_step(plan, resume_reason, B)
    except BaseException:
        guard._release_process_lock()  # the begin record stays: a restart needs a logged reason
        raise
    _print_forecast(result) if step == "vnc_forecast" else _print_statistics(result, plan)
    return result


# ------------------------------------------------------------------ synthetic data and the preflight
def synthetic_prices(dev: pd.DataFrame, n: int = 720, seed: int = SYNTHETIC_DATA_SEED) -> pd.DataFrame:
    """The dev prices followed by n simulated trading days: t5 returns with (about) the dev standard deviation and two volatility
    regimes; high/low built from close and previous close."""
    rng = np.random.default_rng(seed)
    c0 = dev["close"].to_numpy()
    sigma = float(np.diff(np.log(c0)).std(ddof=1))
    # volatility regimes (60 calm days at 0.6 sigma, 30 turbulent days at 1.5 sigma; overall variance = 0.99 sigma^2), so that the
    # switch signals are not constant and the long/cash code is exercised
    mult = np.resize(np.r_[np.full(60, 0.6), np.full(30, 1.5)], n)
    eps = rng.standard_t(5, n) * sigma / np.sqrt(5 / 3) * mult
    close = c0[-1] * np.exp(np.cumsum(eps))
    prev = np.r_[c0[-1], close[:-1]]
    idx = pd.bdate_range(DEV_LAST_PRICE_DAY + pd.Timedelta(days=1), periods=n)
    new = pd.DataFrame({"close": close, "low": np.minimum(close, prev) * (1 - 0.004 * rng.random(n)),
                        "high": np.maximum(close, prev) * (1 + 0.004 * rng.random(n))}, index=pd.DatetimeIndex(idx, name="date"))
    return pd.concat([dev[["close", "low", "high"]], new])


def fake_vn_a_tables(df: pd.DataFrame, sigma_a: float = SIGMA_STAR_A, seed: int = 7, since: str = "2023-06-01"):
    """A stand-in for VN-A's holdout files: forecasts of MODEL_A (and one other model) for every decision day >= since, and
    the backtest table in VN-A's layout. y_next = log(C_{k+2} / C_{k+1}) as VN-A defines it."""
    rng = np.random.default_rng(seed)
    d, c = df.index, df["close"].to_numpy()
    k = np.arange(len(d) - 2)
    k = k[d[k] >= pd.Timestamp(since)]
    y = np.log(c[k + 2] / c[k + 1])
    rows = []
    for model, scale in ((MODEL_A, 1.0), ("EWMA(0.94)", 1.3)):
        var = sigma_a**2 * np.exp(0.8 * rng.standard_normal(len(k))) * scale
        rows.append(pd.DataFrame({"date": d[k], "outcome_end": d[k + 2], "model": model, "var": var, "logscore": 3.0 + 0.1 * rng.standard_normal(len(k)),
                                  "pit": rng.random(len(k)), "y_next": y, "proxy_next": var, "clean_data": True, "cash_next": 0.0}))
    fc = pd.concat(rows, ignore_index=True)
    sc = fc[fc["date"] >= pd.Timestamp(PLAN_DEFAULTS["holdout_start"])]
    bt = []
    for name, g in sc.groupby("model", sort=False):
        for rule, kw in backtest.RULES.items():
            for cost in economic.COSTS:
                pnl = backtest.run(g["var"].to_numpy(), g["y_next"].to_numpy(), backtest.BacktestConfig(sigma_a, cost_bps_side=cost, **kw))
                bt.append({"model": name, "rule": rule, "cost_bps_rt": 2 * cost, **backtest.metrics(pnl)})
    return fc, pd.DataFrame(bt)


def write_fake_etf_xlsx(path: Path, df: pd.DataFrame, since: str = "2014-10-06", seed: int = 11, after_cut_junk: bool = True) -> str:
    """A stand-in for the LSEG export of the ETF (layout of lseg_clean.read_export: text lines, an `Exchange Date` header, rows newest
    first, weekend lines without prices): Close = VN30 close with noise, three VN30 days missing (forward fill), one +12% day, dates
    alternately as datetimes and as `dd-Mon-yyyy` text. With `after_cut_junk`, rows dated after the last day carry unparseable text in
    the price cells. Returns the SHA-256."""
    from openpyxl import Workbook

    rng = np.random.default_rng(seed)
    d = df.index[df.index >= pd.Timestamp(since)]
    c = df.loc[d, "close"].to_numpy() * np.exp(0.002 * rng.standard_normal(len(d)))
    c[len(c) // 3] *= 1.12
    keep = np.ones(len(d), bool)
    keep[[len(d) // 5, len(d) // 2, len(d) - 5]] = False
    wb = Workbook()
    ws = wb.active
    for line in ("E1VFVN30.HM | Price History", "E1VFVN30.HM", "Interval=Daily", "History Period=Max"):
        ws.append([line])
    ws.append(["Exchange Date", "Close", "Open", "Volume"])
    rows = []
    for i in range(len(d))[::-1]:
        if keep[i]:
            dt = d[i].to_pydatetime()
            rows.append([dt if i % 2 else dt.strftime("%d-%b-%Y"), float(c[i]), 1.0, 1000])
        if d[i].weekday() == 4:  # a Saturday line without prices
            rows.append([(d[i] + pd.Timedelta(days=1)).to_pydatetime(), None, None, None])
    if after_cut_junk:
        for k in (1, 2, 3):
            rows.insert(0, [(d[-1] + pd.Timedelta(days=k)).to_pydatetime(), "UNPARSEABLE", "x", "y"])
    for r in rows:
        ws.append(r)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return sha(path)


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                    "-c", "tag.gpgsign=false", *args], cwd=root, check=True, capture_output=True)


def make_repo(root: Path, plan: dict) -> dict:
    """A throw-away git repository: pkg/{code.py, HOLDOUT_PLAN.md, holdout_plan.json}, committed and tagged plan['frozen_tag'].
    Returns the keyword arguments for guard.sandbox."""
    pkg = root / "pkg"
    pkg.mkdir(parents=True)
    (pkg / "code.py").write_text("x = 1\n")
    (pkg / "HOLDOUT_PLAN.md").write_text("plan\n", encoding="utf-8")
    (pkg / "holdout_plan.json").write_text(json.dumps(plan), encoding="utf-8")
    (root / ".gitignore").write_text("results/\nopenings.jsonl\nfreeze.json\ntrials.jsonl\n")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "x")
    _git(root, "tag", "-a", plan["frozen_tag"], "-m", "x")
    return {"root": root, "plan_path": pkg / "holdout_plan.json", "code_paths": ["pkg"], "mirror": pkg / "openings.jsonl",
            "results": pkg / "results", "trials": pkg / "trials.jsonl"}


def write_fake_vn_a(root: Path, fc: pd.DataFrame, bt: pd.DataFrame, begin_time: datetime) -> None:
    """The files and the opening records (begin, done) of a finished VN-A forecast_consolidated, inside the repository `root`."""
    out = {}
    for rel, t in ((guard.VN_A_FORECASTS, fc), (VN_A_BACKTEST, bt)):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        t.to_csv(p, index=False)
        out[rel] = sha(p)
    d = Path(subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=root, capture_output=True, text=True, check=True).stdout.strip())
    d = (d if d.is_absolute() else root / d) / guard.VN_A_STATE
    d.mkdir(exist_ok=True)
    f = lambda t, **k: json.dumps({"time_utc": t.isoformat(timespec="seconds"), **k})  # noqa: E731
    (d / "openings.jsonl").write_text(f(begin_time, event="begin", step=guard.VN_A_STEP) + "\n" +
                                      f(begin_time + timedelta(minutes=5), event="done", step=guard.VN_A_STEP, outputs_sha256=out) + "\n")


def _rmtree(p: Path) -> None:
    shutil.rmtree(p, onerror=lambda f, path, e: (Path(path).chmod(stat.S_IWRITE), f(path)), ignore_errors=False)


def synthetic_end_to_end(tmp: Path, n: int = 720, today: date = date(2027, 1, 5), B: int = 200, on_load=None, etf: bool = True) -> dict:
    """Preflight (c): vnc_forecast and vnc_statistics end to end on dev + n synthetic days, with a fake VN-A and a fake lock in a
    temporary repository. `B` is the bootstrap size of the statistics (the real step uses 10,000)."""
    global load_prices, _dev_override
    t0 = time.time()
    # the dev inputs are resolved BEFORE the sandbox (inside it the state directory is the temporary repository's, which has no
    # frozen copies): with a real freeze they are the frozen copies, so a later dev rerun cannot change what preflight uses
    fc_dev, sg_dev, diag = resolve_dev_inputs()
    dev = read_dev_prices()
    df = synthetic_prices(dev, n)
    end = df.index[-1]
    plan = {"frozen_tag": TAG, "not_before": "2026-12-20", **PLAN_DEFAULTS, "holdout_end": str(end.date()),
            "sigma_star_A": SIGMA_STAR_A, "sigma_star_vnc": diag["sigma_star"],
            "data_sha256": {}, "environment": guard.environment(), "T_holdout": int((df.index >= pd.Timestamp(PLAN_DEFAULTS["holdout_start"])).sum() - 2),
            "rho": {"SW-C_vs_VT-A(R3)": 0.5, "BOCPD-hyst_vs_JM-CV": 0.5}, "mde": {"SW-C_vs_VT-A(R3)": 1.0, "BOCPD-hyst_vs_JM-CV": 1.0}}
    fake_etf = tmp / "fake_etf" / ETF_SPEC["file"]
    if etf:  # fake ETF file; its hash goes into the fake plan (the real file is never read here)
        plan["etf"] = {**ETF_SPEC, "sha256": write_fake_etf_xlsx(fake_etf, df)}
    fc_a, bt_a = fake_vn_a_tables(df)
    old = load_prices
    load_prices = lambda last_day: (on_load() if on_load else None, df.loc[:last_day])[1]  # noqa: E731
    _dev_override = (fc_dev, sg_dev, diag)
    try:
        with guard.sandbox(**make_repo(tmp / "repo", plan)):
            if etf:
                (guard.ROOT / ETF_SPEC["file"]).parent.mkdir(parents=True)
                shutil.copy2(fake_etf, guard.ROOT / ETF_SPEC["file"])
            fr = guard.write_freeze(today=date(2026, 12, 1))
            write_fake_vn_a(guard.ROOT, fc_a, bt_a, datetime.fromisoformat(fr["time_utc"]) + timedelta(minutes=1))
            old_stdout = sys.stdout
            sys.stdout = open(tmp / "steps.log", "w", encoding="utf-8")
            try:
                s1 = run_step("vnc_forecast", today=today, preflight_on=False)
                t1 = time.time()
                tabs = run_step("vnc_statistics", today=today, preflight_on=False, B=B)
            finally:
                sys.stdout.close()
                sys.stdout = old_stdout
            res = guard.RESULTS
            fc = read_csv_exact(res / "vnc_forecasts_holdout_daily.csv", parse_dates=["date", "outcome_end"])
            sg = read_csv_exact(res / "vnc_signals_holdout_daily.csv", parse_dates=["date", "outcome_end"])
            recs = guard.records()
    finally:
        load_prices = old
        _dev_override = None
    cont = compare_with_dev(fc, sg, fc_dev, sg_dev, plan["tol"])
    start = holdout_start(plan)
    hold_fc, hold_sg = fc[fc["date"] >= start], sg[sg["date"] >= start]
    if hold_fc.isna().any().any() or hold_sg.isna().any().any():
        raise RuntimeError("NaN in the synthetic holdout outputs")
    if [(r["event"], r["step"]) for r in recs] != [("begin", "vnc_forecast"), ("done", "vnc_forecast"), ("begin", "vnc_statistics"), ("done", "vnc_statistics")]:
        raise RuntimeError(f"unexpected opening records: {recs}")
    return {"seconds_total": time.time() - t0, "seconds_statistics": time.time() - t1, "n_days": len(df), "end": str(end.date()),
            "n_holdout_decisions": len(hold_sg), "n_holdout_forecast_rows": len(hold_fc), "continuity": cont, "summary": s1,
            "tables": tabs, "results_dir": res, "forecasts": fc, "signals": sg, "prices": df, "fake_vn_a": fc_a}


def preflight(plan: dict, raw: bool = True, workers: int | None = None) -> dict:
    """Everything that could fail later, before any holdout price is read (HOLDOUT_PLAN §6.1, §6.5):
    (raw) raw hashes (against the plan and VN-A's plan), end dates (dates only), load_vn30(last_day=2023-12-29) equal to the
    dev file; (b) dev reproduction by the holdout code path; (c) the whole thing on dev + synthetic days."""
    warnings.filterwarnings("ignore")
    rep, t0 = {}, time.time()
    if raw:
        bad = guard.data_differences(plan)
        if bad:
            raise RuntimeError(f"preflight: files differ from the frozen hashes: {bad}")
        vn_a = json.loads((guard.ROOT / VN_A_PLAN).read_text(encoding="utf-8"))["data_sha256"]
        if any(plan["data_sha256"].get(k) != vn_a[k] for k in RAW_KEYS):
            raise RuntimeError("preflight: raw hashes differ from VN-A's holdout_plan.json")
        end = pd.Timestamp(plan["holdout_end"])
        missing = [n for n in data.SOURCES if end not in data.source_dates(n)]
        if missing:
            raise RuntimeError(f"preflight: sources without the end date {end.date()}: {missing}")
        px = load_vn30_text_cut(DEV_LAST_PRICE_DAY)  # text cut BEFORE any number is parsed: no 2024+ price is parsed at all (§6.14)
        dev = read_dev_prices()
        a = px[["close", "low", "high"]]
        if not (a.index.equals(dev.index) and (a.to_numpy() == dev[["close", "low", "high"]].to_numpy()).all()):
            raise RuntimeError("preflight: text-cut load of the raw files (2023-12-29) differs from data/vn_c_dev/vn30_to_2023.csv")
        if guard.sha256(data_vnc.DEV_FILE) != "69c631edb5b169b5ba85e97a029d1ea8b940975dd418eebdb0dbbd9644306e8a":
            raise RuntimeError("preflight: dev file hash")
        rep["raw"] = "raw hashes ok; text-cut reader (<= 2023-12-29) + data.consolidate == vn30_to_2023.csv (close, low, high, exactly)"
        print("preflight raw:", rep["raw"])
    # (b)
    t = time.time()
    dev = read_dev_prices()
    out = assemble(dev, DEV_LAST_PRICE_DAY, workers)
    dev_fc, dev_sig = read_dev_results()
    rep["b"] = compare_with_dev(out.forecasts, out.signals, dev_fc, dev_sig, plan["tol"])
    rep["b_seconds"] = time.time() - t
    print(f"preflight (b): dev forecasts and signals reproduced, max diffs {({k: v for k, v in rep['b'].items() if k.startswith(('var', 'logscore', 'sig:'))})} ({rep['b_seconds']:.0f} s)")
    # (c)
    tmp = Path(tempfile.mkdtemp(prefix="vnc_preflight_"))
    try:
        c = synthetic_end_to_end(tmp)
    finally:
        _rmtree(tmp)
    rep["c"] = {k: c[k] for k in ("seconds_total", "seconds_statistics", "n_days", "end", "n_holdout_decisions", "n_holdout_forecast_rows", "continuity")}
    print(f"preflight (c): synthetic vnc_forecast + vnc_statistics ok on {c['n_days']} days ending {c['end']}, {c['n_holdout_decisions']} holdout "
          f"decisions, rows <= 2023-12-27 identical to (b), no NaN from 2024, {c['seconds_total']:.0f} s")
    rep["seconds"] = time.time() - t0
    print(f"preflight total {rep['seconds']:.0f} s")
    return rep


def preflight_etf(plan: dict) -> dict:
    """Part (b') of the preflight (§6.16): the ETF reader on the real file cut at 2023-12-29, mapped onto the dev calendar. Counts only
    (rows read, rows skipped after the cut without touching their price cell, rows with a return, anomaly days). Run by the user, not
    automatically: the LSEG licence of the university is not confirmed."""
    _, dev_sig, _ = resolve_dev_inputs()
    rep = etf_line.preflight_counts(guard.ROOT, plan, dev_sig, DEV_LAST_PRICE_DAY)
    rep["sha256_ok"] = True
    return rep


# ------------------------------------------------------------------ command line
def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", choices=sorted(guard.STEPS))
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--write-freeze", action="store_true")
    ap.add_argument("--preflight-etf", action="store_true", help="ETF reader on the real LSEG file cut at 2023-12-29; prints counts only. Run by the user")
    ap.add_argument("--compute-plan", action="store_true", help="write holdout_plan.json (rho and MDE from dev); refused once frozen")
    ap.add_argument("--resume-reason", default="", help="why a step that started and did not finish is restarted (logged)")
    a = ap.parse_args(argv)
    if a.compute_plan:
        if guard.read_freeze() is not None:
            raise SystemExit("holdout_plan.json is frozen")
        plan = make_plan()
        guard.PLAN_PATH.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({k: plan[k] for k in ("T_holdout", "rho", "rho_info", "mde")}, indent=2))
    elif a.write_freeze:
        print(json.dumps(guard.write_freeze(), indent=2))
    elif a.preflight:
        preflight(guard.load_plan())
    elif a.preflight_etf:
        print(json.dumps(preflight_etf(guard.load_plan()), indent=2))
    elif a.step:
        run_step(a.step, a.resume_reason)
    else:
        ap.error("give --step, --preflight, --write-freeze or --compute-plan")


if __name__ == "__main__":
    main()
