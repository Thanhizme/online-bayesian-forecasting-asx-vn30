"""VN-A statistics. C1-C6, V1, the forgetting table, trimming, consensus-days-only, single-source
robustness, MCS and R3 trading were pre-registered in trials.md before any VN model run. The
extras (confidence intervals, range sensitivity, tail-adjusted C5, R3 offsets) were
added on 2026-11-25 after the dev results: post hoc on dev, fixed in advance for the holdout.

    python vietnam/method1_bayes_forgetting/significance.py                    # dev
    python vietnam/method1_bayes_forgetting/significance.py --split holdout --unseal-holdout   # once

Dev: the design was fixed from AU-A before seeing VN data, so the dev contrasts C1-C6
are a pre-registered REPLICATION test of the AU-A findings (not a design search).
They are still called "dev" results; the confirmatory test is the sealed 2024+ holdout.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from core import backtest, splits, trials  # noqa: E402
from core.stats_tests import dm_test, holm, newey_west_lag  # noqa: E402
from vietnam.method1_bayes_forgetting import holdout_guard, run as vn_run  # noqa: E402

DEV_START = pd.Timestamp("2015-01-01")
B = "BayesHAR(lam={})"
SM = "SMC-{}(lam={})+US+cal"
BEST = B.format(1.0) + "+US+cal"
# (id, A, B, question); d_t = logscore_A - logscore_B, positive favours A
CONFIRM = [
    ("C1", B.format(0.995) + "+US+cal", BEST, "forgetting lam=0.995 vs lam=1"),
    ("C2", BEST, B.format(1.0) + "+cal", "US overnight signal"),
    ("C3", BEST, B.format(1.0) + "+US", "calibration"),
    ("C4", BEST, "GARCH(1,1)-t", "best HAR vs GARCH-t"),
    ("C5", BEST, "EWMA(0.94)+cal", "best HAR vs EWMA"),
    ("C6", SM.format("t", 1.0), SM.format("N", 1.0), "Student-t vs Normal (SMC, lam=1)"),
]
VALIDATION = ("V1", SM.format("N", 1.0), BEST, "SMC-Normal vs closed form: mean |d| must be < 0.001")
FAMILIES = {"base+cal": "+cal", "+US+cal": "+US+cal", "base": "", "+US": "+US"}
MCS_SIZE, MCS_REPS, MCS_BLOCK, SEED = 0.10, 10_000, 10, 20261122
SHARPE_BOOT_REPS, SHARPE_BOOT_BLOCK = 5000, 20
CENTRAL_SIDE = 27.5  # 55 bps round trip
MIN_SENSITIVITY_N = 300
SPREAD_TOL = 0.01  # a day is doubtful if two admissible sources differ by > 1% on high or low


def load(split: str, tag: str = "") -> pd.DataFrame:
    return pd.read_csv(HERE / "results" / f"vn_a_forecasts_{split}{tag}_daily.csv", parse_dates=["date", "outcome_end"])


def dm_table(ls: pd.DataFrame, contrasts) -> pd.DataFrame:
    rows = [{"id": c, "question": q, "A": a, "B": b, **dm_test((ls[a] - ls[b]).to_numpy())}
            for c, a, b, q in contrasts if a in ls and b in ls]
    dm = pd.DataFrame(rows)
    dm["p_holm"] = holm(dm["p"].to_numpy())
    dm["verdict_5pct"] = np.where(dm["p_holm"] < 0.05, np.where(dm["mean_diff"] > 0, "A better", "B better"), "not rejected")
    return dm


def forgetting_table(ls: pd.DataFrame) -> pd.DataFrame:
    """Descriptive: every lambda vs lambda=1 within each family (raw DM p)."""
    rows = []
    for fam, suf in FAMILIES.items():
        for lam in (0.999, 0.998, 0.995):
            a, b = B.format(lam) + suf, B.format(1.0) + suf
            if a in ls and b in ls:
                r = dm_test((ls[a] - ls[b]).to_numpy())
                rows.append({"family": fam, "lam": lam, "mean_diff": r["mean_diff"], "p": r["p"]})
    return pd.DataFrame(rows)


def run_mcs(ls: pd.DataFrame) -> tuple[list, pd.DataFrame]:
    from arch.bootstrap import MCS

    m = MCS(-ls, size=MCS_SIZE, reps=MCS_REPS, block_size=MCS_BLOCK, method="R", bootstrap="stationary", seed=SEED)
    m.compute()
    tab = pd.concat([ls.mean().rename("mean_logscore"), m.pvalues["Pvalue"].rename("mcs_pvalue")], axis=1)
    tab = tab.sort_values("mean_logscore", ascending=False)
    tab["in_MCS_90"] = tab.index.isin(m.included)
    return list(m.included), tab


def sharpe_diff_ci(a: np.ndarray, b: np.ndarray) -> tuple[float, float, float]:
    from arch.bootstrap import StationaryBootstrap

    def sr(x):
        return x.mean() / x.std(ddof=1) * np.sqrt(252)

    bs = StationaryBootstrap(SHARPE_BOOT_BLOCK, a, b, seed=SEED)
    draws = np.array([sr(x) - sr(y) for (x, y), _ in bs.bootstrap(SHARPE_BOOT_REPS)])
    return sr(a) - sr(b), *np.quantile(draws, [0.05, 0.95])


def trading(fc: pd.DataFrame, sigma_star: float) -> pd.DataFrame:
    """R3 at 55 bps RT vs buy-and-hold on the VN30 index (cash 0), with a bootstrap CI."""
    g0 = fc[fc["model"] == BEST].sort_values("date")
    bh = backtest.run(None, g0["y_next"].to_numpy(), backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=CENTRAL_SIDE),
                      w=np.ones(len(g0)))
    out = []
    for m in [BEST, "GARCH(1,1)-t", "EWMA(0.94)", SM.format("t", 1.0)]:
        g = fc[fc["model"] == m].sort_values("date")
        if g.empty:
            continue
        cfg = backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=CENTRAL_SIDE, **backtest.RULES["R3"])
        pnl = backtest.run(g["var"].to_numpy(), g["y_next"].to_numpy(), cfg)
        pt, lo, hi = sharpe_diff_ci(pnl["ret"].to_numpy(), bh["ret"].to_numpy())
        out.append({"model": m, **backtest.metrics(pnl), "sharpe_minus_buyhold": pt, "ci90_lo": lo, "ci90_hi": hi})
    out.append({"model": "Buy&Hold VN30", **backtest.metrics(bh)})
    return pd.DataFrame(out)


def ci_table(ls: pd.DataFrame) -> pd.DataFrame:
    """Descriptive: 95% CI of every contrast."""
    rows = []
    for c, a, b, _ in CONFIRM:
        if a not in ls or b not in ls:
            continue
        r = dm_test((ls[a] - ls[b]).to_numpy())
        se = abs(r["mean_diff"] / r["stat"])
        rows.append({"id": c, "mean_diff": r["mean_diff"], "ci95_lo": r["mean_diff"] - 1.96 * se,
                     "ci95_hi": r["mean_diff"] + 1.96 * se})
    return pd.DataFrame(rows)


def doubtful_days(p: pd.DataFrame) -> pd.Series:
    """True on days whose close is not consensus, or with fewer than 2 admissible ranges, or whose
    admissible ranges differ by more than SPREAD_TOL on high or low."""
    return (p["status"] != "consensus") | (p["n_range_sources"] < 2) | (p["range_spread"] > SPREAD_TOL)


def sensitive_decisions(p: pd.DataFrame) -> pd.Series:
    """Decision t is dropped if any day t-5 .. t+2 is doubtful: d and w use the proxies of days
    t-4 .. t (the first one also needs the close of t-5), the outcome uses the closes of t+1 and
    t+2. (m and the calibration factor look further back: dropping decisions cannot clean those.)"""
    bad = doubtful_days(p).to_numpy()
    n = len(bad)
    return pd.Series([bad[max(0, i - 5): i + 3].any() for i in range(n)], index=p.index)


def range_sensitivity(ls: pd.DataFrame, drop: pd.Series) -> pd.DataFrame:
    keep = ~drop.reindex(ls.index).to_numpy(bool)
    if keep.sum() < MIN_SENSITIVITY_N:  # too few decisions left: report the count only
        return pd.DataFrame([{"n": int(keep.sum())}])
    out = dm_table(ls.loc[keep], CONFIRM)[["id", "mean_diff", "p", "p_holm"]]
    out.insert(0, "n", int(keep.sum()))
    return out


def tail_adjusted_c5(fc_all: pd.DataFrame, dates: pd.Index) -> pd.DataFrame:
    """Descriptive: BEST vs EWMA+cal when EWMA gets a Student-t tail (nu re-estimated every 63
    decisions from its own past standardised returns only), and with both scored as Normals."""
    from scipy import optimize, stats

    e = fc_all[fc_all["model"] == "EWMA(0.94)+cal"].set_index("date").sort_index()
    b = fc_all[fc_all["model"] == BEST].set_index("date").sort_index()
    z = (e["y_next"] / np.sqrt(e["var"])).to_numpy()

    def ll(nu, x):  # standardised (unit-variance) t
        k = np.sqrt(nu / (nu - 2.0))
        return stats.t.logpdf(x * k, nu) + np.log(k)

    nu, score = 8.0, np.empty(len(z))
    for i in range(len(z)):
        if i >= 252 and i % 63 == 0:  # row i-2 is scored at close_i, the decision of row i: use rows <= i-2
            nu = optimize.minimize_scalar(lambda v: -ll(v, z[: i - 1]).sum(), bounds=(2.5, 50.0), method="bounded").x
        score[i] = ll(nu, z[i]) - 0.5 * np.log(e["var"].iloc[i])
    e = e.assign(t_score=score)

    def normal(g):
        return -0.5 * np.log(2 * np.pi * g["var"]) - 0.5 * g["y_next"] ** 2 / g["var"]

    d1 = (b["logscore"] - e["t_score"]).reindex(dates)
    d2 = (normal(b) - normal(e)).reindex(dates)
    return pd.DataFrame([{"variant": v, **{k: r[k] for k in ("mean_diff", "stat", "p")}}
                         for v, r in (("BEST vs EWMA+cal with t tail", dm_test(d1.to_numpy())),
                                      ("both as Normal", dm_test(d2.to_numpy())))])


def r3_offsets(fc: pd.DataFrame, sigma_star: float) -> pd.DataFrame:
    """Descriptive: R3 for BEST started on each of its 5 possible rebalancing days."""
    g = fc[fc["model"] == BEST].sort_values("date")
    rows = []
    for k in range(5):
        h = g.iloc[k:]
        cfg = backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=CENTRAL_SIDE, **backtest.RULES["R3"])
        a = backtest.metrics(backtest.run(h["var"].to_numpy(), h["y_next"].to_numpy(), cfg))
        bh = backtest.metrics(backtest.run(None, h["y_next"].to_numpy(), cfg, w=np.ones(len(h))))
        rows.append({"offset": k, "sharpe": a["sharpe"], "buyhold_sharpe": bh["sharpe"]})
    return pd.DataFrame(rows)


def analyse(split: str, unseal: bool = False, resume_reason: str = "") -> None:
    plan, code = holdout_guard.load_plan(), trials.code_state()
    if split == "holdout":
        if not unseal:
            raise splits.HoldoutSealedError("Holdout is sealed.")
        holdout_guard.begin("statistics", resume_reason)  # logged before anything is read
    end = pd.Timestamp(plan["holdout_end"]) if split == "holdout" else splits.DEV_END
    sigma_star = plan["sigma_star"]
    fc_all = load(split)
    # a mismatch is recorded and shown, not raised: the holdout is already open at this point
    # (non-SMC models were checked in the preflight, before opening)
    repro = vn_run.compare_dev(fc_all, load("dev")) if split == "holdout" else None
    fc = splits.select(fc_all, split, dev_start=DEV_START, unseal=unseal)
    ls = fc.pivot(index="date", columns="model", values="logscore")
    if not ls.notna().all().all():
        raise RuntimeError(f"NaN log scores for {ls.columns[ls.isna().any()].tolist()}")
    T = len(ls)
    print(f"{split.upper()} decisions: {ls.index.min().date()} .. {ls.index.max().date()}, T = {T}, NW lag = {newey_west_lag(T)}")

    dm = dm_table(ls, CONFIRM)
    v = VALIDATION
    val = None
    if v[1] in ls and v[2] in ls:
        d = ls[v[1]] - ls[v[2]]
        val = {"id": v[0], "mean_diff": float(d.mean()), "mean_abs_diff": float(d.abs().mean()),
               "pass": bool(d.abs().mean() < 0.001)}

    # Secondary (descriptive)
    sec = []
    clean_dates = fc.groupby("date")["clean_data"].first()
    keep_clean = clean_dates[clean_dates.astype(bool)].index
    for c, a, b, _ in CONFIRM:
        if a not in ls or b not in ls:
            continue
        d = ls[a] - ls[b]
        tr = dm_test(d.loc[d.abs().sort_values().index[:-5]].sort_index().to_numpy())
        cl = dm_test(d.loc[d.index.isin(keep_clean)].to_numpy())
        row = {"id": c, "trimmed5_mean": tr["mean_diff"], "trimmed5_p": tr["p"],
               "consensus_only_mean": cl["mean_diff"], "consensus_only_p": cl["p"]}
        row.update({f"mean_{y}": float(x) for y, x in d.groupby(d.index.year).mean().items()})
        sec.append(row)
    sec = pd.DataFrame(sec)
    fg = forgetting_table(ls)

    # Extras (2026-11-25)
    ci = ci_table(ls)
    prices = vn_run.load_prices("consolidated", end)
    sens = range_sensitivity(ls, sensitive_decisions(prices))
    in_split = prices.loc[(prices.index >= ls.index.min())]
    quality = {"days": len(in_split), "doubtful_days": int(doubtful_days(in_split).sum()),
               "status": in_split["status"].value_counts().to_dict(),
               "n_range_sources": {int(k): int(v) for k, v in in_split["n_range_sources"].value_counts().items()},
               "range_spread_gt_tol": int((in_split["range_spread"] > SPREAD_TOL).sum())}
    tail = tail_adjusted_c5(fc_all, ls.index)
    off = r3_offsets(fc, sigma_star)

    # Robustness: single-source runs (non-SMC); mandatory on the holdout
    rob = []
    for tag in ("_vci", "_cafef"):
        pth = HERE / "results" / f"vn_a_forecasts_{split}{tag}_daily.csv"
        if split == "holdout" and not pth.exists():
            raise RuntimeError(f"missing robustness run {pth.name}")
        if pth.exists():
            f2 = splits.select(load(split, tag), split, dev_start=DEV_START, unseal=unseal)
            l2 = f2.pivot(index="date", columns="model", values="logscore")
            t2 = dm_table(l2, CONFIRM)
            for _, r in t2.iterrows():
                rob.append({"source": tag[1:], "id": r["id"], "mean_diff": r["mean_diff"], "p": r["p"], "p_holm_within": r["p_holm"]})
    rob = pd.DataFrame(rob)

    included, mcs_tab = run_mcs(ls)
    bt = trading(fc, sigma_star)

    # everything is saved and logged BEFORE any result is shown
    out = HERE / "results"
    dm.to_csv(out / f"vn_a_dm_{split}.csv", index=False)
    sec.to_csv(out / f"vn_a_secondary_{split}.csv", index=False)
    fg.to_csv(out / f"vn_a_forgetting_{split}.csv", index=False)
    mcs_tab.to_csv(out / f"vn_a_mcs_{split}.csv")
    bt.to_csv(out / f"vn_a_trading_{split}.csv", index=False)
    if len(rob):
        rob.to_csv(out / f"vn_a_robustness_{split}.csv", index=False)
    ci.to_csv(out / f"vn_a_ci_{split}.csv", index=False)
    sens.to_csv(out / f"vn_a_range_sensitivity_{split}.csv", index=False)
    tail.to_csv(out / f"vn_a_tail_c5_{split}.csv", index=False)
    off.to_csv(out / f"vn_a_r3_offsets_{split}.csv", index=False)
    trials.log_trial(
        HERE / "trials.jsonl", name=f"VN-A {split} statistics (after deviation 1)", split=split,
        config={"contrasts": [c[:3] for c in CONFIRM], "holm": True, "nw_lag": newey_west_lag(T),
                "mcs": {"size": MCS_SIZE, "reps": MCS_REPS, "block": MCS_BLOCK, "seed": SEED},
                "trading": {"rule": "R3", "cost_bps_rt": 55, "boot_reps": SHARPE_BOOT_REPS, "boot_block": SHARPE_BOOT_BLOCK},
                "sigma_star": sigma_star, "spread_tol": SPREAD_TOL,
                "forecast_sha256": holdout_guard.sha256(HERE / "results" / f"vn_a_forecasts_{split}_daily.csv")},
        results={"dm": dm[["id", "mean_diff", "p", "p_holm"]].round(6).to_dict(orient="records"), "validation": val,
                 "dev_reproduction": None if repro is None else repro.reset_index().to_dict(orient="records"), "ci": ci.round(6).to_dict(orient="records"), "data_quality": quality,
                 "range_sensitivity": sens.round(6).to_dict(orient="records"),
                 "tail_c5": tail.round(6).to_dict(orient="records"), "r3_offsets": off.round(5).to_dict(orient="records"),
                 "mcs_included": included, "trading": bt.round(5).to_dict(orient="records")},
        note="pre-registered replication of AU-A" + (" (confirmatory)" if split == "holdout" else " (dev)")
        + (f" [restart: {resume_reason}]" if resume_reason else ""),
        code=code,
    )
    if split == "holdout":
        holdout_guard.finish("statistics", [out / f"vn_a_{x}_{split}.csv" for x in
                                            ("dm", "secondary", "forgetting", "mcs", "trading", "robustness", "ci",
                                             "range_sensitivity", "tail_c5", "r3_offsets")])

    pd.set_option("display.width", 250, "display.max_colwidth", 40, "display.float_format", "{:.5f}".format)
    print("\n=== Pre-registered contrasts (Diebold-Mariano on log score, Holm over C1-C6) ===")
    print(dm[["id", "question", "mean_diff", "stat", "p", "p_holm", "verdict_5pct"]].to_string(index=False))
    print(f"\nValidation V1 (SMC-N vs closed form): {val}")
    print("\n=== Secondary (descriptive): trimmed, consensus-days only, per-year means ===")
    print(sec.to_string(index=False))
    print("\n=== Secondary (descriptive): forgetting, every lambda vs lambda=1 per family (raw p) ===")
    print(fg.to_string(index=False))
    if len(rob):
        print("\n=== Robustness: single-source runs ===")
        print(rob.to_string(index=False))
    print(f"\n=== Model Confidence Set (size {MCS_SIZE}, R, stationary bootstrap block {MCS_BLOCK}, {MCS_REPS} reps) ===")
    print(mcs_tab.to_string())
    print("\n=== Trading (R3, 55 bps RT, VN30 index, cash 0; descriptive) with 90% CI of Sharpe - buy&hold ===")
    print(bt.to_string(index=False))
    print("\n=== Extras (post hoc on dev, fixed in advance for the holdout) ===")
    print(ci.to_string(index=False))
    print(f"\nData quality: {quality}")
    print(f"C1-C6 without decisions touching a doubtful day (any day t-5..t+2):\n{sens.to_string(index=False)}")
    print(f"\n{tail.to_string(index=False)}\n\n{off.to_string(index=False)}")
    if repro is not None:
        print(f"Dev forecasts reproduced by the holdout run for {int(repro['ok'].sum())} of {len(repro)} models")
        if not repro["ok"].all():
            print(f"WARNING, not reproduced:\n{repro[~repro['ok']]}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev", choices=["dev", "holdout"])
    ap.add_argument("--unseal-holdout", action="store_true")
    ap.add_argument("--resume-reason", default="", help="holdout only: why a crashed step is restarted (logged)")
    a = ap.parse_args()
    analyse(a.split, a.unseal_holdout, a.resume_reason)


if __name__ == "__main__":
    main()
