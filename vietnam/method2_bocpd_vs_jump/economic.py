"""Descriptive economic layer (PLAN section 4 and 8.14, 8.17): long/cash backtests from 2017-01-01 with costs.

Uses core.backtest.run with given weights; cash earns 0. Costs per side 15 / 27.5 / 55 bps (30 / 55 / 110 round trip;
main 27.5). Main contrast BOCPD-hysteresis minus JM-CV at 27.5, lag 0, stationary bootstrap of the Sharpe difference
(mean block 21; 10 and 63 as sensitivity; B = 10000; percentile 95% CI). Nothing here enters the Holm family; the other
CIs are NOT multiplicity-adjusted. Lag sensitivity delays the weights; CV is NOT re-run.

Lag convention (review round 1): EVERY strategy is cash for the first k days from 2017-01-01 and then trades the
signal that was decided k days earlier (B&H, vol-target, constant exposures included). Switch counts include the entry
from cash (signals.switches_per_year).

POST-HOC additions (descriptive, added after the first run, labelled as such): net-return difference versus a
constant exposure equal to the strategy's own average exposure (hindsight benchmark), yearly table, chosen-lambda
counts and ex-post fixed-lambda Sharpes, summary of the per-refit JM cluster diagnosis.

Usage: python economic.py --reason "<why>"   (reads results/signals_daily.csv written by run.py)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from core import backtest  # noqa: E402
from vietnam.method2_bocpd_vs_jump import data_vnc, provenance, signals  # noqa: E402

RESULTS = HERE / "results"
TRIAL = "vnc_economic"
COSTS = (15.0, 27.5, 55.0)
MAIN_COST = 27.5
LAGS = (0, 1, 4, 9)
ECON_START = pd.Timestamp("2017-01-01")
BOOT_B, BOOT_SEED, BLOCKS = 10000, 20261125, (21, 10, 63)
SIGNALS = ("JM-CV", "JM-fix", "JM-vol", "BOCPD-hyst", "BOCPD-half", "HMM2")
STRATS = ["B&H", "VolTarget", "JM-CV", "JM-fix", "JM-vol", "BOCPD-hyst", "BOCPD-half", "HMM2", "ConstExposure",
          "ConstExposure-JMCV"]
CONST_OF = {"ConstExposure": "BOCPD-hyst", "ConstExposure-JMCV": "JM-CV"}  # constant exposure = mean exposure of ...
PAIRS_VS_CONST = (("BOCPD-hyst", "ConstExposure"), ("JM-CV", "ConstExposure-JMCV"))
switches_per_year = signals.switches_per_year


def net_returns(w: np.ndarray, y_next: np.ndarray, cost_side_bps: float) -> pd.DataFrame:
    cfg = backtest.BacktestConfig(sigma_star=0.01, cost_bps_side=cost_side_bps)
    return backtest.run(None, y_next, cfg, w=w)


def ann_return(r: np.ndarray) -> float:
    return float(np.prod(1.0 + r) ** (backtest.TRADING_DAYS / len(r)) - 1.0)


def breakeven_cost_bps(w: np.ndarray, w_bh: np.ndarray, y_next: np.ndarray) -> float:
    """Per-side cost (bps) at which the annualised net return of w equals that of B&H; NaN ('undetermined') if the gross
    return is not above B&H or the turnover is not above B&H, or if no crossing below 1000 bps exists."""
    g = lambda ww: ww * np.expm1(y_next)
    t = lambda ww: np.abs(np.diff(np.r_[0.0, ww]))
    if ann_return(g(w)) <= ann_return(g(w_bh)) or t(w).sum() <= t(w_bh).sum():
        return float("nan")
    f = lambda c: ann_return(g(w) - t(w) * c / 1e4) - ann_return(g(w_bh) - t(w_bh) * c / 1e4)
    if f(1000.0) > 0:
        return float("nan")
    return float(brentq(f, 0.0, 1000.0))


def _boot_idx(n: int, B: int, block: float, seed: int):
    from vietnam.method2_bocpd_vs_jump.significance import stationary_bootstrap_indices

    rng = np.random.default_rng(seed)
    for a in range(0, B, 500):
        yield a, stationary_bootstrap_indices(n, min(500, B - a), block, rng)


def sharpe_diff_bootstrap(ra: np.ndarray, rb: np.ndarray, block: float, B: int = BOOT_B, seed: int = BOOT_SEED) -> dict:
    """Paired stationary bootstrap of Sharpe(a) - Sharpe(b) (annualised, zero cash return)."""
    out = np.empty(B)
    for a, idx in _boot_idx(len(ra), B, block, seed):
        xa, xb = ra[idx], rb[idx]
        sa = xa.mean(axis=1) / xa.std(axis=1, ddof=1)
        sb = xb.mean(axis=1) / xb.std(axis=1, ddof=1)
        out[a : a + len(idx)] = (sa - sb) * np.sqrt(backtest.TRADING_DAYS)
    sh = lambda r: r.mean() / r.std(ddof=1) * np.sqrt(backtest.TRADING_DAYS)
    return {"diff": float(sh(ra) - sh(rb)), "lo": float(np.quantile(out, 0.025)), "hi": float(np.quantile(out, 0.975)),
            "block": block}


def mean_diff_bootstrap(ra: np.ndarray, rb: np.ndarray, block: float, B: int = BOOT_B, seed: int = BOOT_SEED) -> dict:
    """Paired stationary bootstrap of mean(ra - rb) x 252 (annualised arithmetic net-return difference), percentile CI."""
    d = np.asarray(ra, float) - np.asarray(rb, float)
    out = np.empty(B)
    for a, idx in _boot_idx(len(d), B, block, seed):
        out[a : a + len(idx)] = d[idx].mean(axis=1) * backtest.TRADING_DAYS
    return {"diff_ann": float(d.mean() * backtest.TRADING_DAYS), "lo": float(np.quantile(out, 0.025)),
            "hi": float(np.quantile(out, 0.975)), "block": block}


def build_weights(sig: pd.DataFrame, lag: int) -> dict[str, np.ndarray]:
    """Weights from 2017-01-01 for every strategy. Each strategy's signal is cut at the start FIRST and then delayed:
    cash for the first `lag` days, identically for all strategies."""
    start = int(np.searchsorted(sig.index.to_numpy(), np.datetime64(ECON_START)))
    n = len(sig) - start
    base = {name: sig[name].to_numpy()[start:] for name in SIGNALS}
    base["VolTarget"] = sig["VolTarget"].to_numpy()[start:]
    base["B&H"] = np.ones(n)
    out = {k: signals.lag_weights(v, lag) for k, v in base.items()}
    for name, src in CONST_OF.items():  # exposure level from the UNLAGGED signal, then the same lag
        out[name] = signals.lag_weights(np.full(n, float(base[src].mean())), lag)
    return out


def run_all(sig: pd.DataFrame) -> dict:
    start = int(np.searchsorted(sig.index.to_numpy(), np.datetime64(ECON_START)))
    y = sig["y_next"].to_numpy()[start:]  # decimal log return of the holding period
    res = {"table": [], "lag": [], "boot": [], "breakeven": []}
    base = build_weights(sig, 0)
    for c in COSTS:
        for name in STRATS:
            w = base[name]
            m = backtest.metrics(net_returns(w, y, c))
            res["table"].append({"strategy": name, "cost_bps_side": c, "sharpe": m["sharpe"], "ann_return": m["ann_return"],
                                 "ann_vol": m["ann_vol"], "max_drawdown": m["max_drawdown"], "avg_weight": m["avg_weight"],
                                 "cash_share": float((w == 0).mean()), "switches_yr": switches_per_year(w),
                                 "turnover_yr": m["turnover_ann"]})
    for name in STRATS:
        if name != "B&H":
            res["breakeven"].append({"strategy": name, "breakeven_bps_side": breakeven_cost_bps(base[name], base["B&H"], np.asarray(y))})
    for lag in LAGS:
        wl = build_weights(sig, lag)
        for name in STRATS:
            m = backtest.metrics(net_returns(wl[name], y, MAIN_COST))
            res["lag"].append({"strategy": name, "lag": lag, "sharpe": m["sharpe"], "ann_return": m["ann_return"]})
    r27 = {n: net_returns(base[n], y, MAIN_COST)["ret"].to_numpy() for n in STRATS}
    for block in BLOCKS:
        res["boot"].append({"pair": "BOCPD-hyst - JM-CV", **sharpe_diff_bootstrap(r27["BOCPD-hyst"], r27["JM-CV"], block)})
    for name in STRATS:
        if name != "B&H":
            res["boot"].append({"pair": f"{name} - B&H", **sharpe_diff_bootstrap(r27[name], r27["B&H"], 21)})
    return {k: pd.DataFrame(v) for k, v in res.items()}


def posthoc(sig: pd.DataFrame, lam: pd.DataFrame | None, refits: pd.DataFrame | None) -> dict:
    """POST-HOC descriptive tables (not in the plan). All at 27.5 bps per side, lag 0, from 2017-01-01."""
    start = int(np.searchsorted(sig.index.to_numpy(), np.datetime64(ECON_START)))
    y = sig["y_next"].to_numpy()[start:]
    idx = sig.index[start:]
    base = build_weights(sig, 0)
    r = {n: net_returns(base[n], y, MAIN_COST)["ret"].to_numpy() for n in STRATS}
    out = {}
    rows = []
    for a, b in PAIRS_VS_CONST:
        for block in BLOCKS:
            rows.append({"strategy": a, "vs_constant": b, "avg_exposure": float(base[a].mean()), **mean_diff_bootstrap(r[a], r[b], block)})
    out["posthoc_vs_constant"] = pd.DataFrame(rows)
    yr = []
    for name in STRATS:
        s = pd.Series(r[name], index=idx)
        for year, g in s.groupby(s.index.year):
            sd = g.std(ddof=1)
            yr.append({"strategy": name, "year": int(year), "total_return": float((1 + g).prod() - 1),
                       "sharpe": float(g.mean() / sd * np.sqrt(252)) if sd > 0 else np.nan,
                       "cash_share": float((pd.Series(base[name], index=idx)[g.index] == 0).mean())})
    out["posthoc_yearly"] = pd.DataFrame(yr)
    lrows = []
    if lam is not None:
        for k, v in lam["lambda"].value_counts().sort_index().items():
            lrows.append({"kind": "CV chosen (months)", "lambda": float(k), "n_months": int(v), "sharpe": np.nan, "ann_return": np.nan})
    for col in [c for c in sig.columns if c.startswith("JM-lam")]:
        w = signals.lag_weights(sig[col].to_numpy()[start:], 0)
        m = backtest.metrics(net_returns(w, y, MAIN_COST))
        lrows.append({"kind": "fixed-lambda path, EX POST (hindsight, not a usable rule)", "lambda": float(col[6:]), "n_months": np.nan,
                      "sharpe": m["sharpe"], "ann_return": m["ann_return"], "cash_share": float((w == 0).mean()),
                      "switches_yr": switches_per_year(w)})
    out["posthoc_lambda"] = pd.DataFrame(lrows)
    if refits is not None:
        g = refits.groupby(["model", "lambda"])
        out["posthoc_jm_refit_summary"] = g.agg(
            n_refits=("r", "size"), n_single_state=("n_states", lambda s: int((s < 2).sum())),
            median_share_bear=("share_bear", "median"), median_mean_bear=("mean_bear", "median"),
            median_mean_other=("mean_other", "median"), median_sd_bear=("sd_bear", "median"),
            median_sd_other=("sd_other", "median"), median_sd_ratio=("sd_ratio", "median"),
            n_bear_majority=("share_bear", lambda s: int((s > 0.5).sum())),
            n_bear_lower_vol=("sd_ratio", lambda s: int((s < 1).sum()))).reset_index()
    return out


def main(reason: str) -> None:
    names = ("signals_daily.csv", "jm_cv_lambda.csv", "jm_refit_diagnosis.csv")
    code = provenance.start(TRIAL, reason, {"inputs_sha256": provenance.input_hashes({n: RESULTS / n for n in names})})
    sig = data_vnc.read_results("signals_daily.csv", date_cols=("date", "outcome_end")).set_index("date")
    lam = data_vnc.read_results("jm_cv_lambda.csv", unique_on=("decision_idx",), sorted_within=())
    refits = data_vnc.read_results("jm_refit_diagnosis.csv", unique_on=("model", "lambda", "r"),
                                   sorted_within=("model", "lambda"))
    out = run_all(sig)
    ph = posthoc(sig, lam, refits)
    for k, v in out.items():
        v.to_csv(RESULTS / f"economic_{k}.csv", index=False)
    for k, v in ph.items():
        v.to_csv(RESULTS / f"economic_{k}.csv", index=False)
    provenance.end(TRIAL, reason, {"costs_bps_side": COSTS, "main_cost": MAIN_COST, "lags": LAGS,
                                   "boot": [BOOT_B, BLOCKS, BOOT_SEED], "start": str(ECON_START.date())},
                   "dev decisions 2017-01-01..2023 (outcomes before 2024)",
                   {k: json.loads(v.to_json(orient="records")) for k, v in {**out, **ph}.items()}, code,
                   note="descriptive; CIs not multiplicity-adjusted; no causal claim; posthoc_* tables added after run 1")
    pd.set_option("display.width", 250, "display.max_columns", 30)
    for k, v in {**out, **ph}.items():
        print(k)
        print(v.round(4).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", required=True)
    main(ap.parse_args().reason)
