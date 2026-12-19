"""Forecast comparison tests (PLAN section 5 and 8.13): DM on the log score with h = 2, HAC lag 7 (21 as sensitivity),
HLN correction, Holm over D1-D4 only; stationary-bootstrap sensitivity; QLIKE, drop-5, yearly means, M1 (descriptive).

Usage: python significance.py --reason "<why>"   (reads results/forecasts_daily.csv written by run.py)
Bootstrap p-value = (1 + k) / (B + 1) with k = number of bootstrap |mean - m| >= |m| (never exactly 0).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from core import evaluate, stats_tests, trials  # noqa: E402
from vietnam.method2_bocpd_vs_jump import data_vnc, provenance  # noqa: E402

RESULTS = HERE / "results"
TRIAL = "vnc_significance"
MAIN = "BOCPD-t"
D_TESTS = {"D1": "STATIC-t", "D2": "BOCPD-N", "D3": "EWMA-t", "D4": "GARCH-t"}
LAG_MAIN, LAG_SENS = 7, 21
BOOT_B, BOOT_BLOCK, BOOT_SEED = 10000, 21, 20261125


def stationary_bootstrap_indices(n: int, B: int, mean_block: float, rng: np.random.Generator) -> np.ndarray:
    """Politis-Romano stationary bootstrap: B x n index matrix; a new block starts with prob 1/mean_block."""
    p = 1.0 / mean_block
    idx = np.empty((B, n), dtype=np.int64)
    idx[:, 0] = rng.integers(0, n, B)
    new = rng.random((B, n)) < p
    starts = rng.integers(0, n, (B, n))
    for t in range(1, n):
        idx[:, t] = np.where(new[:, t], starts[:, t], (idx[:, t - 1] + 1) % n)
    return idx


def bootstrap_mean_test(d: np.ndarray, B: int = BOOT_B, block: float = BOOT_BLOCK, seed: int = BOOT_SEED) -> dict:
    """Stationary-bootstrap CI (percentile, 95%) and two-sided p of mean(d) = 0 (centred statistic)."""
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    means = np.empty(B)
    for a in range(0, B, 1000):
        means[a : a + 1000] = d[stationary_bootstrap_indices(len(d), min(1000, B - a), block, rng)].mean(axis=1)
    m = d.mean()
    k = int((np.abs(means - m) >= abs(m)).sum())
    p = (1.0 + k) / (B + 1.0)
    return {"mean": float(m), "lo": float(np.quantile(means, 0.025)), "hi": float(np.quantile(means, 0.975)), "p_boot": p}


def scores_from_frame(f: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Wide log-score and QLIKE tables (rows = decision date, columns = model) from the long forecast table."""
    ls = f.pivot(index="date", columns="model", values="logscore")
    ql = f.assign(q=evaluate.qlike(f["proxy_next"].to_numpy(), f["var"].to_numpy())).pivot(
        index="date", columns="model", values="q")
    return ls, ql


def load_forecasts() -> pd.DataFrame:
    """Guarded read of results/forecasts_daily.csv (no NaT, nothing after 2023-12-31 also in outcome_end, unique (date, model))."""
    return data_vnc.read_results("forecasts_daily.csv", date_cols=("date", "outcome_end"), unique_on=("date", "model"))


def load_scores() -> tuple[pd.DataFrame, pd.DataFrame]:
    return scores_from_frame(load_forecasts())


def d_table(ls: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, other in D_TESTS.items():
        d = (ls[MAIN] - ls[other]).to_numpy()
        a, b = stats_tests.dm_test(d, lag=LAG_MAIN, h=2), stats_tests.dm_test(d, lag=LAG_SENS, h=2)
        bt = bootstrap_mean_test(d)
        keep = np.argsort(-np.abs(d))[5:]
        drop5 = stats_tests.dm_test(d[np.sort(keep)], lag=LAG_MAIN, h=2)
        rows.append({"test": name, "vs": other, "T": a["T"], "mean_diff": a["mean_diff"], "stat": a["stat"], "p": a["p"],
                     "p_lag21": b["p"], "boot_lo": bt["lo"], "boot_hi": bt["hi"], "p_boot": bt["p_boot"],
                     "mean_diff_drop5": drop5["mean_diff"], "p_drop5": drop5["p"]})
    df = pd.DataFrame(rows)
    df["p_holm"] = stats_tests.holm(df["p"].to_numpy())
    return df


def extra_tables(ls: pd.DataFrame, ql: pd.DataFrame) -> dict[str, pd.DataFrame]:
    yearly = pd.DataFrame({o: (ls[MAIN] - ls[o]).groupby(ls.index.year).mean() for o in ls.columns if o != MAIN})
    qrows = []
    for o in ql.columns:
        if o == MAIN:
            continue
        d = (ql[o] - ql[MAIN]).dropna().to_numpy()  # positive: BOCPD-t has lower QLIKE
        r = stats_tests.dm_test(d, lag=LAG_MAIN, h=2)
        qrows.append({"vs": o, "mean_qlike_diff(other-main)": r["mean_diff"], "stat": r["stat"], "p_descriptive": r["p"]})
    allrows = []
    for o in ls.columns:
        if o == MAIN:
            continue
        r = stats_tests.dm_test((ls[MAIN] - ls[o]).dropna().to_numpy(), lag=LAG_MAIN, h=2)
        allrows.append({"vs": o, "mean_logscore_diff(main-other)": r["mean_diff"], "stat": r["stat"], "p_descriptive": r["p"]})
    return {"yearly": yearly, "qlike": pd.DataFrame(qrows), "all_models": pd.DataFrame(allrows)}


def m1_table(ls: pd.DataFrame, y_next: pd.Series) -> pd.DataFrame:
    """BOCPD-t vs the frozen VN-A EWMA(0.94) and BEST (highest mean log score on dev; chosen ex post, optimistic).
    Matched on the decision date; y_next must agree to 1e-10. Descriptive: VN-A used a range proxy, other information."""
    a = data_vnc.load_vn_a_forecasts()
    best = a.groupby("model")["logscore"].mean().idxmax()
    rows = []
    for label, name in (("EWMA", "EWMA(0.94)"), ("BEST", best)):
        g = a[a.model == name].set_index("date")
        common = ls.index.intersection(g.index)
        gap = float(np.abs(g.loc[common, "y_next"].to_numpy() - y_next.loc[common].to_numpy()).max())
        if gap > 1e-10:
            raise ValueError(f"y_next mismatch with VN-A for {name}: {gap}")
        d = (ls.loc[common, MAIN] - g.loc[common, "logscore"]).to_numpy()
        r = stats_tests.dm_test(d, lag=LAG_MAIN, h=2)
        rows.append({"vn_a_model": name, "label": label, "n_matched": len(common), "max_abs_y_gap": gap,
                     "mean_diff(BOCPD-t - VN-A)": r["mean_diff"], "stat": r["stat"], "p_descriptive": r["p"]})
    return pd.DataFrame(rows)


def main(reason: str) -> None:
    code = provenance.start(TRIAL, reason, {"inputs_sha256": provenance.input_hashes(
        {"forecasts_daily.csv": RESULTS / "forecasts_daily.csv"})})
    f = load_forecasts()
    ls, ql = scores_from_frame(f)
    d = d_table(ls)
    ex = extra_tables(ls, ql)
    y_next = f[f.model == MAIN].set_index("date")["y_next"]
    m1 = m1_table(ls, y_next)
    d.to_csv(RESULTS / "dm_main.csv", index=False)
    for k, v in ex.items():
        v.to_csv(RESULTS / f"dm_{k}.csv")
    m1.to_csv(RESULTS / "m1_vn_a.csv", index=False)
    provenance.end(TRIAL, reason, {"lag": LAG_MAIN, "lag_sens": LAG_SENS, "boot": [BOOT_B, BOOT_BLOCK, BOOT_SEED],
                   "holm_family": list(D_TESTS), "boot_p": "(1+k)/(B+1)"},
                   "dev 2015-01-01..2023-12-29 (decisions; outcomes before 2024)",
                   {"D": json.loads(d.to_json(orient="records")), "M1": json.loads(m1.to_json(orient="records"))}, code,
                   note="DM log score h=2 HAC; Holm over D1-D4 only; everything else descriptive")
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(d.round(4).to_string())
    print(m1.round(4).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", required=True)
    main(ap.parse_args().reason)
