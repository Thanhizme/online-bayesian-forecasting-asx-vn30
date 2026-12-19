"""Step 6: Diebold-Mariano tests (pre-registered contrasts, Holm-adjusted) and a
Model Confidence Set on the development split. Reads the daily forecasts written
by run.py; run that first.

    python australia/method1_bayes_forgetting/significance.py

Dev has been used for 4 design trials, so these p-values are EXPLORATORY.
Confirmatory evidence comes only from the sealed holdout.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from australia import data  # noqa: E402
from core import splits, trials  # noqa: E402
from core.stats_tests import dm_test, holm, newey_west_lag  # noqa: E402

B = "BayesHAR(lam={})"
# (id, model A, model B, question). d_t = logscore_A - logscore_B; positive favours A.
CONTRASTS = [
    ("H1a", B.format(0.999) + "+cal", B.format(1.0) + "+cal", "forgetting lam=0.999 (base, cal)"),
    ("H1b", B.format(0.998) + "+cal", B.format(1.0) + "+cal", "forgetting lam=0.998 (base, cal)"),
    ("H1c", B.format(0.995) + "+cal", B.format(1.0) + "+cal", "forgetting lam=0.995 (base, cal)"),
    ("H1d", B.format(0.999) + "+US+IV+cal", B.format(1.0) + "+US+IV+cal", "forgetting lam=0.999 (+US+IV, cal)"),
    ("H1e", B.format(0.998) + "+US+IV+cal", B.format(1.0) + "+US+IV+cal", "forgetting lam=0.998 (+US+IV, cal)"),
    ("H1f", B.format(0.995) + "+US+IV+cal", B.format(1.0) + "+US+IV+cal", "forgetting lam=0.995 (+US+IV, cal)"),
    ("H2", B.format(1.0) + "+US+cal", B.format(1.0) + "+cal", "US overnight signal"),
    ("H3", B.format(1.0) + "+US+IV+cal", B.format(1.0) + "+US+cal", "A-VIX"),
    ("H4", B.format(1.0) + "+US+IV+cal", B.format(1.0) + "+US+IV", "calibration"),
    ("H5", B.format(1.0) + "+US+IV+cal", "GARCH(1,1)-t", "best HAR vs GARCH-t"),
    ("H6", B.format(1.0) + "+US+IV+cal", "EWMA(0.94)+cal", "best HAR vs EWMA"),
]
# Trial 6 family (SMC tier), tested separately with its own Holm adjustment.
SM = "SMC-{}(lam={})+US+IV+cal"
CONTRASTS_T6 = [
    ("V1", SM.format("N", 1.0), B.format(1.0) + "+US+IV+cal", "validation: SMC-Normal vs closed form (expect 0)"),
    ("H7a", SM.format("t", 1.0), SM.format("N", 1.0), "Student-t vs Normal errors, lam=1"),
    ("H7b", SM.format("t", 0.995), SM.format("N", 0.995), "Student-t vs Normal errors, lam=0.995"),
]
# Confirmatory family for the holdout (pre-registered in trials.md before unsealing).
BEST = B.format(1.0) + "+US+IV+cal"
CONFIRM = [
    ("C1", B.format(0.995) + "+US+IV+cal", BEST, "forgetting lam=0.995 vs lam=1"),
    ("C2", BEST, B.format(1.0) + "+cal", "US + A-VIX jointly"),
    ("C3", BEST, B.format(1.0) + "+US+IV", "calibration"),
    ("C4", BEST, "GARCH(1,1)-t", "best HAR vs GARCH-t"),
    ("C5", BEST, "EWMA(0.94)+cal", "best HAR vs EWMA"),
    ("C6", SM.format("t", 1.0), SM.format("N", 1.0), "Student-t vs Normal (SMC, lam=1)"),
]
SHARPE_BOOT_REPS, SHARPE_BOOT_BLOCK = 5000, 20
MCS_SIZE, MCS_REPS, MCS_BLOCK, SEED = 0.10, 10_000, 10, 20261119


def sharpe_diff_ci(ex_a: np.ndarray, ex_b: np.ndarray, reps: int, block: int, seed: int) -> tuple[float, float, float]:
    """Annualised Sharpe(A) - Sharpe(B) on excess returns, with a stationary-bootstrap 90% CI."""
    from arch.bootstrap import StationaryBootstrap

    def sr(x):
        return x.mean() / x.std(ddof=1) * np.sqrt(252)

    point = sr(ex_a) - sr(ex_b)
    bs = StationaryBootstrap(block, ex_a, ex_b, seed=seed)
    draws = np.array([sr(a) - sr(b) for (a, b), _ in bs.bootstrap(reps)])
    return point, *np.quantile(draws, [0.05, 0.95])


def holdout_backtest(fc: pd.DataFrame) -> pd.DataFrame:
    """Primary trading comparison on the holdout: rule R3, 40 bps RT, vs buy-and-hold."""
    from core import backtest, features
    from australia import data as d

    raw, _ = d.load_prices("datanalysis")
    p, _ = d.clean(raw, last_day=d.last_complete_day())
    f = features.build(p)
    nxt = pd.Series(f.index, index=f.index).shift(-1)
    sigma_star = float(f.loc[nxt <= d.WARMUP_END, "y"].dropna().std())
    out = []
    g0 = fc[fc["model"] == BEST].sort_values("date")
    bh = backtest.run(None, g0["y_next"].to_numpy(), backtest.BacktestConfig(sigma_star=sigma_star),
                      w=np.ones(len(g0)), cash_next=g0["cash_next"].to_numpy())
    ex_bh = (bh["ret"] - bh["cash"]).to_numpy()
    for m in [BEST, "GARCH(1,1)-t", "EWMA(0.94)", SM.format("t", 1.0)]:
        g = fc[fc["model"] == m].sort_values("date")
        cfg = backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=20.0, **backtest.RULES["R3"])
        pnl = backtest.run(g["var"].to_numpy(), g["y_next"].to_numpy(), cfg, cash_next=g["cash_next"].to_numpy())
        ex = (pnl["ret"] - pnl["cash"]).to_numpy()
        pt, lo, hi = sharpe_diff_ci(ex, ex_bh, SHARPE_BOOT_REPS, SHARPE_BOOT_BLOCK, SEED)
        out.append({"model": m, **backtest.metrics(pnl), "sharpe_minus_buyhold": pt, "ci90_lo": lo, "ci90_hi": hi})
    out.append({"model": "Buy&Hold STW", **backtest.metrics(bh)})
    return pd.DataFrame(out)


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev", choices=["dev", "holdout"])
    ap.add_argument("--unseal-holdout", action="store_true")
    args = ap.parse_args()
    if args.split == "holdout":
        return main_holdout(args.unseal_holdout)
    fc = pd.read_csv(HERE / "results" / "au_a_forecasts_dev_daily.csv", parse_dates=["date", "outcome_end"])
    fc = splits.select(fc, "dev", dev_start=data.DEV_START)
    ls = fc.pivot(index="date", columns="model", values="logscore")
    T = len(ls)
    print(f"Dev decisions: {ls.index.min().date()} .. {ls.index.max().date()}, T = {T}, NW lag = {newey_west_lag(T)}")

    rows = []
    for cid, a, b, q in CONTRASTS:
        r = dm_test((ls[a] - ls[b]).to_numpy())
        rows.append({"id": cid, "question": q, "A": a, "B": b, **r})
    dm = pd.DataFrame(rows)
    dm["p_holm"] = holm(dm["p"].to_numpy())
    rows6 = [{"id": cid, "question": q, "A": a, "B": b, **dm_test((ls[a] - ls[b]).to_numpy())}
             for cid, a, b, q in CONTRASTS_T6 if a in ls and b in ls]
    dm6 = pd.DataFrame(rows6)
    if len(dm6):
        h = dm6["id"].str.startswith("H")
        dm6.loc[h, "p_holm"] = holm(dm6.loc[h, "p"].to_numpy())
        dm6["mean_abs_diff"] = [float((ls[a] - ls[b]).abs().mean()) for a, b in zip(dm6["A"], dm6["B"])]
        dm = pd.concat([dm, dm6], ignore_index=True)
    dm["verdict_5pct"] = np.where(dm["p_holm"].isna(), "(validation)",
                                  np.where(dm["p_holm"] < 0.05, np.where(dm["mean_diff"] > 0, "A better", "B better"), "no difference"))

    from arch.bootstrap import MCS

    mcs = MCS(-ls, size=MCS_SIZE, reps=MCS_REPS, block_size=MCS_BLOCK, method="R", bootstrap="stationary", seed=SEED)
    mcs.compute()
    pv = mcs.pvalues["Pvalue"].rename("mcs_pvalue")
    mcs_tab = pd.concat([ls.mean().rename("mean_logscore"), pv], axis=1).sort_values("mean_logscore", ascending=False)
    mcs_tab["in_MCS_90"] = mcs_tab.index.isin(mcs.included)

    pd.set_option("display.width", 250, "display.max_colwidth", 40, "display.float_format", "{:.5f}".format)
    print("\n=== Diebold-Mariano on daily log score (d = A - B; >0 favours A) ===")
    print(dm[["id", "question", "mean_diff", "stat", "p", "p_holm", "verdict_5pct"]].to_string(index=False))
    print("(V1 and H7 form a separate family: Holm is applied within H7a-b only; V1 is a validation check)")
    print(f"\n=== Model Confidence Set (size {MCS_SIZE}, R method, stationary bootstrap, block {MCS_BLOCK}, {MCS_REPS} reps) ===")
    print(mcs_tab.to_string())

    out = HERE / "results"
    dm.to_csv(out / "au_a_dm_dev.csv", index=False)
    mcs_tab.to_csv(out / "au_a_mcs_dev.csv")
    trials.log_trial(
        HERE / "trials.jsonl",
        name="AU-A step 6: DM + MCS (analysis, pre-registered)",
        split="dev",
        config={"contrasts": [c[:3] for c in CONTRASTS], "nw_lag": newey_west_lag(T), "hln": True, "holm": True,
                "mcs": {"size": MCS_SIZE, "reps": MCS_REPS, "block": MCS_BLOCK, "method": "R", "seed": SEED}},
        results={"dm": dm[["id", "mean_diff", "stat", "p", "p_holm"]].round(6).to_dict(orient="records"),
                 "mcs_included": list(mcs.included)},
        note="exploratory: dev used for 4 trials",
    )
    print("\nSaved results/au_a_dm_dev.csv, results/au_a_mcs_dev.csv; logged to trials.jsonl")


def main_holdout(unseal: bool) -> None:
    """Confirmatory analysis: run ONCE, after run.py --unseal-holdout."""
    fc = pd.read_csv(HERE / "results" / "au_a_forecasts_holdout_daily.csv", parse_dates=["date", "outcome_end"])
    fc = splits.select(fc, "holdout", dev_start=data.DEV_START, unseal=unseal)
    ls = fc.pivot(index="date", columns="model", values="logscore")
    if not ls.notna().all().all():  # every model must be scored on every holdout day (same T everywhere)
        bad = ls.columns[ls.isna().any()].tolist()
        raise RuntimeError(f"NaN log scores on the holdout for {bad}; fix before analysing")
    T = len(ls)
    print(f"HOLDOUT decisions: {ls.index.min().date()} .. {ls.index.max().date()}, T = {T}, NW lag = {newey_west_lag(T)}")

    # Reproducibility check (pre-registered): the dev rows of the holdout run must equal the saved dev run.
    full = pd.read_csv(HERE / "results" / "au_a_forecasts_holdout_daily.csv", parse_dates=["date", "outcome_end"])
    old = pd.read_csv(HERE / "results" / "au_a_forecasts_dev_daily.csv", parse_dates=["date", "outcome_end"])
    j = old.merge(full, on=["date", "model"], suffixes=("_old", "_new"))
    repro_max = float((j["var_old"] - j["var_new"]).abs().max() / j["var_old"].abs().max()) if len(j) else np.nan
    print(f"Reproducibility of dev rows: {len(j)} matched rows, max relative var difference {repro_max:.2e}")

    dm = pd.DataFrame([{"id": c, "question": q, "A": a, "B": b, **dm_test((ls[a] - ls[b]).to_numpy())}
                       for c, a, b, q in CONFIRM])
    dm["p_holm"] = holm(dm["p"].to_numpy())
    dm["verdict_5pct"] = np.where(dm["p_holm"] < 0.05, np.where(dm["mean_diff"] > 0, "A better", "B better"), "no difference")

    # Secondary, DESCRIPTIVE (pre-registered): per-year mean differences and DM without the 5 largest |d| days.
    sec = []
    for c, a, b, _ in CONFIRM:
        d = ls[a] - ls[b]
        keep = d.abs().sort_values().index[:-5]
        tr = dm_test(d.loc[keep].sort_index().to_numpy())
        row = {"id": c, "trimmed5_mean_diff": tr["mean_diff"], "trimmed5_p": tr["p"]}
        row.update({f"mean_{y}": float(v) for y, v in d.groupby(d.index.year).mean().items()})
        sec.append(row)
    sec = pd.DataFrame(sec)

    from arch.bootstrap import MCS

    def run_mcs(frame):
        m = MCS(-frame, size=MCS_SIZE, reps=MCS_REPS, block_size=MCS_BLOCK, method="R", bootstrap="stationary", seed=SEED)
        m.compute()
        tab = pd.concat([frame.mean().rename("mean_logscore"), m.pvalues["Pvalue"].rename("mcs_pvalue")], axis=1)
        tab = tab.sort_values("mean_logscore", ascending=False)
        tab["in_MCS_90"] = tab.index.isin(m.included)
        return m, tab

    mcs, mcs_tab = run_mcs(ls)
    # Secondary: MCS without SMC-N (a Monte Carlo copy of BayesHAR), descriptive.
    _, mcs_tab2 = run_mcs(ls[[c for c in ls.columns if not c.startswith("SMC-N")]])
    bt = holdout_backtest(fc)

    pd.set_option("display.width", 250, "display.max_colwidth", 40, "display.float_format", "{:.5f}".format)
    print("\n=== CONFIRMATORY Diebold-Mariano (holdout, Holm over C1-C6) ===")
    print(dm[["id", "question", "mean_diff", "stat", "p", "p_holm", "verdict_5pct"]].to_string(index=False))
    print("\n=== Secondary (descriptive): DM without the 5 largest |d| days; mean d per year ===")
    print(sec.to_string(index=False))
    print("\n=== Model Confidence Set (holdout) ===")
    print(mcs_tab.to_string())
    print("\n=== Secondary (descriptive): MCS without SMC-N models ===")
    print(mcs_tab2[mcs_tab2["in_MCS_90"]].to_string())
    print("\nNote: QLIKE in run.py output is measured against the (biased) proxy and is NOT evidence for or against calibration.")
    print("\n=== Trading (rule R3, 40 bps RT), Sharpe in excess of cash; 90% stationary-bootstrap CI of Sharpe - buy&hold ===")
    print(bt.to_string(index=False))
    out = HERE / "results"
    dm.to_csv(out / "au_a_dm_holdout.csv", index=False)
    mcs_tab.to_csv(out / "au_a_mcs_holdout.csv")
    bt.to_csv(out / "au_a_trading_holdout.csv", index=False)
    sec.to_csv(out / "au_a_secondary_holdout.csv", index=False)
    mcs_tab2.to_csv(out / "au_a_mcs_holdout_no_smcN.csv")
    trials.log_trial(HERE / "trials.jsonl", name="AU-A HOLDOUT confirmatory analysis", split="holdout",
                     config={"contrasts": [c[:3] for c in CONFIRM], "holm": True,
                             "mcs": {"size": MCS_SIZE, "reps": MCS_REPS, "block": MCS_BLOCK},
                             "trading": {"rule": "R3", "cost_bps_rt": 40, "boot_reps": SHARPE_BOOT_REPS,
                                         "boot_block": SHARPE_BOOT_BLOCK}},
                     results={"reproducibility_max_rel_var_diff": repro_max,
                              "secondary": sec.round(6).to_dict(orient="records"),
                              "dm": dm[["id", "mean_diff", "p", "p_holm"]].round(6).to_dict(orient="records"),
                              "mcs_included": list(mcs.included), "trading": bt.round(5).to_dict(orient="records")},
                     note="confirmatory; run once")


if __name__ == "__main__":
    main()
