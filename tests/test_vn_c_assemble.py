"""VN-C: the assembly in run.py (`assemble`), end to end on synthetic prices, and pinned constants / wiring checks that
the module-level tests do not reach (round 2 of the review). Synthetic data only: prices are generated here; the two
real files are never read."""

import inspect
import math

import numpy as np
import pandas as pd
import pytest

from core import backtest, features
from vietnam.method2_bocpd_vs_jump import (baselines, bocpd, economic, hmm, jump, run, signals, significance,
                                           simulate)

M_RET = 1400  # returns; decision days from 2015-01-01, economics from 2017-01-01 (idx ~1262 on this business-day calendar)


def make_prices(M: int = M_RET, seed: int = 3, start: str = "2012-02-06") -> pd.DataFrame:
    """date index, close/high/low. Row k+1 is the day of return k (row 0 = the day before the first return)."""
    y, _ = simulate.simulate_chain(np.random.default_rng(seed), "t5", "B", True, T=M)
    close = 1000.0 * np.exp(np.r_[0.0, np.cumsum(y / 100.0)])
    rng = np.random.default_rng(seed + 1)
    prev = np.r_[close[0], close[:-1]]
    hi = np.maximum(close, prev) * (1.0 + 0.004 * rng.random(M + 1))
    lo = np.minimum(close, prev) * (1.0 - 0.004 * rng.random(M + 1))
    return pd.DataFrame({"close": close, "high": hi, "low": lo}, index=pd.bdate_range(start, periods=M + 1))


def perturb_after(df: pd.DataFrame, k: int, seed: int = 9) -> pd.DataFrame:
    """Replace every price row > k by a different random walk (the rows <= k are untouched)."""
    d = df.copy()
    rng = np.random.default_rng(seed)
    r = rng.standard_normal(len(d) - k - 1) * 0.04
    new = d["close"].iloc[k] * np.exp(np.cumsum(r))
    d.iloc[k + 1 :, d.columns.get_loc("close")] = new
    d.iloc[k + 1 :, d.columns.get_loc("high")] = new * 1.03
    d.iloc[k + 1 :, d.columns.get_loc("low")] = new * 0.97
    return d


@pytest.fixture(scope="module")
def df():
    return make_prices()


@pytest.fixture(scope="module")
def base(df):
    return run.assemble(df)


# ------------------------------------------------------------------------------------------------ pinned constants
def test_run_constants_are_pinned_to_the_plan():
    assert run.H_MAIN == 1 / 250 and run.H_ALT == (1 / 125, 1 / 500)
    assert run.GRID_MAIN == 300 and run.GRID_ALT == 600
    assert run.DEV_START == pd.Timestamp("2015-01-01") and run.ECON_START == pd.Timestamp("2017-01-01")
    assert run.REF_START_DATE == pd.Timestamp("2013-01-01") and run.SIGMA_STAR_END == pd.Timestamp("2014-12-31")
    assert run.LAST_OUTCOME == pd.Timestamp("2024-01-01")
    assert bocpd.NU == 5.0 and baselines.NU == 5.0 and bocpd.PRIOR_SD == 0.6 and (bocpd.LO, bocpd.HI) == (0.15, 8.0)
    assert baselines.LAM_EWMA == 0.94 and baselines.N_INIT_EWMA == 22
    sig = inspect.signature(bocpd.bocpd_signal).parameters
    assert (sig["hi"].default, sig["lo"].default) == (0.7, 0.3)
    assert inspect.signature(signals.hmm_signal).parameters["window"].default == 10
    assert inspect.signature(signals.vol_target_weights).parameters["band"].default == 0.05
    assert (jump.REFIT, jump.FIT_MIN, jump.FIT_MAX, jump.BURN) == (126, 500, 1000, 120)
    assert jump.LAMBDAS == (5.0, 15.0, 35.0, 70.0, 150.0) and jump.LAM_FIX == 50.0 and jump.N_INIT == 10
    g = inspect.signature(baselines.garch_run).parameters
    assert (g["min_obs"].default, g["refit"].default) == (500, 21)
    h = inspect.signature(hmm.hmm_run).parameters
    assert (h["min_obs"].default, h["refit"].default, h["n_init"].default) == (500, 21, 10)
    assert economic.COSTS == (15.0, 27.5, 55.0) and economic.MAIN_COST == 27.5 and economic.LAGS == (0, 1, 4, 9)
    assert economic.ECON_START == run.ECON_START and economic.BLOCKS == (21, 10, 63) and economic.BOOT_B == 10000
    assert (significance.LAG_MAIN, significance.LAG_SENS) == (7, 21)
    assert (significance.BOOT_B, significance.BOOT_BLOCK) == (10000, 21)
    assert simulate.H_MAIN == run.H_MAIN and simulate.T_SIM == 2970 and simulate.DROP == 1224


# ------------------------------------------------------------------------------------------------ assemble, end to end
def test_assemble_shapes_and_columns(base, df):
    fc, sg, ctx = base.forecasts, base.signals, base.ctx
    M = M_RET
    assert ctx["M"] == M and ctx["end"] == M - 2
    assert list(fc.columns) == ["date", "outcome_end", "model", "var", "logscore", "y_next", "proxy_next"]
    assert set(fc.model) == {"STATIC-t", "BOCPD-N", "BOCPD-t", "BOCPD-t(H=1/125)", "BOCPD-t(H=1/500)", "EWMA-N", "EWMA-t",
                             "GARCH-t", "GARCH-t5", "HMM2-N"}
    dd = ctx["dates"]
    # independent count: every calendar day from 2015-01-01 up to the last day whose outcome (+2 days) is inside the data
    n_days = int(((dd >= pd.Timestamp("2015-01-01")) & (dd <= dd[M - 3])).sum())
    assert (fc.groupby("model").size() == n_days).all() and n_days > 600
    assert fc.date.min() >= run.DEV_START
    assert list(sg.columns[:3]) == ["date", "outcome_end", "y_next"]
    for c in ("JM-CV", "JM-fix", "JM-vol", "BOCPD-hyst", "BOCPD-half", "HMM2", "VolTarget", "JM-lam5", "JM-lam150"):
        assert c in sg.columns and not sg[c].isna().any()
        if c == "VolTarget":  # a fraction of capital in [0, 1], not a 0/1 signal
            assert sg[c].min() >= 0.0 and sg[c].max() <= 1.0 and len(np.unique(sg[c])) > 2
        else:
            assert set(np.unique(sg[c])) <= {0.0, 1.0}, c
    both = [c for c in sg.columns[3:] if c != "VolTarget" and len(np.unique(sg[c])) == 2]
    assert len(both) >= 3, both  # power: the signals are not all constant on this synthetic path
    dates = ctx["dates"]
    assert list(sg.date) == list(dates[ctx["econ"] - 20 : M - 2])
    assert list(sg.outcome_end) == list(dates[ctx["econ"] - 18 : M])
    assert base.scores["score"].keys() == base.scores["var"].keys()


def test_assemble_matches_the_pure_builders(base, df):
    """The forecast and signal tables are exactly what build_forecasts / build_signals give for the same inputs."""
    ctx = base.ctx
    ypct = (100 * np.log(df.close / df.close.shift(1))).dropna()
    np.testing.assert_allclose(ctx["y"], ypct.to_numpy())
    fc = run.build_forecasts(ctx["dates"], ctx["y"], df.close.to_numpy(), df.high.to_numpy(), df.low.to_numpy(),
                             base.scores["score"], base.scores["var"], ctx["first_dec"])
    pd.testing.assert_frame_equal(fc, base.forecasts)
    sg = run.build_signals(ctx["dates"], ctx["y"], ctx["econ"], ctx["end"], ctx["wts"])
    pd.testing.assert_frame_equal(sg, base.signals)


def _same_rows(a: pd.DataFrame, b: pd.DataFrame, keys, cols, last_date):
    """Rows with date <= last_date must be identical (both frames), compared on `cols`."""
    a, b = a[a.date <= last_date].set_index(keys), b[b.date <= last_date].set_index(keys)
    common = a.index.intersection(b.index)
    assert len(common) > 40 and len(common) >= min(len(a), len(b)) - 1
    for c in cols:
        np.testing.assert_allclose(a.loc[common, c].to_numpy(float), b.loc[common, c].to_numpy(float), rtol=1e-12, atol=1e-14)


def test_assemble_truncation_and_perturbation_do_not_change_the_past(base, df):
    """No look-ahead, end to end: (a) cutting the last 40 days and (b) replacing every price after day K by a different
    path leave every forecast / signal at decision days <= the last unaffected day unchanged."""
    ctx = base.ctx
    dates = ctx["dates"]
    # (a) truncation
    cut = run.assemble(df.iloc[:-40])
    last = cut.ctx["dates"][-3]  # last decision day of the truncated table
    _same_rows(base.forecasts, cut.forecasts, ["date", "model"], ["var", "logscore", "y_next", "proxy_next"], last)
    sig_cols = [c for c in base.signals.columns if c not in ("date", "outcome_end")]
    _same_rows(base.signals, cut.signals, ["date"], sig_cols, last)
    assert cut.ctx["sigma_star"] == ctx["sigma_star"]
    # (b) perturbation after the return index K (price rows > K+1 replaced)
    K = M_RET - 60
    pert = run.assemble(perturb_after(df, K + 1))
    d0 = dates[K]  # decisions up to day K only use y_{0..K}
    _same_rows(base.forecasts, pert.forecasts, ["date", "model"], ["var"], d0)
    _same_rows(base.signals, pert.signals, ["date"], [c for c in sig_cols if c != "y_next"], d0)
    d1 = dates[K - 3]  # the scored outcome (y_{t+2}) and the range proxy (row t+3) are also unaffected
    _same_rows(base.forecasts, pert.forecasts, ["date", "model"], ["logscore", "y_next", "proxy_next"], d1)
    # power check: the perturbation does change later rows
    late = base.forecasts[(base.forecasts.model == "BOCPD-t") & (base.forecasts.date > dates[K + 5])]["var"].to_numpy()
    late_p = pert.forecasts[(pert.forecasts.model == "BOCPD-t") & (pert.forecasts.date > dates[K + 5])]["var"].to_numpy()
    assert not np.allclose(late, late_p)


def test_sigma_star_uses_only_data_up_to_2014_12_31(monkeypatch, df):
    """sigma* = sample sd (ddof 1) of the returns up to 2014-12-31; replacing the prices after that day does not move it.
    (Slow models are replaced by cheap fakes: only the BOCPD / EWMA / vol-target parts are real here.)"""
    _fake_slow_models(monkeypatch, M_RET)
    a = run.assemble(df)
    dates, y = a.ctx["dates"], a.ctx["y"]
    n = int((dates <= pd.Timestamp("2014-12-31")).sum())
    assert dates[n - 1] <= pd.Timestamp("2014-12-31") < dates[n]
    exp = float(np.std(y[:n] / 100.0, ddof=1))
    assert a.ctx["sigma_star"] == pytest.approx(exp, rel=1e-14)
    assert a.ctx["sigma_star"] != pytest.approx(float(np.std(y / 100.0, ddof=1)), rel=1e-3)  # not the full sample
    b = run.assemble(perturb_after(df, n + 1))  # return n-1 is the last one <= 2014-12-31; rows > n+1 are replaced
    assert b.ctx["sigma_star"] == a.ctx["sigma_star"]
    assert not np.allclose(b.ctx["y"][n + 5 :], a.ctx["y"][n + 5 :])


def test_vol_target_column_timing_against_an_independent_computation(base):
    """VolTarget at decision day t uses the EWMA variance known at t (not t+1), sigma* from <= 2014, 5% band, cash before
    the economics start. EWMA written out independently (22-day mean start, lambda 0.94)."""
    ctx, sg = base.ctx, base.signals
    y, econ, end = ctx["y"], ctx["econ"], ctx["end"]
    y2 = y**2
    h = np.full(len(y), np.nan)
    h[21] = y2[:22].mean()
    for t in range(22, len(y)):
        h[t] = 0.94 * h[t - 1] + 0.06 * y2[t]
    np.testing.assert_allclose(h, ctx["ew"], rtol=1e-12, equal_nan=True)
    w = backtest.positions(h[econ:end] / 1e4, backtest.BacktestConfig(sigma_star=ctx["sigma_star"], band=0.05))
    got = sg.set_index("date").loc[ctx["dates"][econ:end], "VolTarget"].to_numpy()
    np.testing.assert_allclose(got, w, rtol=0, atol=1e-14)
    assert (sg.VolTarget.to_numpy()[:20] == 0).all()  # the 20 days before the economics start are cash
    # one-day shift would be visible
    w_late = backtest.positions(h[econ + 1 : end + 1] / 1e4, backtest.BacktestConfig(sigma_star=ctx["sigma_star"], band=0.05))
    assert not np.allclose(got, w_late)


def test_signal_columns_identity_and_forecast_columns(base):
    sg, fc, ctx = base.signals, base.forecasts, base.ctx
    econ, end = ctx["econ"], ctx["end"]
    s = sg.set_index("date")
    idx = ctx["dates"][econ:end]
    assert not np.array_equal(s["JM-fix"].to_numpy(), s["JM-vol"].to_numpy())
    np.testing.assert_array_equal(s.loc[idx, "JM-fix"], ctx["jm"]["JM-fix"][econ:end])
    np.testing.assert_array_equal(s.loc[idx, "JM-vol"], ctx["jm"]["JM-vol"][econ:end])
    np.testing.assert_array_equal(s.loc[idx, "JM-CV"], ctx["jm"]["JM-CV"][econ:end])
    np.testing.assert_array_equal(s.loc[idx, "BOCPD-hyst"], ctx["sg"]["w_hyst"][econ:end])
    np.testing.assert_array_equal(s.loc[idx, "BOCPD-half"], ctx["sg"]["w_half"][econ:end])
    np.testing.assert_array_equal(s.loc[idx, "HMM2"], signals.hmm_signal(ctx["hm"]["p_high"])[econ:end])
    for lam, p in ctx["jm"]["_paths"].items():
        np.testing.assert_array_equal(s.loc[idx, f"JM-lam{lam:g}"], p[econ:end])
    # the JM-CV signal is one of the fixed-lambda paths in each month (the chosen one)
    chosen = ctx["jm"]["_chosen"]
    starts = sorted(chosen)
    for i, t0 in enumerate(starts):
        t1 = starts[i + 1] if i + 1 < len(starts) else end
        src = ctx["jm"]["_paths"].get(chosen[t0], ctx["jm"]["JM-fix"])
        np.testing.assert_array_equal(ctx["jm"]["JM-CV"][t0:t1], src[t0:t1])
    # forecast columns of the slow models are the model outputs at the same decision day
    t = ctx["first_dec"] + np.arange(5)
    dd = ctx["dates"][t]
    f = fc.set_index(["model", "date"])
    for name, v in (("GARCH-t", ctx["gar"]["var2"]), ("GARCH-t5", ctx["gar5"]["var2"]), ("HMM2-N", ctx["hm"]["var2"])):
        np.testing.assert_allclose(f.loc[name].loc[dd, "var"].to_numpy(), v[t] / 1e4, rtol=1e-12)
    np.testing.assert_allclose(f.loc["EWMA-N"].loc[dd, "var"].to_numpy(), ctx["ew"][t] / 1e4, rtol=1e-12)
    np.testing.assert_allclose(f.loc["EWMA-t"].loc[dd, "var"].to_numpy(), ctx["ew"][t] / 1e4, rtol=1e-12)


# ------------------------------------------------------------------------------------------------ wiring with fakes
def _fake_slow_models(monkeypatch, M):
    """Cheap, distinctly encoded stand-ins for the GARCH / HMM / JM jobs of `assemble`."""
    t = np.arange(M)
    monkeypatch.setattr(run, "_garch", lambda y: {"var2": 100.0 + t, "nu": 6.0 + 0.001 * t, "n_fail": 0, "n_nonconv": 0, "fits": []})
    monkeypatch.setattr(run, "_garch5", lambda y: {"var2": 200.0 + t, "nu": np.full(M, 5.0), "n_fail": 0, "n_nonconv": 0, "fits": []})
    monkeypatch.setattr(run, "_hmm", lambda y: {"p_high": (t % 7) / 7.0, "logscore2": -1.0 - 0.0001 * t[:-2],
                                                "var2": 300.0 + t[:-2], "n_fits": 1})
    pats = {"JM-CV": (t % 2).astype(float), "JM-fix": (t % 3 == 0).astype(float), "JM-vol": (t % 5 == 0).astype(float)}
    monkeypatch.setattr(run, "_jm", lambda a: {**pats, "_paths": {5.0: (t % 11 == 0).astype(float), 150.0: (t % 13 == 0).astype(float)},
                                               "_chosen": {1226: 5.0}, "_fits_fix": [], "_fits_vol": [], "_fits_lam": {}})


def test_assemble_wires_every_slow_model_to_the_right_column(monkeypatch, df):
    """Each output column must come from its own model and from the same decision day."""
    M = M_RET
    t = np.arange(M)
    _fake_slow_models(monkeypatch, M)
    out = run.assemble(df)
    ctx = out.ctx
    first = ctx["first_dec"]
    tt = np.arange(first, M - 2)
    f = out.forecasts.set_index(["model", "date"])
    dd = ctx["dates"][tt]
    np.testing.assert_allclose(f.loc["GARCH-t"].loc[dd, "var"].to_numpy(), (100.0 + tt) / 1e4)
    np.testing.assert_allclose(f.loc["GARCH-t5"].loc[dd, "var"].to_numpy(), (200.0 + tt) / 1e4)
    np.testing.assert_allclose(f.loc["HMM2-N"].loc[dd, "var"].to_numpy(), (300.0 + tt) / 1e4)
    np.testing.assert_allclose(f.loc["HMM2-N"].loc[dd, "logscore"].to_numpy(), -1.0 - 0.0001 * tt + math.log(100.0))
    y = ctx["y"]
    exp = baselines.logpdf_t_var(y[tt + 2], (100.0 + tt), 6.0 + 0.001 * tt) + math.log(100.0)
    np.testing.assert_allclose(f.loc["GARCH-t"].loc[dd, "logscore"].to_numpy(), exp)
    exp5 = baselines.logpdf_t_var(y[tt + 2], (200.0 + tt), 5.0) + math.log(100.0)
    np.testing.assert_allclose(f.loc["GARCH-t5"].loc[dd, "logscore"].to_numpy(), exp5)
    s = out.signals.set_index("date")
    idx = ctx["dates"][ctx["econ"] : ctx["end"]]
    te = np.arange(ctx["econ"], ctx["end"])
    np.testing.assert_array_equal(s.loc[idx, "JM-CV"], (te % 2).astype(float))
    np.testing.assert_array_equal(s.loc[idx, "JM-fix"], (te % 3 == 0).astype(float))
    np.testing.assert_array_equal(s.loc[idx, "JM-vol"], (te % 5 == 0).astype(float))
    np.testing.assert_array_equal(s.loc[idx, "JM-lam5"], (te % 11 == 0).astype(float))
    np.testing.assert_array_equal(s.loc[idx, "JM-lam150"], (te % 13 == 0).astype(float))
    np.testing.assert_array_equal(s.loc[idx, "HMM2"], signals.hmm_signal((t % 7) / 7.0)[te])


def test_build_scores_alignment_of_every_baseline():
    M = 40
    y = np.sin(np.arange(M) * 0.7) * 2 + 0.1
    t = np.arange(M)
    ew = 1.0 + 0.01 * t
    gar = {"var2": 5.0 + 0.1 * t, "nu": 6.0 + 0.01 * t}
    gar5 = {"var2": 9.0 + 0.1 * t}
    hm = {"logscore2": -np.arange(M - 2) * 1.0, "var2": 20.0 + np.arange(M - 2)}
    res = {"BOCPD-t": {"logscore2": -0.5 * np.arange(M - 2), "var2": 2.0 + np.arange(M - 2)}}
    score, var = run.build_scores(y, res, ew, gar, gar5, hm)
    n = M - 2
    tt = np.arange(n)
    np.testing.assert_array_equal(var["EWMA-N"], ew[:n])  # the forecast made at t is the EWMA at t
    np.testing.assert_array_equal(var["EWMA-t"], ew[:n])
    np.testing.assert_allclose(score["EWMA-N"], baselines.logpdf_normal(y[tt + 2], ew[tt]))
    np.testing.assert_allclose(score["EWMA-t"], baselines.logpdf_t_var(y[tt + 2], ew[tt]))
    np.testing.assert_array_equal(var["GARCH-t"], gar["var2"][:n])
    np.testing.assert_allclose(score["GARCH-t"], baselines.logpdf_t_var(y[tt + 2], gar["var2"][tt], gar["nu"][tt]))
    np.testing.assert_array_equal(var["GARCH-t5"], gar5["var2"][:n])
    np.testing.assert_allclose(score["GARCH-t5"], baselines.logpdf_t_var(y[tt + 2], gar5["var2"][tt], 5.0))
    np.testing.assert_array_equal(var["HMM2-N"], hm["var2"])
    np.testing.assert_array_equal(score["HMM2-N"], hm["logscore2"])
    np.testing.assert_array_equal(score["BOCPD-t"], res["BOCPD-t"]["logscore2"])
    np.testing.assert_array_equal(var["BOCPD-t"], res["BOCPD-t"]["var2"])


def test_hmm_wrapper_keeps_the_forecast_made_at_t():
    """run._hmm: var2 and logscore2 are index t = forecast made at t for y_{t+2}, length M-2 (NaN before the first fit)."""
    y, _ = simulate.simulate_chain(np.random.default_rng(5), "N", "A", True, T=560)
    r = hmm.hmm_run(y)
    out = run._hmm(y)
    assert len(out["var2"]) == len(y) - 2 and len(out["logscore2"]) == len(y) - 2
    np.testing.assert_array_equal(out["var2"], r["var2"][:-2])
    np.testing.assert_array_equal(out["logscore2"], hmm.hmm_logscore2(r, y))
    first = 499
    assert np.isnan(out["var2"][:first]).all() and np.isfinite(out["var2"][first:]).all()
    # one-day-late alignment would put the forecast of day t+1 at t
    assert not np.array_equal(out["var2"][first:], r["var2"][first + 1 : len(y) - 1])
    assert out["n_fits"] == len(r["fits"])


# ------------------------------------------------------------------------------------------------ signals.py
def test_month_starts_include_january_and_year_change():
    d = pd.DatetimeIndex(["2016-11-30", "2016-12-01", "2016-12-30", "2017-01-03", "2017-01-31", "2017-02-01", "2018-01-02", "2018-01-03"])
    assert signals.month_start_days(d, 0) == [0, 1, 3, 5, 6]
    # same calendar month in a different year is a different month
    d2 = pd.DatetimeIndex(["2016-03-31", "2017-03-01", "2017-03-02"])
    assert signals.month_start_days(d2, 0) == [0, 1]


def test_jm_all_uses_the_vol_label_and_the_right_features(monkeypatch):
    calls = []

    def fake(y, X, lam, rule="mean", **kw):
        calls.append((X.shape[1], float(lam), rule, float(np.asarray(X)[10, 0])))
        return {"w": np.full(len(y), 1.0), "fits": []}

    monkeypatch.setattr(jump, "jm_path", fake)
    monkeypatch.setattr(jump, "jm_cv", lambda *a, **k: (np.ones(len(a[1])), {}))
    y = np.random.default_rng(1).standard_normal(300)
    signals.jm_all(y, [100], 290, with_cv=False)
    assert [(c[0], c[1], c[2]) for c in calls] == [(3, 50.0, "mean"), (1, 50.0, "feat0")]  # JM-fix then JM-vol
    assert calls[0][3] == pytest.approx(jump.sortino_features(y)[10, 0])
    assert calls[1][3] == pytest.approx(jump.vol_feature(y)[10, 0])
    calls.clear()
    signals.jm_all(y, [100], 290, with_cv=True)
    assert [c[2] for c in calls] == ["mean", "feat0"] + ["mean"] * len(jump.LAMBDAS)  # CV lambdas use the same label as JM-fix
    assert [c[1] for c in calls[2:]] == list(jump.LAMBDAS)


def test_simulation_jm_label_rule_by_config(monkeypatch):
    seen = []

    def fake(y, X, lam, rule="mean", **kw):
        seen.append((X.shape[1], rule))
        return {"w": np.ones(len(y)), "fits": []}

    monkeypatch.setattr(jump, "jm_path", fake)
    monkeypatch.setattr(bocpd, "bocpd_run", lambda y, kind, H, G: {"W2": None})
    monkeypatch.setattr(bocpd, "bocpd_signal", lambda res, rs: {"w_hyst": np.ones(5)})
    monkeypatch.setattr(hmm, "hmm_run", lambda y: {"p_high": np.zeros(len(y))})
    y = np.ones(20)
    simulate.chain_signals(y, "A")
    assert seen == [(3, "feat0"), (1, "feat0")]
    seen.clear()
    simulate.chain_signals(y, "B")
    assert seen == [(3, "mean"), (1, "feat0")]


# ------------------------------------------------------------------------------------------------ BOCPD NaN handling
def test_bocpd_signal_nan_handling_keeps_long_state_into_the_band(monkeypatch):
    """p is NaN before the reference start: those days are long and the hysteresis state entering the reference period is
    'long' (a NaN must not be read as a high probability). Half rule: NaN -> long."""
    nan = np.nan
    p = np.array([nan, nan, 0.5, 0.5, 0.8, 0.5, 0.2, 0.5])
    monkeypatch.setattr(bocpd, "expanding_ref", lambda med, start: np.zeros(len(med)))
    monkeypatch.setattr(bocpd, "median_and_prob_above", lambda W, x, ref=None: (np.zeros(len(p)), p))
    out = bocpd.bocpd_signal({"med": np.zeros(8), "W2": np.zeros((8, 2)), "x": np.array([0.0, 1.0])}, 2)
    np.testing.assert_array_equal(out["w_hyst"], [1, 1, 1, 1, 0, 0, 1, 1])
    np.testing.assert_array_equal(out["w_half"], [1, 1, 1, 1, 0, 1, 1, 1])


# ------------------------------------------------------------------------------------------------ GARCH failure path
class _Res:
    def __init__(self, om, al, be, nu, flag=0, cv=1.0):
        self.params = {"omega": om, "alpha[1]": al, "beta[1]": be, "nu": nu}
        self.convergence_flag = flag
        self.conditional_volatility = np.array([0.5, cv])


def _patch_arch(monkeypatch, script):
    import arch

    calls = []

    class AM:
        distribution = None

        def __init__(self, yy, **kw):
            calls.append(len(yy))

        def fit(self, **kw):
            item = script.pop(0)
            if isinstance(item, Exception):
                raise item
            return item

    monkeypatch.setattr(arch, "arch_model", AM)
    return calls


def test_garch_refit_schedule_and_failure_paths(monkeypatch):
    T = 620
    y = np.random.default_rng(2).standard_normal(T) * 1.2
    good1, good2 = _Res(0.05, 0.08, 0.85, 7.0, cv=1.3), _Res(0.04, 0.10, 0.80, 6.0, flag=1, cv=1.1)
    script = [good1, good2, RuntimeError("boom"), _Res(0.1, 0.6, 0.6, 7.0), _Res(0.1, 0.1, 0.1, 1.5), _Res(0.03, 0.05, 0.9, 8.0, cv=0.9)]
    calls = _patch_arch(monkeypatch, script)
    out = baselines.garch_run(y)
    assert calls == [500, 521, 542, 563, 584, 605]  # r = 499 + 21 k: window y[: r + 1]
    assert out["n_fail"] == 3 and out["n_nonconv"] == 1  # flag != 0 is counted, and that fit is still used
    assert [f["used"] for f in out["fits"]] == [True, True, False, False, False, True]
    assert [f["flag"] for f in out["fits"]][:2] == [0, 1]
    params = [(0.05, 0.08, 0.85, 7.0), (0.04, 0.10, 0.80, 6.0)] + [(0.04, 0.10, 0.80, 6.0)] * 3 + [(0.03, 0.05, 0.9, 8.0)]
    hs = [1.3**2, 1.1**2, None, None, None, 0.9**2]
    H = np.nan
    var2 = np.full(T, np.nan)
    nu = np.full(T, np.nan)
    for k, r in enumerate(range(499, T, 21)):
        om, al, be, n = params[k]
        if hs[k] is not None:
            H = hs[k]  # on a failed refit the recursion value H is kept (not reset)
        for t in range(r, min(r + 21, T)):
            v1 = om + al * y[t] ** 2 + be * H
            var2[t] = om + (al + be) * v1
            nu[t] = n
            H = v1
    np.testing.assert_allclose(out["var2"], var2, rtol=1e-12, equal_nan=True)
    np.testing.assert_allclose(out["nu"], nu, equal_nan=True)


def test_garch_first_refit_failure_raises(monkeypatch):
    _patch_arch(monkeypatch, [RuntimeError("no fit")])
    with pytest.raises(RuntimeError):
        baselines.garch_run(np.random.default_rng(0).standard_normal(520))


def test_garch_t5_distribution_is_pinned_to_nu():
    d = baselines._fixed_nu_dist(5.0)
    assert d.bounds(None) == [(5.0 - 1e-6, 5.0 + 1e-6)]
    np.testing.assert_array_equal(d.starting_values(None), [5.0])
    a, b = d.constraints()
    assert a.tolist() == [[1.0], [-1.0]] and b.tolist() == [5.0 - 1e-6, -(5.0 + 1e-6)]


# ------------------------------------------------------------------------------------------------ HMM floor
def test_hmm_variance_floor_is_one_thousandth_of_the_sample_variance():
    rng = np.random.default_rng(4)
    y = np.r_[np.zeros(300), rng.standard_normal(300) * 2.0]  # the low state collapses onto the floor
    A, s2, ll = hmm.fit_hmm(y)
    floor = 1e-3 * y.var()
    assert s2[0] == pytest.approx(floor, rel=1e-9) and s2[1] > 10 * floor


# ------------------------------------------------------------------------------------------------ bootstrap percentiles
def test_bootstrap_confidence_limits_are_the_2_5_and_97_5_percentiles():
    rng = np.random.default_rng(8)
    ra, rb = rng.standard_normal(80) * 0.01 + 0.0003, rng.standard_normal(80) * 0.012
    B, seed, block = 400, 17, 5
    n = len(ra)
    r = np.random.default_rng(seed)
    d = ra - rb
    chunks, sh = [], []
    for a in range(0, B, 500):
        idx = significance.stationary_bootstrap_indices(n, min(500, B - a), block, r)
        chunks.append(d[idx].mean(axis=1) * 252)
    out = economic.mean_diff_bootstrap(ra, rb, block, B, seed)
    exp = np.concatenate(chunks)
    assert out["lo"] == pytest.approx(np.percentile(exp, 2.5)) and out["hi"] == pytest.approx(np.percentile(exp, 97.5))
    assert out["diff_ann"] == pytest.approx(d.mean() * 252)
    r = np.random.default_rng(seed)
    idx = significance.stationary_bootstrap_indices(n, B, block, r)
    xa, xb = ra[idx], rb[idx]
    s = (xa.mean(axis=1) / xa.std(axis=1, ddof=1) - xb.mean(axis=1) / xb.std(axis=1, ddof=1)) * math.sqrt(252)
    o2 = economic.sharpe_diff_bootstrap(ra, rb, block, B, seed)
    assert o2["lo"] == pytest.approx(np.percentile(s, 2.5)) and o2["hi"] == pytest.approx(np.percentile(s, 97.5))
    r = np.random.default_rng(seed)
    means = d[significance.stationary_bootstrap_indices(n, B, block, r)].mean(axis=1)
    o3 = significance.bootstrap_mean_test(d, B, block, seed)
    assert o3["lo"] == pytest.approx(np.percentile(means, 2.5)) and o3["hi"] == pytest.approx(np.percentile(means, 97.5))


# ------------------------------------------------------------------------------------------------ simulation internals
class _ScriptedRng:
    """Stand-in for np.random.Generator: random() returns scripted values (scalar first, then the array)."""

    def __init__(self, first, u):
        self.first, self.u, self.calls = first, np.asarray(u, float), 0

    def random(self, size=None):
        self.calls += 1
        return self.first if size is None else self.u

    def standard_normal(self, size):
        return np.zeros(size)

    def standard_t(self, df, size):
        return np.zeros(size)


def test_simulation_initial_regime_probability_and_first_day_switch():
    # initial regime is high with probability P_LH / (P_LH + P_HL) = 0.2 (the stationary law), using the first random() call
    assert simulate.P_LH / (simulate.P_LH + simulate.P_HL) == pytest.approx(0.2)
    hi0 = [simulate.simulate_chain(_ScriptedRng(f, [0.5, 0.5]), "N", "A", True, T=2)[1][0] for f in (0.19, 0.21, 0.01, 0.99)]
    assert hi0 == [1, 0, 1, 0]
    freq = np.mean([simulate.simulate_chain(np.random.default_rng(s), "N", "A", True, T=1)[1][0] for s in range(3000)])
    assert 0.17 < freq < 0.23
    # day 1 can switch: low -> high iff u[1] < 1/400, high -> low iff u[1] < 1/100 (strict)
    reg = lambda f, u1: simulate.simulate_chain(_ScriptedRng(f, [0.9, u1]), "N", "A", True, T=2)[1].tolist()
    assert reg(0.5, 0.002) == [0, 1] and reg(0.5, 0.003) == [0, 0]
    assert reg(0.1, 0.009) == [1, 0] and reg(0.1, 0.011) == [1, 1]


def test_evaluate_signal_counts_a_switch_on_the_first_scored_day():
    T, start = 40, 10
    reg = np.zeros(T, dtype=int)
    w = np.ones(T)
    w[start:] = 0.0  # switch to cash exactly on the first scored day, while the true regime is low
    e = simulate.evaluate_signal(w, reg, start=start)
    assert e["n_false_alarms"] == 1 and e["switches_yr"] == pytest.approx(1 / ((T - start) / 252.0))
    assert e["false_alarms_yr"] == pytest.approx(e["switches_yr"])


# ------------------------------------------------------------------------------------------------ calendar boundaries
def _check_boundaries(ctx, fc, sg):
    d = ctx["dates"]
    fd, ec, rs = ctx["first_dec"], ctx["econ"], ctx["ref_start"]
    assert d[fd - 1] < run.DEV_START <= d[fd]
    assert d[ec - 1] < run.ECON_START <= d[ec]
    assert d[rs - 1] < run.REF_START_DATE <= d[rs]
    assert fc.date.min() == d[fd] and fc.date.max() == d[len(d) - 3]
    assert sg.date.min() == d[ec - 20] and sg.date.max() == d[len(d) - 3]


def test_boundary_days_on_the_business_day_calendar(base):
    """2015-01-01 and 2013-01-01 are trading days of this calendar (the day itself is the first one, `>=`), 2017-01-01 is a
    Sunday (first day is 2017-01-02). Exact first dates, not just counts."""
    ctx = base.ctx
    d = ctx["dates"]
    assert d[ctx["first_dec"]] == pd.Timestamp("2015-01-01") and d[ctx["ref_start"]] == pd.Timestamp("2013-01-01")
    assert d[ctx["econ"]] == pd.Timestamp("2017-01-02")
    assert base.forecasts.date.min() == pd.Timestamp("2015-01-01")
    assert base.signals.date.min() == pd.Timestamp("2016-12-05")  # 20 business days before 2017-01-02
    _check_boundaries(ctx, base.forecasts, base.signals)


def test_boundary_days_when_the_boundary_day_is_not_a_trading_day(monkeypatch):
    """If 2015-01-01 / 2013-01-01 are holidays the next trading day is the first (searchsorted left), never the day before."""
    _fake_slow_models(monkeypatch, M_RET)
    cal = pd.bdate_range("2012-02-06", periods=M_RET + 5).difference([pd.Timestamp("2015-01-01"), pd.Timestamp("2013-01-01")])[: M_RET + 1]
    d0 = make_prices()
    d0.index = cal
    out = run.assemble(d0)
    d = out.ctx["dates"]
    assert d[out.ctx["first_dec"]] == pd.Timestamp("2015-01-02") and d[out.ctx["first_dec"] - 1] == pd.Timestamp("2014-12-31")
    assert d[out.ctx["ref_start"]] == pd.Timestamp("2013-01-02") and d[out.ctx["ref_start"] - 1] == pd.Timestamp("2012-12-31")
    assert d[out.ctx["econ"]] == pd.Timestamp("2017-01-02")
    _check_boundaries(out.ctx, out.forecasts, out.signals)


# ------------------------------------------------------------------------------------------------ arguments passed on by assemble
def _month_start_calendar():
    """A price calendar in which the day with index M-2 (the first day WITHOUT a decision) is the first business day of a
    month, so that a month-start list built from one day too many would contain it."""
    for k in range(0, 60):
        idx = pd.bdate_range(pd.Timestamp("2012-02-06") + pd.offsets.BDay(k), periods=M_RET + 1)
        dates = idx[1:]
        if dates[M_RET - 2].month != dates[M_RET - 3].month and dates[M_RET - 2].year != 2024:
            return idx
    raise AssertionError("no calendar found")


def test_assemble_hands_the_right_month_starts_and_end_to_the_jump_model(monkeypatch):
    """JM-CV re-selects lambda on the first decision day of each month; the list must stop at the last decision day M-3
    and `t_end` must be M-2 (the number of decision days), never one more."""
    seen = {}
    _fake_slow_models(monkeypatch, M_RET)
    fake = run._jm

    def spy(args):
        seen["args"] = args
        return fake(args)

    monkeypatch.setattr(run, "_jm", spy)
    d0 = make_prices()
    d0.index = _month_start_calendar()
    out = run.assemble(d0)
    y, month_starts, t_end = seen["args"]
    dates, econ = out.ctx["dates"], out.ctx["econ"]
    assert t_end == M_RET - 2
    assert dates[M_RET - 2].month != dates[M_RET - 3].month  # power: the index M-2 IS a month start in this calendar
    expected = [t for t in range(econ, M_RET - 2) if t == econ or (dates[t].year, dates[t].month) != (dates[t - 1].year, dates[t - 1].month)]
    assert list(month_starts) == expected and max(month_starts) < M_RET - 2


def test_assemble_bocpd_signals_use_the_reference_start_of_2013(base):
    """The hysteresis / half-rule signals of every BOCPD variant are bocpd_signal(result, ref_start) with ref_start the
    index of 2013-01-01 (not one day later), for the main run, the 600 grid and the two alternative hazards."""
    ctx = base.ctx
    rs = ctx["ref_start"]
    assert ctx["dates"][rs] == pd.Timestamp("2013-01-01")
    res = ctx["res"]
    for got, name in ((ctx["sg"], "BOCPD-t"), (ctx["alt"]["H=1/125"], "BOCPD-t(H=1/125)"), (ctx["alt"]["H=1/500"], "BOCPD-t(H=1/500)")):
        exp = bocpd.bocpd_signal(res[name], rs)
        for k in exp:
            np.testing.assert_array_equal(got[k], exp[k])
        assert np.isnan(exp["ref"][rs - 1]) and np.isfinite(exp["ref"][rs])  # the reference starts exactly at ref_start
    s = base.signals.set_index("date")
    idx = ctx["dates"][ctx["econ"] : ctx["end"]]
    np.testing.assert_array_equal(s.loc[idx, "BOCPD-hyst"], bocpd.bocpd_signal(res["BOCPD-t"], rs)["w_hyst"][ctx["econ"] : ctx["end"]])
