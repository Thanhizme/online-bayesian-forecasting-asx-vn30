"""Simulation study (PLAN section 6 and 8.15), run BEFORE any real-data result.

Two-regime Markov chains (sigma 0.7% / 1.6% per day, p(low->high) = 1/400, p(high->low) = 1/100), tails N or t_5
(equal sd), T = 2970, first 1224 days dropped for scoring; plus chains with no changepoint. Signals: BOCPD-N, BOCPD-t
(hysteresis 0.7/0.3), JM-fix (lambda 50), JM-vol (lambda 50), HMM2. No real data is used.

    A: mean 0 in both regimes, JM-fix label = larger downside deviation (feature 0) is bear.
    B: mean +0.08% (low) / -0.10% (high), JM-fix label = lower in-sample mean (as on real data).
Delay = days from the true change to the first correct signal (cash after low->high, long after high->low),
censored at the next true change (counted as missed). False alarm = switch to cash while the true regime is low.

Usage: python simulate.py [n_chains] --reason "<why>"   (22 processes; --reason is required)
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from vietnam.method2_bocpd_vs_jump import bocpd, hmm, jump, provenance, signals  # noqa: E402

RESULTS = HERE / "results"
TRIAL = "vnc_simulation"
T_SIM, DROP, REF_START = 2970, 1224, 230  # REF_START = position of 2013-01-01 in the real return series
P_LH, P_HL = 1 / 400, 1 / 100
SD_LOW, SD_HIGH, SD_CONST = 0.7, 1.6, 1.0
MU_B = (0.08, -0.10)
H_MAIN = 1 / 250
SEED = 20261125
CONFIGS = {  # name: (tail, mean_cfg, switching)
    "switch_N_A": ("N", "A", True), "switch_N_B": ("N", "B", True),
    "switch_t5_A": ("t5", "A", True), "switch_t5_B": ("t5", "B", True),
    "nochange_N": ("N", "A", False), "nochange_t5": ("t5", "A", False),
}
MODELS = ["BOCPD-N", "BOCPD-t", "JM-fix", "JM-vol", "HMM2"]


def simulate_chain(rng: np.random.Generator, tail: str, mean_cfg: str, switching: bool, T: int = T_SIM):
    """Returns (y in percent, regime in {0 low, 1 high})."""
    if switching:
        reg = np.empty(T, dtype=np.int64)
        reg[0] = int(rng.random() < P_LH / (P_LH + P_HL))
        u = rng.random(T)
        for t in range(1, T):
            reg[t] = (1 - reg[t - 1]) if u[t] < (P_HL if reg[t - 1] else P_LH) else reg[t - 1]
        sd = np.where(reg == 1, SD_HIGH, SD_LOW)
    else:
        reg = np.zeros(T, dtype=np.int64)
        sd = np.full(T, SD_CONST)
    eps = rng.standard_normal(T) if tail == "N" else rng.standard_t(5, T) * np.sqrt(3.0 / 5.0)
    mu = np.where(reg == 1, MU_B[1], MU_B[0]) if (mean_cfg == "B" and switching) else np.zeros(T)
    return mu + sd * eps, reg


def chain_signals(y: np.ndarray, mean_cfg: str) -> dict[str, np.ndarray]:
    """All five signals on one chain (weights 1/0 at each decision day; NaN -> long)."""
    out = {}
    for kind in ("N", "t"):
        res = bocpd.bocpd_run(y, kind, H_MAIN, 300)
        out[f"BOCPD-{kind}"] = bocpd.bocpd_signal(res, REF_START)["w_hyst"]
    out["JM-fix"] = jump.jm_path(y, jump.sortino_features(y), jump.LAM_FIX, "mean" if mean_cfg == "B" else "feat0")["w"]
    out["JM-vol"] = jump.jm_path(y, jump.vol_feature(y), jump.LAM_FIX, "feat0")["w"]
    out["HMM2"] = signals.hmm_signal(hmm.hmm_run(y)["p_high"])
    return {k: np.nan_to_num(v, nan=1.0) for k, v in out.items()}


def evaluate_signal(w: np.ndarray, reg: np.ndarray, start: int = DROP) -> dict:
    """Switches/yr, false alarms, cash share and detection events over days >= start.

    Plan metrics (PLAN 8.15): switches_yr, false_alarms_yr (switches to cash while the true regime is low, per calendar
    year), cash_share, delay (days from the true change to the first correct signal, censored at the next change).
    Extra, POST-HOC (added after the first simulation, not in the plan): low_years / n_false_alarms (so that false alarms
    can be divided by LOW-regime years), cash_low_days / low_days (cash share given a low regime), and per event
    `wrong_before` (signal in the wrong state on the day before the change) and `final` (the segment is cut by the end
    of the series, not by a next change)."""
    T = len(w)
    years = (T - start) / 252.0
    dw = np.diff(w[start - 1 :])
    sw = np.abs(dw) > 0
    low = reg[start:] == 0
    to_cash = (dw < 0) & low
    events = []
    chg = [t for t in range(start, T) if reg[t] != reg[t - 1]]
    for i, tau in enumerate(chg):
        end = chg[i + 1] if i + 1 < len(chg) else T
        want = 0.0 if reg[tau] == 1 else 1.0
        hit = np.nonzero(w[tau:end] == want)[0]
        events.append({"direction": "up" if reg[tau] == 1 else "down", "delay": float(hit[0]) if len(hit) else np.nan,
                       "wrong_before": bool(w[tau - 1] != want), "final": bool(i + 1 == len(chg))})
    return {"switches_yr": sw.sum() / years, "false_alarms_yr": to_cash.sum() / years,
            "cash_share": float((w[start:] == 0).mean()), "events": events,
            "n_false_alarms": int(to_cash.sum()), "low_years": float(low.sum() / 252.0),
            "low_days": int(low.sum()), "cash_low_days": int(((w[start:] == 0) & low).sum())}


def run_one(args):
    cfg, k, seed_seq = args
    tail, mean_cfg, switching = CONFIGS[cfg]
    rng = np.random.default_rng(seed_seq)
    y, reg = simulate_chain(rng, tail, mean_cfg, switching)
    sig = chain_signals(y, mean_cfg)
    rows, ev = [], []
    for m in MODELS:
        e = evaluate_signal(sig[m], reg)
        rows.append({"config": cfg, "chain": k, "model": m, "switches_yr": e["switches_yr"],
                     "false_alarms_yr": e["false_alarms_yr"], "cash_share": e["cash_share"],
                     "n_false_alarms": e["n_false_alarms"], "low_years": e["low_years"],
                     "low_days": e["low_days"], "cash_low_days": e["cash_low_days"]})
        ev += [{"config": cfg, "chain": k, "model": m, **d} for d in e["events"]]
    return rows, ev


def summarise(chains: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """One row per (config, model). Plan columns first; columns starting with `ph_` are POST-HOC additions."""
    out = []
    for (cfg, m), g in chains.groupby(["config", "model"], sort=False):
        e = events[(events.config == cfg) & (events.model == m)]
        row = {"config": cfg, "model": m, "n_chains": g.chain.nunique(), "switches_yr": g.switches_yr.mean(),
               "false_alarms_yr": g.false_alarms_yr.mean(), "cash_share": g.cash_share.mean()}
        for d in ("up", "down"):
            ed = e[e.direction == d].delay
            row[f"n_events_{d}"] = len(ed)
            row[f"miss_rate_{d}"] = ed.isna().mean() if len(ed) else np.nan
            row[f"median_delay_{d}"] = ed.median() if ed.notna().any() else np.nan
            row[f"q25_delay_{d}"] = ed.quantile(0.25) if ed.notna().any() else np.nan
            row[f"q75_delay_{d}"] = ed.quantile(0.75) if ed.notna().any() else np.nan
        # post-hoc
        ly = g.low_years.sum()
        row["ph_false_alarms_per_low_year"] = g.n_false_alarms.sum() / ly if ly > 0 else np.nan
        row["ph_cash_share_given_low"] = g.cash_low_days.sum() / g.low_days.sum() if g.low_days.sum() > 0 else np.nan
        for d in ("up", "down"):
            ed = e[e.direction == d]
            w = ed[ed.wrong_before]
            nf = ed[~ed.final]
            row[f"ph_share_already_in_target_{d}"] = 1.0 - ed.wrong_before.mean() if len(ed) else np.nan
            row[f"ph_n_wrong_before_{d}"] = len(w)
            row[f"ph_miss_rate_wrong_before_{d}"] = w.delay.isna().mean() if len(w) else np.nan
            row[f"ph_median_delay_wrong_before_{d}"] = w.delay.median() if w.delay.notna().any() else np.nan
            row[f"ph_n_final_segment_{d}"] = int(ed.final.sum())
            row[f"ph_miss_rate_final_segment_{d}"] = ed[ed.final].delay.isna().mean() if ed.final.any() else np.nan
            row[f"ph_miss_rate_excl_final_{d}"] = nf.delay.isna().mean() if len(nf) else np.nan
            row[f"ph_median_delay_excl_final_{d}"] = nf.delay.median() if nf.delay.notna().any() else np.nan
        out.append(row)
    return pd.DataFrame(out)


def main(n_chains: int = 200, workers: int = 22, reason: str = "") -> pd.DataFrame:
    if not reason.strip():
        raise ValueError("a reason is required (written to trials.jsonl)")
    code = provenance.start(TRIAL, reason, {"n_chains": n_chains, "seed": SEED})
    RESULTS.mkdir(exist_ok=True)
    root = np.random.SeedSequence(SEED)
    jobs = []
    cfg_seeds = root.spawn(len(CONFIGS))
    for ci, cfg in enumerate(CONFIGS):
        for k, ss in enumerate(cfg_seeds[ci].spawn(n_chains)):
            jobs.append((cfg, k, ss))
    rows, ev = [], []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for r, e in ex.map(run_one, jobs, chunksize=2):
            rows += r
            ev += e
    chains, events = pd.DataFrame(rows), pd.DataFrame(ev)
    chains.to_csv(RESULTS / "simulation_chains_daily.csv", index=False)
    events.to_csv(RESULTS / "simulation_events_daily.csv", index=False)
    summ = summarise(chains, events)
    summ.to_csv(RESULTS / "simulation_summary.csv", index=False)
    provenance.end(TRIAL, reason, {"n_chains": n_chains, "seed": SEED, "configs": list(CONFIGS), "models": MODELS},
                   "synthetic chains only (no real data)",
                   {"summary": json.loads(summ.round(5).to_json(orient="records"))}, code,
                   note="ph_ columns are post-hoc additions (added after the first simulation)")
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("n_chains", nargs="?", type=int, default=200)
    ap.add_argument("--reason", required=True, help="why this run is made (written to trials.jsonl)")
    a = ap.parse_args()
    pd.set_option("display.width", 250, "display.max_columns", 60)
    print(main(a.n_chains, reason=a.reason).round(3).to_string())
