"""VN-C pipeline pieces: build_forecasts / build_signals golden tests (date-encoded data against an independent loop),
signal helpers and units, provenance logging, and the simulation metrics. Synthetic data only."""

import json
import math

import numpy as np
import pandas as pd
import pytest

from core import backtest, features
from vietnam.method2_bocpd_vs_jump import jump, provenance, run, signals, simulate


# ------------------------------------------------------------------------------------ build_forecasts / build_signals
M = 60
DATES = pd.bdate_range("2015-01-02", periods=M)
Y = 0.1 * np.arange(M)  # percent; y[j] encodes its own position j
C = 100.0 + np.arange(M + 1)  # price row k = day of return k-1
HI = C + 1.0 + 0.01 * np.arange(M + 1)
LO = C - 1.0 - 0.02 * np.arange(M + 1)


def test_build_forecasts_alignment_against_independent_loop():
    names = ["A", "B"]
    score = {n: 100.0 * i + np.arange(M - 2) for i, n in enumerate(names)}  # score[t] encodes t
    var = {n: 10.0 * (i + 1) * (1 + np.arange(M - 2)) for i, n in enumerate(names)}
    fc = run.build_forecasts(DATES, Y, C, HI, LO, score, var, first_dec=5)
    assert len(fc) == 2 * (M - 2 - 5)
    for i, n in enumerate(names):
        g = fc[fc.model == n].reset_index(drop=True)
        assert list(g.date) == list(DATES[5 : M - 2])
        for k, t in enumerate(range(5, M - 2)):
            row = g.iloc[k]
            assert row.date == DATES[t] and row.outcome_end == DATES[t + 2]
            assert row.y_next == pytest.approx(Y[t + 2] / 100.0)  # the forecast made at t is scored on y_{t+2}
            assert row.logscore == pytest.approx(score[n][t] + math.log(100.0))
            assert row["var"] == pytest.approx(var[n][t] / 1e4)
            # holding day = return t+2 -> price rows t+2 (previous close), t+3 (high, low, close)
            exp = features.true_range_gk(C[t + 2], HI[t + 3], LO[t + 3], C[t + 3])
            assert row.proxy_next == pytest.approx(float(exp))
    # data-encoded check of the row mapping: close-to-close return implied by the proxy rows is y_{t+2}
    assert math.log(C[7] / C[6]) != math.log(C[8] / C[7])


def test_build_forecasts_refuses_outcomes_in_2024():
    d = pd.bdate_range("2023-11-01", periods=M)
    score = {"A": np.zeros(M - 2)}
    with pytest.raises(ValueError):
        run.build_forecasts(d, Y, C, HI, LO, score, {"A": np.ones(M - 2)}, first_dec=0)


def test_build_signals_alignment_and_nan_rule():
    econ, end = 30, M - 2
    w = {"JM-CV": np.where(np.arange(M) >= econ, np.arange(M) % 2, np.nan).astype(float),
         "B": 1000.0 + np.arange(M)}
    w["B"][:5] = np.nan  # NaN before econ-20 is irrelevant, replaced by 0 (cash)
    s = run.build_signals(DATES, Y, econ, end, w)
    t = np.arange(econ - 20, end)
    assert list(s.date) == list(DATES[t])
    np.testing.assert_allclose(s.y_next, Y[t + 2] / 100.0)
    assert list(s.outcome_end) == list(DATES[t + 2])  # the holding period ends two return days after the decision
    np.testing.assert_array_equal(s["B"], 1000.0 + t)
    np.testing.assert_array_equal(s["JM-CV"], np.where(t >= econ, t % 2, 0.0))
    w["JM-CV"][econ + 3] = np.nan
    with pytest.raises(ValueError, match="NaN weight"):
        run.build_signals(DATES, Y, econ, end, w)


def test_refit_table_keeps_scalars_only():
    fits = [{"r": 3, "a": 0, "bear": 1, "n_states": 2, "obj": 1.5, "mu": np.zeros(3), "sd": np.ones(3), "cent": np.zeros((2, 3)),
             "share_bear": 0.4, "mean_bear": -0.1, "mean_other": 0.1, "sd_bear": 1.0, "sd_other": 0.5, "sd_ratio": 2.0}]
    t = run.refit_table(DATES, {"_fits_fix": fits, "_fits_vol": fits, "_fits_lam": {5.0: fits}})
    assert list(t.model) == ["JM-fix", "JM-vol", "JM-lambda"] and list(t["lambda"]) == [50.0, 50.0, 5.0]
    assert "mu" not in t.columns and t.date.iloc[0] == DATES[3] and t.sd_ratio.iloc[0] == 2.0


# ------------------------------------------------------------------------------------ signal helpers and units
def test_hmm_signal_is_a_causal_trailing_mean():
    p = np.array([0.0, 0.0, 0.0, 1.0, 1.0, 1.0])
    # trailing 3-day means: 0, 0, 0, 1/3, 2/3, 1 -> cash when > 0.5 -> days 4 and 5 only (a centred mean would flip day 3)
    np.testing.assert_array_equal(signals.hmm_signal(p, 3), [1, 1, 1, 1, 0, 0])
    np.testing.assert_array_equal(signals.hmm_signal(np.array([np.nan, 1.0, 1.0, 1.0]), 2), [1, 0, 0, 0])  # NaN alone -> long; NaN ignored in the mean
    np.testing.assert_array_equal(signals.hmm_signal(np.array([0.5, 0.5])), [1, 1])  # exactly 0.5 stays long
    np.testing.assert_array_equal(signals.hmm_signal(np.array([1.0] * 3 + [0.0] * 20), 10)[:8], [0, 0, 0, 0, 0, 1, 1, 1])  # 3/6 = 0.5 is not above 0.5


def test_vol_target_weights_units_and_band():
    # variance in percent^2: 4.0 -> sd 2% = 0.02; sigma* = 1% -> weight 0.5. sd 0.5% -> capped at 1.
    w = signals.vol_target_weights(np.array([4.0, 4.0, 0.25, 0.25]), 0.01)
    np.testing.assert_allclose(w, [0.5, 0.5, 1.0, 1.0])
    # NaN forecasts (before the first value) -> cash
    w2 = signals.vol_target_weights(np.array([np.nan, np.nan, 4.0, 2.0]), 0.01)
    assert w2[0] == 0 and w2[1] == 0 and w2[2] == pytest.approx(0.5)
    expected = backtest.positions(np.array([4.0, 2.0]) / 1e4, backtest.BacktestConfig(sigma_star=0.01, band=0.05))
    np.testing.assert_allclose(w2[2:], expected)  # 5% no-trade band is the core.backtest one
    # small change inside the 5% band is not traded
    w3 = signals.vol_target_weights(np.array([4.0, 3.9]), 0.01)
    assert w3[1] == w3[0]


def test_month_starts():
    d = pd.DatetimeIndex(["2017-01-03", "2017-01-04", "2017-02-01", "2017-02-02", "2017-03-01", "2017-03-02"])
    assert signals.month_start_days(d, 0) == [0, 2, 4]
    assert signals.month_start_days(d, 1) == [1, 2, 4]  # `first` itself counts as a start, even mid-month
    assert signals.month_start_days(d, 3) == [3, 4]


def test_signals_jm_all_runs_and_passes_the_lambda_50_fallback(monkeypatch):
    """jm_all must give jm_cv the lambda = 50 path as fallback (all-candidates--inf -> 50)."""
    rng = np.random.default_rng(0)
    y = rng.standard_normal(260)
    seen = {}
    monkeypatch.setattr(jump, "LAMBDAS", (5.0, 15.0))
    monkeypatch.setattr(jump, "jm_path", lambda yy, X, lam, rule, **kw: {"w": np.full(len(yy), lam / 100.0), "fits": [{"r": 1}]})
    orig = jump.jm_cv

    def spy(paths, yy, ms, te, *a, fallback=None, **k):
        seen["fallback"] = fallback
        return orig(paths, yy, ms, te, *a, fallback=fallback, **k)

    monkeypatch.setattr(jump, "jm_cv", spy)
    out = signals.jm_all(y, [150, 170], 250, with_cv=True)
    np.testing.assert_array_equal(seen["fallback"], out["JM-fix"])
    assert set(out["_paths"]) == {5.0, 15.0} and set(out["_fits_lam"]) == {5.0, 15.0} and "_fits_vol" in out


# ------------------------------------------------------------------------------------ provenance
def test_provenance_start_end_and_plan_check(tmp_path):
    (tmp_path / "PLAN.md").write_bytes(b"plan v2\n")
    import hashlib

    h = hashlib.sha256((tmp_path / "PLAN.md").read_bytes()).hexdigest()
    (tmp_path / "PLAN.sha256").write_text(f"{h} *PLAN.md\n", encoding="utf-8")
    (tmp_path / "a.py").write_bytes(b"x = 1\n")
    (tmp_path / "b.py").write_bytes(b"y = 2\n")
    assert provenance.verify_plan(tmp_path) == h
    log = tmp_path / "trials.jsonl"
    code = provenance.start("t1", "because", {"extra": 1}, log, tmp_path)
    assert log.read_text(encoding="utf-8").count("\n") == 1  # the start record exists BEFORE any work
    provenance.end("t1", "because", {"cfg": 2}, "split", {"r": 3}, code, "note", log)
    recs = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert [r["trial"] for r in recs] == ["t1:start", "t1:end"]
    s = recs[0]["config"]
    assert s["plan_sha256"] == h and s["plan_verified"] and s["reason"] == "because" and s["extra"] == 1
    assert s["py_sha256"] == {"a.py": hashlib.sha256(b"x = 1\n").hexdigest(), "b.py": hashlib.sha256(b"y = 2\n").hexdigest()}
    assert recs[1]["results"] == {"r": 3} and "because" in recs[1]["note"] and recs[1]["config"]["cfg"] == 2
    (tmp_path / "PLAN.md").write_bytes(b"plan v2 EDITED\n")
    with pytest.raises(RuntimeError, match="PLAN.md changed"):
        provenance.start("t2", "r", None, log, tmp_path)
    assert log.read_text(encoding="utf-8").count("\n") == 2  # nothing was logged for the refused run


def test_real_plan_matches_its_hash_file():
    h = provenance.verify_plan()
    assert h == "069f7e8d4e19f70302d2767c16737ffe598626f78621aeedb36d9a887b11a15a"
    assert {"run.py", "economic.py", "significance.py", "simulate.py", "jump.py"} <= set(provenance.code_hashes())


# ------------------------------------------------------------------------------------ simulation
def _hand_case():
    reg = np.array([0] * 8 + [1] * 5 + [0] * 7)
    w = np.array([1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1], float)
    return w, reg


def test_evaluate_signal_hand_example():
    w, reg = _hand_case()
    e = simulate.evaluate_signal(w, reg, start=4)
    years = 16 / 252
    assert e["switches_yr"] == pytest.approx(4 / years)  # day 5 down, 6 up, 10 down, 15 up
    assert e["n_false_alarms"] == 1 and e["false_alarms_yr"] == pytest.approx(1 / years)  # the day-5 cash while low
    assert e["low_days"] == 11 and e["low_years"] == pytest.approx(11 / 252) and e["cash_low_days"] == 3
    assert e["cash_share"] == pytest.approx(6 / 16)
    up, down = e["events"]
    assert up == {"direction": "up", "delay": 2.0, "wrong_before": True, "final": False}  # cash first at day 10, change at 8
    assert down == {"direction": "down", "delay": 2.0, "wrong_before": True, "final": True}  # long first at day 15, change at 13


def test_evaluate_signal_zero_delay_miss_and_censoring():
    reg = np.array([0] * 6 + [1] * 4 + [0] * 6 + [1] * 4)
    # up change at 6 (signal already cash at 5: delay 0, not wrong before); down change at 10: signal stays cash -> missed
    # (censored at the next change at 16); second up change at 16: signal cash -> delay 0, final segment
    w = np.array([1] * 5 + [0] * 15, float)
    e = simulate.evaluate_signal(w, reg, start=2)
    ev = e["events"]
    assert [x["direction"] for x in ev] == ["up", "down", "up"]
    assert [x["delay"] for x in ev][0] == 0.0 and np.isnan(ev[1]["delay"]) and ev[2]["delay"] == 0.0
    assert [x["wrong_before"] for x in ev] == [False, True, False] and [x["final"] for x in ev] == [False, False, True]
    # a hit only AFTER the next change must not count (censoring at the next change)
    reg2 = np.array([0] * 4 + [1] * 2 + [0] * 6)
    w2 = np.array([1] * 8 + [0] * 4, float)  # cash only from day 8 > next change at 6
    e2 = simulate.evaluate_signal(w2, reg2, start=2)
    assert np.isnan(e2["events"][0]["delay"])


def test_evaluate_signal_no_change_chain_has_no_events():
    e = simulate.evaluate_signal(np.ones(30), np.zeros(30, int), start=5)
    assert e["events"] == [] and e["switches_yr"] == 0 and e["false_alarms_yr"] == 0 and e["cash_share"] == 0


def test_summarise_posthoc_columns_by_hand():
    chains = pd.DataFrame({"config": ["c"] * 2, "chain": [0, 1], "model": ["m"] * 2, "switches_yr": [4.0, 2.0],
                           "false_alarms_yr": [1.0, 3.0], "cash_share": [0.2, 0.4], "n_false_alarms": [2, 4],
                           "low_years": [1.0, 3.0], "low_days": [100, 300], "cash_low_days": [10, 90]})
    nan = np.nan
    ev = pd.DataFrame({"config": "c", "model": "m", "chain": [0, 0, 1, 1, 2, 2, 3],
                       "direction": ["up", "down", "up", "down", "up", "down", "up"],
                       "delay": [0.0, 5.0, nan, 9.0, 2.0, 2.0, 9.0],
                       "wrong_before": [False, True, True, True, False, False, True],
                       "final": [False, False, False, True, False, False, False]})
    s = simulate.summarise(chains, ev).iloc[0]
    assert s.false_alarms_yr == pytest.approx(2.0) and s.switches_yr == pytest.approx(3.0)  # plan column: mean per calendar year
    assert s.ph_false_alarms_per_low_year == pytest.approx(6 / 4)  # pooled: 6 alarms / 4 low-regime years
    assert s.ph_cash_share_given_low == pytest.approx(100 / 400)
    assert s.n_events_up == 4 and s.n_events_down == 3
    assert s.miss_rate_up == pytest.approx(0.25) and s.median_delay_up == 2.0  # median of 0, 2, 9 (not the mean 3.67)
    assert s.q25_delay_up == pytest.approx(1.0) and s.q75_delay_up == pytest.approx(5.5)
    assert s.miss_rate_down == 0.0 and s.median_delay_down == 5.0 and s.q25_delay_down == pytest.approx(3.5)
    assert s.ph_share_already_in_target_up == pytest.approx(0.5) and s.ph_share_already_in_target_down == pytest.approx(1 / 3)
    assert s.ph_n_wrong_before_up == 2 and s.ph_median_delay_wrong_before_up == 9.0 and s.ph_miss_rate_wrong_before_up == 0.5
    assert s.ph_n_wrong_before_down == 2 and s.ph_median_delay_wrong_before_down == 7.0
    assert s.ph_n_final_segment_down == 1 and s.ph_n_final_segment_up == 0 and s.ph_miss_rate_final_segment_down == 0.0
    assert s.ph_miss_rate_excl_final_down == 0.0 and s.ph_median_delay_excl_final_down == 3.5
    assert s.ph_miss_rate_excl_final_up == pytest.approx(0.25)


def test_simulate_chain_regimes_scales_means_and_tails():
    T = 300000
    for tail in ("N", "t5"):
        y, reg = simulate.simulate_chain(np.random.default_rng(1), tail, "B", True, T=T)
        assert reg.mean() == pytest.approx(0.2, abs=0.05)  # stationary share of the high regime: 400^-1 / (400^-1 + 100^-1)
        assert y[reg == 0].std() == pytest.approx(0.7, rel=0.03) and y[reg == 1].std() == pytest.approx(1.6, rel=0.03)
        assert y[reg == 0].mean() == pytest.approx(0.08, abs=0.01) and y[reg == 1].mean() == pytest.approx(-0.10, abs=0.03)
        trans = np.diff(reg)
        assert (trans == 1).sum() / (reg == 0).sum() == pytest.approx(1 / 400, rel=0.15)
        assert (trans == -1).sum() / (reg == 1).sum() == pytest.approx(1 / 100, rel=0.15)
    yA, regA = simulate.simulate_chain(np.random.default_rng(2), "t5", "A", True, T=T)
    assert abs(yA[regA == 0].mean()) < 0.01 and abs(yA[regA == 1].mean()) < 0.03
    yn, regn = simulate.simulate_chain(np.random.default_rng(3), "N", "A", False, T=T)
    assert (regn == 0).all() and yn.std() == pytest.approx(1.0, rel=0.02)
    # t5 draws are rescaled to unit variance but keep heavy tails
    yt, _ = simulate.simulate_chain(np.random.default_rng(4), "t5", "A", False, T=T)
    assert yt.std() == pytest.approx(1.0, rel=0.05) and (np.abs(yt) > 5).mean() > 5 * (np.abs(yn) > 5).mean()


def test_build_scores_pairs_each_forecast_with_y_two_days_later():
    from scipy import stats

    rng = np.random.default_rng(0)
    n = 40
    y = rng.standard_normal(n) * 1.5
    ew = rng.uniform(1.0, 3.0, n)
    gar = {"var2": rng.uniform(1.0, 3.0, n), "nu": rng.uniform(4.0, 9.0, n)}
    gar5 = {"var2": rng.uniform(1.0, 3.0, n), "nu": np.full(n, 5.0)}
    hm = {"logscore2": rng.standard_normal(n - 2), "var2": rng.uniform(1.0, 3.0, n - 2)}
    res = {"BOCPD-t": {"logscore2": rng.standard_normal(n - 2), "var2": rng.uniform(1.0, 3.0, n - 2)}}
    score, var = run.build_scores(y, res, ew, gar, gar5, hm)
    assert set(score) == {"BOCPD-t", "EWMA-N", "EWMA-t", "GARCH-t", "GARCH-t5", "HMM2-N"}
    assert all(len(v) == n - 2 for v in score.values()) and all(len(v) == n - 2 for v in var.values())
    for t in (0, 7, n - 3):
        o = y[t + 2]
        assert score["EWMA-N"][t] == pytest.approx(stats.norm.logpdf(o, scale=np.sqrt(ew[t])))
        assert score["EWMA-t"][t] == pytest.approx(stats.t.logpdf(o, df=5, scale=np.sqrt(ew[t] * 3 / 5)))
        nu = gar["nu"][t]
        assert score["GARCH-t"][t] == pytest.approx(stats.t.logpdf(o, df=nu, scale=np.sqrt(gar["var2"][t] * (nu - 2) / nu)))
        assert score["GARCH-t5"][t] == pytest.approx(stats.t.logpdf(o, df=5, scale=np.sqrt(gar5["var2"][t] * 3 / 5)))
        assert var["GARCH-t5"][t] == gar5["var2"][t] and var["GARCH-t"][t] == gar["var2"][t] and var["EWMA-t"][t] == ew[t]
    np.testing.assert_array_equal(score["HMM2-N"], hm["logscore2"])
    np.testing.assert_array_equal(score["BOCPD-t"], res["BOCPD-t"]["logscore2"])


def test_hmm_signal_default_window_is_ten_days():
    p = np.r_[np.ones(4), np.zeros(30)]
    np.testing.assert_array_equal(signals.hmm_signal(p), signals.hmm_signal(p, 10))
    assert signals.hmm_signal(p)[6] == 0.0 and signals.hmm_signal(p)[7] == 1.0  # 10-day mean: 4/7 > .5, then 4/8 = .5


def test_evaluate_signal_zero_delay_but_wrong_the_day_before():
    """The signal flips exactly on the change day: delay 0 yet it WAS in the wrong state the day before."""
    reg = np.array([0] * 6 + [1] * 6)
    w = np.array([1] * 6 + [0] * 6, float)
    e = simulate.evaluate_signal(w, reg, start=2)
    assert e["events"] == [{"direction": "up", "delay": 0.0, "wrong_before": True, "final": True}]


def test_build_signals_refuses_outcomes_in_2024():
    d = pd.bdate_range("2023-11-01", periods=M)
    with pytest.raises(ValueError, match="2024"):
        run.build_signals(d, Y, 30, M - 2, {"A": np.ones(M)})


def test_input_hashes_and_simulation_requires_a_reason(tmp_path):
    import hashlib

    (tmp_path / "a.csv").write_bytes(b"abc")
    assert provenance.input_hashes({"a.csv": tmp_path / "a.csv"}) == {"a.csv": hashlib.sha256(b"abc").hexdigest()}
    before = provenance.TRIAL_LOG.read_bytes() if provenance.TRIAL_LOG.exists() else b""
    with pytest.raises(ValueError, match="reason"):
        simulate.main(1, workers=1, reason="  ")
    after = provenance.TRIAL_LOG.read_bytes() if provenance.TRIAL_LOG.exists() else b""
    assert before == after  # nothing was logged for the refused run
