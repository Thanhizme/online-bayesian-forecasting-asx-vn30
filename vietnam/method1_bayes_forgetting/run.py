"""Vietnam, method 1 (VN-A): pre-registered replication of AU-A on the VN30 index.

Design fixed in trials.md ("Đăng ký trước") BEFORE any model was run on Vietnamese data.
Differences from AU-A, all forced by the market or the data:
- trade at the closing auction (ATC): close-to-close returns, `features.build_close`;
- variance proxy: true-range Garman-Klass (no open price; index opens are unreliable);
- no intraday regressor g (base_k = 4), no implied-volatility index (no VN "VIX");
- costs 30 / 55 / 110 bps round trip (central 55); cash earns 0 (no daily VN risk-free series);
- trading rule R3 taken from AU-A as fixed (not re-selected on VN data).

Usage (from the project root):
    python vietnam/method1_bayes_forgetting/run.py                    # dev split, consolidated data
    python vietnam/method1_bayes_forgetting/run.py --source vci       # robustness: one source only
    python vietnam/method1_bayes_forgetting/run.py --no-smc           # skip the 4 slow SMC models

On the dev split the price table is CUT at 2023-12-31 before anything is computed, so no
2024+ Vietnamese price enters any calculation. The holdout needs --unseal-holdout (once).
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from australia import us_signal  # noqa: E402  (generic: US sessions between two Asian trading dates)
from core import backtest, evaluate, features, splits, trials, walkforward  # noqa: E402
from core.models import EWMA, GARCHt, HAROLS, BayesHAR, Calibrated  # noqa: E402
from core.models.smc import SMCHAR  # noqa: E402
from vietnam import data  # noqa: E402
from vietnam.method1_bayes_forgetting import holdout_guard  # noqa: E402

RESULTS = HERE / "results"
TRIAL_LOG = HERE / "trials.jsonl"
WARMUP_END = pd.Timestamp("2014-12-31")
DEV_START = pd.Timestamp("2015-01-01")
LAMBDAS = [1.0, 0.999, 0.998, 0.995]
COSTS_BPS_SIDE = [15.0, 27.5, 55.0]  # = 30 / 55 / 110 bps round trip
CENTRAL_RT = 55.0
SMC_N, SMC_SEED, SMC_LAMBDAS = 4000, 12345, [1.0, 0.995]
PREREGISTERED_RULE = "R3"
REPRO_TOL, REPRO_TOL_GARCH = 1e-8, 1e-3
BK = 4  # base regressors: const, d, w, m


def make_models(smc: bool = True):
    ms = [
        EWMA(0.94),
        HAROLS(base_k=BK),
        HAROLS(window=1000, base_k=BK),
        GARCHt(refit_every=21),
        *[BayesHAR(lam, base_k=BK) for lam in LAMBDAS],
        HAROLS(us=True, base_k=BK),
        *[BayesHAR(lam, us=True, base_k=BK) for lam in LAMBDAS],
        Calibrated(EWMA(0.94)),
        Calibrated(HAROLS(base_k=BK)),
        *[Calibrated(BayesHAR(lam, base_k=BK)) for lam in LAMBDAS],
        Calibrated(HAROLS(us=True, base_k=BK)),
        *[Calibrated(BayesHAR(lam, us=True, base_k=BK)) for lam in LAMBDAS],
    ]
    if smc:
        ms += [Calibrated(SMCHAR(lam, dist=dist, us=True, iv=False, base_k=BK, n_particles=SMC_N, seed=SMC_SEED))
               for dist in ("normal", "t") for lam in SMC_LAMBDAS]
    return ms


def load_prices(source: str, cut: pd.Timestamp | None) -> pd.DataFrame:
    """consolidated (default) or a single source; optionally cut at `cut` (inclusive)."""
    last = data.last_complete_day() if cut is None else min(cut, data.last_complete_day())
    if source == "consolidated":
        p = data.load_vn30(last_day=last)
    else:
        p = data.load_source(source)
        p = p.loc[(p.index >= data.SAMPLE_START) & (p.index <= last), ["close", "high", "low"]]
        ok = data.range_admissible(p, p["close"], p["close"].shift(1))  # deviation 1: same range filter
        p[["high", "low"]] = p[["high", "low"]].where(ok, axis=0)
        p["status"] = source
    return p


def prepare(source: str, end: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame, float, list[dict], list[str]]:
    """Prices cut at `end`, feature table, sigma* (warm-up only), file snapshot, and info lines."""
    p = load_prices(source, end)
    us_close = us_signal.load_us_close()
    cache = [data.RAW_DIR / data.SOURCES[k][0] for k in data.SOURCES] + [us_signal.US_CACHE]
    snapshot = [{"file": pth.name, "sha256": hashlib.sha256(pth.read_bytes()).hexdigest()[:16],
                 "saved_utc": datetime.fromtimestamp(pth.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")}
                for pth in cache]
    z = us_signal.overnight_signal(p.index, us_close)
    f = features.build_close(p[["close", "high", "low"]], overnight=z)
    next_date = pd.Series(f.index, index=f.index).shift(-1)
    sigma_star = float(f.loc[next_date <= WARMUP_END, "y"].dropna().std())
    info = [
        f"VN30 ({source}): {p.index[0].date()} .. {p.index[-1].date()}, {len(p)} days; status {p['status'].value_counts().to_dict()}",
        f"snapshot: {snapshot}",
        f"US signal: z missing on {int(z.iloc[1:].isna().sum())} VN days; z == 0 on {int((z == 0).sum())} days",
        f"proxy below floor on {int((f['proxy'] < features.PROXY_FLOOR).sum())} days; mean(y^2)/mean(proxy) over warm-up = "
        f"{(f.loc[:WARMUP_END, 'y'] ** 2).mean() / f.loc[:WARMUP_END, 'proxy'].mean():.3f}",
    ]
    return p, f, sigma_star, snapshot, info


def compare_dev(new: pd.DataFrame, stored: pd.DataFrame, models: list[str] | None = None) -> pd.DataFrame:
    """Per model: largest relative difference in var and absolute difference in logscore between new
    forecasts and the stored dev forecasts (every stored row must be present), and whether it passes.
    GARCH refits use a numerical optimiser, which is only reproducible to ~1e-4 across BLAS settings."""
    stored = stored if models is None else stored[stored["model"].isin(models)]
    m = stored.merge(new, on=["date", "model"], suffixes=("_dev", "_new"), how="left", validate="one_to_one")
    m["var"] = (m["var_new"] / m["var_dev"] - 1).abs().fillna(np.inf)
    m["logscore"] = (m["logscore_new"] - m["logscore_dev"]).abs().fillna(np.inf)
    out = m.groupby("model")[["var", "logscore"]].max()
    tol = np.where(out.index.str.startswith("GARCH"), REPRO_TOL_GARCH, REPRO_TOL)
    out["ok"] = (out["var"] < tol) & (out["logscore"] < tol)
    return out


def check_end_dates(source: str, end: pd.Timestamp) -> None:
    names = list(data.SOURCES) if source == "consolidated" else [source]
    missing = [n for n in names if end not in data.source_dates(n)]
    if missing:
        raise RuntimeError(f"sources without the frozen end date {end.date()}: {missing}")


def preflight(source: str, plan: dict) -> None:
    """Everything that could fail later, checked on <= 2023 data BEFORE the holdout is opened:
    end dates present (dates only), sigma*, and all non-SMC dev forecasts reproduced."""
    check_end_dates(source, pd.Timestamp(plan["holdout_end"]))
    _, f, sigma_star, _, _ = prepare(source, splits.DEV_END)
    if source == "consolidated" and abs(sigma_star - plan["sigma_star"]) > 1e-12:
        raise RuntimeError(f"sigma* {sigma_star!r} differs from the frozen value {plan['sigma_star']!r}")
    tag = "" if source == "consolidated" else f"_{source}"
    stored = pd.read_csv(RESULTS / f"vn_a_forecasts_dev{tag}_daily.csv", parse_dates=["date", "outcome_end"])
    models = make_models(smc=False)
    tab = compare_dev(walkforward.run(models, f, start=DEV_START, end=splits.DEV_END), stored, [m.name for m in models])
    if not tab["ok"].all() or set(tab.index) != {m.name for m in models}:
        raise RuntimeError(f"preflight: dev forecasts not reproduced:\n{tab[~tab['ok']]}")
    print(f"preflight {source}: {len(tab)} models reproduce the stored dev forecasts (max var diff {tab['var'].max():.1e})")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="consolidated", choices=["consolidated", "vci", "cafef"])
    ap.add_argument("--no-smc", action="store_true")
    ap.add_argument("--unseal-holdout", action="store_true")
    ap.add_argument("--resume-reason", default="", help="holdout only: why a crashed step is restarted (logged)")
    ap.add_argument("--note", default="")
    args = ap.parse_args(argv)
    split = "holdout" if args.unseal_holdout else "dev"
    tag = "" if args.source == "consolidated" else f"_{args.source}"

    if split == "holdout":
        if args.no_smc != (args.source != "consolidated"):
            raise SystemExit("holdout: SMC models run on the consolidated source only (--no-smc for vci / cafef)")
        step = f"forecast_{args.source}"
        holdout_guard.check(step, args.resume_reason)
        preflight(args.source, holdout_guard.load_plan())
        plan = holdout_guard.begin(step, args.resume_reason)  # logged BEFORE any 2024+ price is used
        end = pd.Timestamp(plan["holdout_end"])
    else:
        step, end = None, splits.DEV_END
    code = trials.code_state()

    p, f, sigma_star, snapshot, info = prepare(args.source, end)
    if split == "dev":
        print("\n".join(info))

    # Walk-forward forecasts
    models = make_models(smc=not args.no_smc)
    fc = walkforward.run(models, f, start=DEV_START, end=end)
    smc_diag = pd.DataFrame([m.model.diagnostics() for m in models if isinstance(getattr(m, "model", None), SMCHAR)])
    st = p["status"]
    nxt1 = pd.Series(p.index, index=p.index).shift(-1)
    nxt2 = pd.Series(p.index, index=p.index).shift(-2)
    # a decision is "clean" if the three closes its score uses (t+1, t+2 and, for the proxy, t+1's range) are consensus
    clean = (st.reindex(nxt1).to_numpy() == "consensus") & (st.reindex(nxt2).to_numpy() == "consensus")
    fc["clean_data"] = fc["date"].map(pd.Series(clean, index=p.index))
    fc["cash_next"] = 0.0
    scored = splits.select(fc, split, dev_start=DEV_START, unseal=args.unseal_holdout)

    summary = evaluate.summarize(scored)
    summary["logscore_vs_EWMA"] = summary["logscore"] - summary.loc["EWMA(0.94)", "logscore"]

    # Backtest (descriptive)
    rows = []
    for name, g in scored.groupby("model", sort=False):
        for rule, kw in backtest.RULES.items():
            for cost in COSTS_BPS_SIDE:
                cfg = backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=cost, **kw)
                pnl = backtest.run(g["var"].to_numpy(), g["y_next"].to_numpy(), cfg)
                rows.append({"model": name, "rule": rule, "cost_bps_rt": 2 * cost, **backtest.metrics(pnl)})
    g0 = scored[scored["model"] == "EWMA(0.94)"]
    for cost in COSTS_BPS_SIDE:
        pnl = backtest.run(None, g0["y_next"].to_numpy(), backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=cost),
                           w=np.ones(len(g0)))
        rows.append({"model": "Buy&Hold VN30", "rule": "-", "cost_bps_rt": 2 * cost, **backtest.metrics(pnl)})
    bt = pd.DataFrame(rows)

    # everything is saved and logged BEFORE any result is shown
    RESULTS.mkdir(exist_ok=True)
    summary.to_csv(RESULTS / f"vn_a_scores_{split}{tag}.csv")
    bt.to_csv(RESULTS / f"vn_a_backtest_{split}{tag}.csv", index=False)
    fc.to_csv(RESULTS / f"vn_a_forecasts_{split}{tag}_daily.csv", index=False)
    if len(smc_diag):
        smc_diag.to_csv(RESULTS / f"vn_a_smc_diagnostics_{split}{tag}.csv", index=False)

    trials.log_trial(
        TRIAL_LOG,
        name=("VN-A HOLDOUT unseal (frozen design)" if split == "holdout" else "VN-A dev run (pre-registered design)")
        + ("" if args.source == "consolidated" else f" [robustness: {args.source} only]")
        + (" [no SMC]" if args.no_smc else ""),
        split=split,
        config={
            "data": {"index": "VN30", "source": args.source, "snapshot": snapshot, "start": str(p.index[0].date()),
                     "end": str(p.index[-1].date()), "status_counts": p["status"].value_counts().to_dict()},
            "models": [m.name for m in models],
            "lambdas": LAMBDAS,
            "proxy": "true-range Garman-Klass close_t -> close_{t+1}, floor %g" % features.PROXY_FLOOR,
            "timing": "decide evening t / morning t+1, trade ATC t+1, hold to ATC t+2",
            "us_signal": "z_D = sum ^GSPC log returns of US sessions in [prev VN date, D-1]; |z|, max(-z,0)",
            "backtest": {"cash": 0.0, "sigma_star": sigma_star, "costs_bps_side": COSTS_BPS_SIDE,
                         "rule": PREREGISTERED_RULE, "asset": "VN30 index (proxy for an ETF)"},
        },
        results={"scores": summary.round(5).to_dict(orient="index"),
                 "backtest_central": bt[bt["cost_bps_rt"] == CENTRAL_RT].round(5).to_dict(orient="records"),
                 "smc_diagnostics": smc_diag.to_dict(orient="records"), "info": info},
        note=args.note + (f" [restart: {args.resume_reason}]" if args.resume_reason else ""),
        code=code,
    )
    if step is not None:
        outputs = [RESULTS / f"vn_a_{x}_{split}{tag}.csv" for x in ("scores", "backtest")]
        outputs += [RESULTS / f"vn_a_smc_diagnostics_{split}{tag}.csv"] if len(smc_diag) else []
        holdout_guard.finish(step, [RESULTS / f"vn_a_forecasts_{split}{tag}_daily.csv", *outputs])

    if split == "holdout":
        print("\n".join(info))
    pd.set_option("display.width", 250, "display.max_columns", 20, "display.float_format", "{:.4f}".format)
    if len(smc_diag):
        print("\n=== SMC diagnostics ===")
        print(smc_diag.to_string(index=False))
    print(f"\n=== Forecast scores ({split}: {scored['date'].min().date()} .. {scored['date'].max().date()}) ===")
    print(summary)
    print(f"\n=== Vol-targeting backtest on the VN30 index (sigma* = {sigma_star:.4%}/day from warm-up, "
          f"cash earns 0, rule {PREREGISTERED_RULE}, {CENTRAL_RT:.0f} bps RT; descriptive) ===")
    sel = bt[(bt["cost_bps_rt"] == CENTRAL_RT) & bt["rule"].isin([PREREGISTERED_RULE, "-"])]
    print(sel.set_index("model").drop(columns=["cost_bps_rt", "rule"]))

    print(f"\nSaved {RESULTS.name}/ and appended trial to {TRIAL_LOG.name}")


if __name__ == "__main__":
    main()
