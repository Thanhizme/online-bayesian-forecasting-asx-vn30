"""Australia, method 1 (AU-A), steps 1-5:
STW data -> baselines -> Bayesian HAR with forgetting -> scoring -> backtest.

Usage (from the project root):
    python australia/method1_bayes_forgetting/run.py              # score the development split
    python australia/method1_bayes_forgetting/run.py --refresh    # re-download data first

The holdout (2024-01-01 onward) is not even forecast unless --unseal-holdout is
given. Do that once, after the design is frozen; it is recorded in the trial log.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from datetime import datetime, timezone
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # project root, so `core` and `australia` import

from australia import au_vix, data, rates, us_signal  # noqa: E402
from core import backtest, evaluate, features, splits, trials, walkforward  # noqa: E402
from core.models import EWMA, GARCHt, HAROLS, BayesHAR, Calibrated  # noqa: E402
from core.models.smc import SMCHAR  # noqa: E402

RESULTS = HERE / "results"
TRIAL_LOG = HERE / "trials.jsonl"
LAMBDAS = [1.0, 0.999, 0.998, 0.995]  # fixed in advance (PROPOSALS AU-A); not tuned
COSTS_BPS_SIDE = [10.0, 20.0, 40.0]  # = 20 / 40 / 80 bps round trip
SMC_N, SMC_SEED, SMC_LAMBDAS = 4000, 12345, [1.0, 0.995]  # trial 6 (N raised from 1000, see trials.md)
PREREGISTERED_RULE = "R3"  # trading rule fixed for the holdout (trials.md, holdout plan)
# The 90% Model Confidence Set on dev (step 6). Used to pick the trading rule (trial 5).
MCS_MODELS = [
    "BayesHAR(lam=1.0)+US+IV+cal", "HAR-OLS+US+IV+cal", "BayesHAR(lam=0.999)+US+IV+cal",
    "BayesHAR(lam=0.998)+US+IV+cal", "BayesHAR(lam=0.995)+US+IV+cal",
]


def make_models():
    return [
        EWMA(0.94),
        HAROLS(),
        HAROLS(window=1000),
        GARCHt(refit_every=21),
        *[BayesHAR(lam) for lam in LAMBDAS],
        # trial 2: + overnight S&P 500 signal (|z|, max(-z, 0)); see trials.md
        HAROLS(us=True),
        *[BayesHAR(lam, us=True) for lam in LAMBDAS],
        # trial 3: + A-VIX implied variance (causal 3-day median); see trials.md
        HAROLS(us=True, iv=True),
        *[BayesHAR(lam, us=True, iv=True) for lam in LAMBDAS],
        # trial 4: calibrated versions of every proxy-based model (c = sum y^2 / sum proxy, expanding)
        Calibrated(EWMA(0.94)),
        Calibrated(HAROLS()),
        *[Calibrated(BayesHAR(lam)) for lam in LAMBDAS],
        Calibrated(HAROLS(us=True)),
        *[Calibrated(BayesHAR(lam, us=True)) for lam in LAMBDAS],
        Calibrated(HAROLS(us=True, iv=True)),
        *[Calibrated(BayesHAR(lam, us=True, iv=True)) for lam in LAMBDAS],
        # trial 6: SMC tier, Normal (validation vs closed form) and Student-t errors, +US+IV, calibrated
        *[Calibrated(SMCHAR(lam, dist=dist, n_particles=SMC_N, seed=SMC_SEED))
          for dist in ("normal", "t") for lam in SMC_LAMBDAS],
    ]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="re-download the Yahoo data")
    ap.add_argument("--source", default="datanalysis", choices=["datanalysis", "yahoo"])
    ap.add_argument("--unseal-holdout", action="store_true")
    ap.add_argument("--note", default="")
    args = ap.parse_args(argv)

    # Step 1: data
    raw, src_info = data.load_prices(source=args.source, refresh=args.refresh)
    print(f"Price source: {src_info}")
    prices, rep = data.clean(raw, last_day=data.last_complete_day())
    print(f"Data: {prices.index[0].date()} .. {prices.index[-1].date()}, {rep.n_clean} days")
    print(f"  dropped: {rep.dropped_before_start} before start, {rep.dropped_incomplete} incomplete, "
          f"holiday stubs {rep.dropped_holiday_stubs}")
    print(f"  flagged: OHLC violations {rep.ohlc_violations}, spike reversals {rep.spike_reversals}")
    print(f"  duplicate dividends removed: {rep.dropped_duplicate_dividends}")
    print(f"  dividends replaced by issuer (SSGA) table: {rep.dividend_overrides}")
    nav = data.load_nav()
    if nav is not None:
        rep.nav_check = data.check_against_nav(prices, nav)
        nc = rep.nav_check
        print(f"  NAV check: {nc['days_compared']} days, close/NAV-1 median {nc['premium_median']:.4%} "
              f"sd {nc['premium_std']:.4%}; price days without NAV {nc['price_days_without_nav']}; "
              f"NAV days missing in prices {nc['nav_days_missing_in_prices']}; >1% gaps {nc['close_vs_nav_over_tol']}")
    else:
        print(f"  NAV check skipped ({data.NAV_PATH.name} not found)")
    us_close = us_signal.load_us_close(refresh=args.refresh)
    axvi = au_vix.load_axvi(refresh=args.refresh)
    cash_tri = rates.load_cash_tri(refresh=args.refresh)
    paths = [data.cache_path(), us_signal.US_CACHE, au_vix.VIX_CACHE, rates.RBA_CACHE] + ([data.DATANALYSIS_PATH] if args.source == "datanalysis" else [])
    snapshot = [
        {
            "file": pth.name,
            "sha256": hashlib.sha256(pth.read_bytes()).hexdigest()[:16],
            "saved_utc": datetime.fromtimestamp(pth.stat().st_mtime, timezone.utc).isoformat(timespec="seconds"),
        }
        for pth in paths
    ]
    print(f"  snapshot: {snapshot}")

    z = us_signal.overnight_signal(prices.index, us_close)
    print(f"  US signal: S&P 500 {us_close.index[0].date()} .. {us_close.index[-1].date()}; "
          f"z missing on {int(z.iloc[1:].isna().sum())} ASX days; z == 0 (no new US session) on {int((z == 0).sum())} days")
    iv, iv_info = au_vix.implied_log_variance(prices.index, axvi)
    print(f"  A-VIX: {axvi.index[0].date()} .. {axvi.index[-1].date()}; {iv_info}")
    f = features.build(prices, overnight=z, implied=iv)
    cash_next = rates.cash_return_next(prices.index, cash_tri)
    print(f"  RBA cash: TRI {cash_tri.index[0].date()} .. {cash_tri.index[-1].date()}; "
          f"mean cash return {cash_next.loc[data.DEV_START:].mean() * 252:.2%}/yr over dev+")
    floor_days = int((f["proxy"] < features.PROXY_FLOOR).sum())
    print(f"  proxy below floor on {floor_days} days")

    # Steps 2, 4, 5: walk-forward forecasts
    split = "holdout" if args.unseal_holdout else "dev"
    end = None if args.unseal_holdout else splits.DEV_END
    models = make_models()
    fc = walkforward.run(models, f, start=data.DEV_START, end=end)
    smc_diag = pd.DataFrame([m.model.diagnostics() for m in models if isinstance(getattr(m, "model", None), SMCHAR)])
    print("\n=== SMC diagnostics ===")
    print(smc_diag.to_string(index=False))
    fc["cash_next"] = fc["date"].map(cash_next)
    scored = splits.select(fc, split, dev_start=data.DEV_START, unseal=args.unseal_holdout)

    # Scoring
    summary = evaluate.summarize(scored)
    ref = summary.loc["EWMA(0.94)", "logscore"]
    summary["logscore_vs_EWMA"] = summary["logscore"] - ref

    # Step 3: backtest (target vol fixed from warm-up data only)
    # y_t ends at open_{t+1}: keep only warm-up returns that end inside the warm-up
    next_date = pd.Series(f.index, index=f.index).shift(-1)
    warm = f.loc[next_date <= data.WARMUP_END, "y"].dropna()
    sigma_star = float(warm.std())
    bt_rows = []
    for name, g in scored.groupby("model", sort=False):
        for rule, kw in backtest.RULES.items():
            for cost in COSTS_BPS_SIDE:
                cfg = backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=cost, **kw)
                pnl = backtest.run(g["var"].to_numpy(), g["y_next"].to_numpy(), cfg, cash_next=g["cash_next"].to_numpy())
                bt_rows.append({"model": name, "rule": rule, "cost_bps_rt": 2 * cost, **backtest.metrics(pnl)})
    g0 = scored[scored["model"] == "EWMA(0.94)"]
    for cost in COSTS_BPS_SIDE:
        cfg = backtest.BacktestConfig(sigma_star=sigma_star, cost_bps_side=cost)
        pnl = backtest.run(None, g0["y_next"].to_numpy(), cfg, w=np.ones(len(g0)), cash_next=g0["cash_next"].to_numpy())
        bt_rows.append({"model": "Buy&Hold STW", "rule": "-", "cost_bps_rt": 2 * cost, **backtest.metrics(pnl)})
    bt = pd.DataFrame(bt_rows)
    # trial 5: rule choice = highest mean Sharpe (40 bps) over the MCS models, made ON DEV ONLY.
    # On the holdout the rule is fixed to the pre-registered R3 (never re-selected).
    sel = bt[(bt["cost_bps_rt"] == 40) & bt["model"].isin(MCS_MODELS)].groupby("rule")[["sharpe", "turnover_ann"]].mean()
    if split == "holdout":
        primary_rule = PREREGISTERED_RULE
    else:
        primary_rule = str(sel["sharpe"].idxmax()) if len(sel) else "R0"

    pd.set_option("display.width", 250, "display.max_columns", 20, "display.float_format", "{:.4f}".format)
    print(f"\n=== Forecast scores ({split}: {scored['date'].min().date()} .. {scored['date'].max().date()}) ===")
    print(summary)
    print(f"\n=== Vol-targeting backtest (sigma* = {sigma_star:.4%}/day from warm-up, cash earns RBA cash rate, Sharpe in excess of cash, 40 bps RT) ===")
    print(f"(rule {primary_rule})")
    print(bt[(bt["cost_bps_rt"] == 40) & bt["rule"].isin([primary_rule, "-"])].set_index("model").drop(columns=["cost_bps_rt", "rule"]))
    print("\n=== Trial 5: turnover rules, mean over the MCS models (40 bps RT; descriptive on holdout) ===")
    print(sel)
    if split == "holdout":
        print(f"Primary rule: {primary_rule} (fixed by pre-registration; NOT re-selected on the holdout)")
    else:
        print(f"Primary rule (selected on dev by the pre-registered criterion): {primary_rule}")

    RESULTS.mkdir(exist_ok=True)
    summary.to_csv(RESULTS / f"au_a_scores_{split}.csv")
    bt.to_csv(RESULTS / f"au_a_backtest_{split}.csv", index=False)
    fc.to_csv(RESULTS / f"au_a_forecasts_{split}_daily.csv", index=False)
    smc_diag.to_csv(RESULTS / f"au_a_smc_diagnostics_{split}.csv", index=False)

    trials.log_trial(
        TRIAL_LOG,
        name="AU-A HOLDOUT unseal (frozen design)" if split == "holdout" else "AU-A trial 6 (SMC tier: Normal validation, Student-t)",
        split=split,
        config={
            "data": {"ticker": data.TICKER, "source": src_info, "snapshot": snapshot, "start": str(prices.index[0].date()), "end": str(prices.index[-1].date()),
                     "clean_report": asdict(rep)},
            "models": [m.name for m in make_models()],
            "lambdas": LAMBDAS,
            "bayes_prior": {"prior_var": 100.0, "a0": 2.0, "b0": 1.0},
            "calibration": "trial 4: var * sum(y^2)/sum(proxy) over known rows (expanding); proxy-based models only",
            "proxy": "Garman-Klass + overnight^2, floor %g" % features.PROXY_FLOOR,
            "iv_signal": "iv_t = log((median3(^AXVI)/100)^2/252), Yahoo; " + str(iv_info),
            "cash": "RBA F1 FIRMMCTRI, cash leg earns TRI(t+2)/TRI(t+1)-1; Sharpe on excess returns",
            "us_signal": "z_D = sum ^GSPC log returns of US sessions in [prev ASX date, D-1]; regressors |z|, max(-z,0)",
            "backtest": {"cash": "RBA", "sigma_star": sigma_star, "band": 0.05, "w_max": 1.0, "costs_bps_side": COSTS_BPS_SIDE,
                         "rules": backtest.RULES, "primary_rule": primary_rule},
        },
        results={"scores": summary.round(5).to_dict(orient="index"),
                 "backtest_40bps": bt[bt["cost_bps_rt"] == 40].round(5).to_dict(orient="records"),
                 "rule_selection": sel.round(5).to_dict(orient="index"),
                 "smc_diagnostics": smc_diag.to_dict(orient="records")},
        note=args.note,
    )
    print(f"\nSaved {RESULTS.name}/ and appended trial to {TRIAL_LOG.name}")


if __name__ == "__main__":
    main()
