"""VN-C economics and significance: golden tests against independent re-computations (pure python loops).
Synthetic data only."""

import math

import numpy as np
import pandas as pd
import pytest

from core import stats_tests
from vietnam.method2_bocpd_vs_jump import data_vnc, economic, significance, signals

STRATS = economic.STRATS


# ---------------------------------------------------------------------------------------- helpers
def _sticky(rng, n, p_stay=0.9):
    w, cur = [], 1.0
    for _ in range(n):
        if rng.random() > p_stay:
            cur = 1.0 - cur
        w.append(cur)
    return np.array(w)


def _sig(n=330, seed=0, start="2016-11-14"):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=n, name="date")
    d = {"y_next": rng.standard_normal(n) * 0.01 + 0.0003}
    for k, name in enumerate(economic.SIGNALS):
        d[name] = _sticky(rng, n, 0.8 + 0.03 * k)
    d["VolTarget"] = np.round(rng.uniform(0.2, 1.0, n), 1)
    for lam in (5, 15, 150):
        d[f"JM-lam{lam}"] = _sticky(rng, n, 0.9)
    return pd.DataFrame(d, index=idx)


def ref_returns(w, y, cost_bps):
    prev, out = 0.0, []
    for wi, yi in zip(w, y):
        out.append(wi * (math.exp(yi) - 1.0) - abs(wi - prev) * cost_bps / 1e4)
        prev = wi
    return np.array(out)


def ref_metrics(r, w):
    r = np.asarray(r)
    wealth = np.cumprod(1 + r)
    years = len(r) / 252
    peak = np.maximum.accumulate(wealth)
    sw = sum(abs(b - a) > 1e-12 for a, b in zip(np.r_[0.0, w][:-1], w))
    return {"sharpe": r.mean() / r.std(ddof=1) * math.sqrt(252), "ann_return": wealth[-1] ** (1 / years) - 1,
            "max_drawdown": (wealth / peak - 1).min(), "avg_weight": float(np.mean(w)), "cash_share": float(np.mean(np.asarray(w) == 0)),
            "switches_yr": sw / years, "turnover_yr": float(np.abs(np.diff(np.r_[0.0, w])).sum() / years)}


def ref_weights(sig, lag):
    start = int(np.searchsorted(sig.index.to_numpy(), np.datetime64("2017-01-01")))
    cut = {n: sig[n].to_numpy()[start:] for n in list(economic.SIGNALS) + ["VolTarget"]}
    n = len(sig) - start
    cut["B&H"] = np.ones(n)
    cut["ConstExposure"] = np.full(n, cut["BOCPD-hyst"].mean())
    cut["ConstExposure-JMCV"] = np.full(n, cut["JM-CV"].mean())
    return {k: np.r_[np.zeros(lag), v][:n] for k, v in cut.items()}, start


@pytest.fixture
def small_boot(monkeypatch):
    orig_s, orig_m = economic.sharpe_diff_bootstrap, economic.mean_diff_bootstrap
    monkeypatch.setattr(economic, "sharpe_diff_bootstrap", lambda ra, rb, block, B=400, seed=1: orig_s(ra, rb, block, B=400, seed=seed))
    monkeypatch.setattr(economic, "mean_diff_bootstrap", lambda ra, rb, block, B=400, seed=1: orig_m(ra, rb, block, B=400, seed=seed))


# ---------------------------------------------------------------------------------------- net returns, cost, direction
def test_net_returns_hand_example_cost_timing_and_direction():
    w = np.array([1.0, 1.0, 0.0, 0.0, 0.5, 1.0])
    y = np.log(np.array([1.01, 0.98, 1.03, 1.02, 0.99, 1.05]))
    r = economic.net_returns(w, y, 50.0)  # 50 bps per side
    exp = np.array([1.01 - 1 - 0.005, 0.98 - 1, 0.0 - 0.005, 0.0, 0.5 * (0.99 - 1) - 0.0025, 1.05 - 1 - 0.0025])
    np.testing.assert_allclose(r["ret"].to_numpy(), exp, atol=1e-12)
    np.testing.assert_allclose(r["turnover"].to_numpy(), [1, 0, 1, 0, 0.5, 0.5])
    assert economic.net_returns(w, y, 0.0)["ret"].iloc[0] == pytest.approx(0.01)  # cost really is a parameter


def test_switches_per_year_includes_entry_and_matches_signals_helper():
    w = np.array([1.0, 1.0, 0.0, 1.0] + [1.0] * 248)  # entry (cash -> 1) + 2 changes = 3 over exactly one year
    assert signals.switches_per_year(w) == pytest.approx(3.0)
    assert signals.switches_per_year(np.zeros(252)) == 0.0
    assert economic.switches_per_year is signals.switches_per_year
    half = np.r_[np.full(126, 0.5), np.full(126, 1.0)]
    assert signals.switches_per_year(half) == pytest.approx(2.0)  # entry to 0.5 and 0.5 -> 1


def test_lag_weights():
    w = np.array([1.0, 0.0, 1.0, 1.0])
    np.testing.assert_array_equal(signals.lag_weights(w, 2), [0, 0, 1, 0])
    np.testing.assert_array_equal(signals.lag_weights(w, 0), w)
    assert signals.lag_weights(w, 0) is not w


# ---------------------------------------------------------------------------------------- build_weights / run_all
@pytest.mark.parametrize("lag", [0, 1, 4, 9])
def test_build_weights_cuts_at_2017_then_delays_every_strategy_identically(lag):
    sig = _sig()
    exp, start = ref_weights(sig, lag)
    got = economic.build_weights(sig, lag)
    assert set(got) == set(STRATS)
    for k in STRATS:
        np.testing.assert_allclose(got[k], exp[k], atol=1e-12, err_msg=k)
        assert (got[k][:lag] == 0).all()  # every strategy, benchmarks and constants included, is in cash for k days
    assert sig.index[start] >= pd.Timestamp("2017-01-01") > sig.index[start - 1]


def test_run_all_golden_table_lag_and_bootstrap(small_boot):
    sig = _sig(seed=1)
    out = economic.run_all(sig)
    start = int(np.searchsorted(sig.index.to_numpy(), np.datetime64("2017-01-01")))
    y = sig["y_next"].to_numpy()[start:]
    base, _ = ref_weights(sig, 0)
    t = out["table"]
    assert len(t) == len(STRATS) * 3
    for c in economic.COSTS:
        for s in STRATS:
            row = t[(t.strategy == s) & (t.cost_bps_side == c)].iloc[0]
            m = ref_metrics(ref_returns(base[s], y, c), base[s])
            for k in ("sharpe", "ann_return", "max_drawdown", "avg_weight", "cash_share", "switches_yr", "turnover_yr"):
                assert row[k] == pytest.approx(m[k], rel=1e-9, abs=1e-12), (s, c, k)
    lg = out["lag"]
    for lag in economic.LAGS:
        wl, _ = ref_weights(sig, lag)
        for s in STRATS:
            row = lg[(lg.strategy == s) & (lg.lag == lag)].iloc[0]
            m = ref_metrics(ref_returns(wl[s], y, 27.5), wl[s])
            assert row["sharpe"] == pytest.approx(m["sharpe"], rel=1e-9) and row["ann_return"] == pytest.approx(m["ann_return"], rel=1e-9)
    b = out["boot"]
    pair = b[b.pair == "BOCPD-hyst - JM-CV"]
    assert list(pair.block) == [21, 10, 63]
    ra, rb = ref_returns(base["BOCPD-hyst"], y, 27.5), ref_returns(base["JM-CV"], y, 27.5)
    sh = lambda r: r.mean() / r.std(ddof=1) * math.sqrt(252)
    assert pair["diff"].iloc[0] == pytest.approx(sh(ra) - sh(rb), rel=1e-9)
    assert (pair.lo < pair["diff"]).all() and (pair["diff"] < pair.hi).all()
    assert set(b.pair) == {"BOCPD-hyst - JM-CV"} | {f"{s} - B&H" for s in STRATS if s != "B&H"}
    assert set(out["breakeven"].strategy) == set(STRATS) - {"B&H"}


def test_cost_matters_and_start_is_2017(small_boot):
    sig = _sig(seed=2)
    a = economic.run_all(sig)["table"]
    pre = sig.copy()
    pre.loc[pre.index < "2017-01-01", :] = 7.0  # rows before 2017-01-01 must not affect anything
    b = economic.run_all(pre)["table"]
    pd.testing.assert_frame_equal(a, b)
    s = a[a.strategy == "JM-CV"].set_index("cost_bps_side")
    assert s.loc[15.0, "sharpe"] > s.loc[27.5, "sharpe"] > s.loc[55.0, "sharpe"]


# ---------------------------------------------------------------------------------------- bootstraps
def test_bootstraps_are_paired_identical_returns_give_zero_difference():
    r = np.random.default_rng(0).standard_normal(300) * 0.01
    s = economic.sharpe_diff_bootstrap(r, r.copy(), 21, B=300)
    m = economic.mean_diff_bootstrap(r, r.copy(), 21, B=300)
    assert s["diff"] == s["lo"] == s["hi"] == 0.0
    assert m["diff_ann"] == m["lo"] == m["hi"] == 0.0


def test_mean_diff_bootstrap_is_the_annualised_mean_difference_with_ci():
    rng = np.random.default_rng(3)
    ra, rb = rng.standard_normal(600) * 0.01 + 0.0006, rng.standard_normal(600) * 0.01
    m = economic.mean_diff_bootstrap(ra, rb, 10, B=800)
    assert m["diff_ann"] == pytest.approx((ra - rb).mean() * 252)
    assert m["lo"] < m["diff_ann"] < m["hi"] and m["block"] == 10
    assert (m["hi"] - m["lo"]) == pytest.approx(2 * 1.96 * (ra - rb).std() / math.sqrt(600) * 252, rel=0.35)


def test_sharpe_diff_bootstrap_ci_contains_estimate():
    rng = np.random.default_rng(2)
    ra, rb = rng.standard_normal(800) * 0.01 + 0.0004, rng.standard_normal(800) * 0.01
    out = economic.sharpe_diff_bootstrap(ra, rb, 21, B=1000)
    assert out["lo"] < out["diff"] < out["hi"]


# ---------------------------------------------------------------------------------------- post-hoc tables
def test_posthoc_tables_golden(small_boot):
    sig = _sig(seed=4)
    start = int(np.searchsorted(sig.index.to_numpy(), np.datetime64("2017-01-01")))
    y = sig["y_next"].to_numpy()[start:]
    idx = sig.index[start:]
    base, _ = ref_weights(sig, 0)
    lam = pd.DataFrame({"decision_idx": [1, 2, 3, 4], "lambda": [5.0, 5.0, 35.0, 150.0]})
    refits = pd.DataFrame({"model": ["JM-fix"] * 3, "lambda": [50.0] * 3, "r": [1, 2, 3], "n_states": [2, 1, 2],
                           "share_bear": [0.7, 0.0, 0.4], "mean_bear": [0.01, np.nan, -0.1], "mean_other": [0.1, 0.05, 0.2],
                           "sd_bear": [0.9, np.nan, 1.5], "sd_other": [1.0, 1.0, 1.0], "sd_ratio": [0.9, np.nan, 1.5]})
    ph = economic.posthoc(sig, lam, refits)
    v = ph["posthoc_vs_constant"]
    assert list(v.strategy) == ["BOCPD-hyst"] * 3 + ["JM-CV"] * 3
    for strat, const in (("BOCPD-hyst", "ConstExposure"), ("JM-CV", "ConstExposure-JMCV")):
        d = ref_returns(base[strat], y, 27.5) - ref_returns(base[const], y, 27.5)
        rows = v[v.strategy == strat]
        assert rows.vs_constant.eq(const).all() and rows.diff_ann.iloc[0] == pytest.approx(d.mean() * 252)
        assert rows.avg_exposure.iloc[0] == pytest.approx(base[strat].mean())
    yr = ph["posthoc_yearly"]
    for s in ("B&H", "JM-CV", "ConstExposure-JMCV"):
        r = pd.Series(ref_returns(base[s], y, 27.5), index=idx)
        for year, g in r.groupby(r.index.year):
            row = yr[(yr.strategy == s) & (yr.year == year)].iloc[0]
            assert row.total_return == pytest.approx(float((1 + g).prod() - 1))
            assert row.sharpe == pytest.approx(g.mean() / g.std(ddof=1) * math.sqrt(252))
            assert row.cash_share == pytest.approx(float((pd.Series(base[s], index=idx)[g.index] == 0).mean()))
    L = ph["posthoc_lambda"]
    ch = L[L.kind.str.startswith("CV chosen")].set_index("lambda")["n_months"]
    assert ch.to_dict() == {5.0: 2, 35.0: 1, 150.0: 1}
    fx = L[L.kind.str.contains("EX POST")].set_index("lambda")
    assert set(fx.index) == {5.0, 15.0, 150.0}
    for lam_, row in fx.iterrows():
        w = sig[f"JM-lam{int(lam_)}"].to_numpy()[start:]
        assert row.sharpe == pytest.approx(ref_metrics(ref_returns(w, y, 27.5), w)["sharpe"])
    assert "EX POST" in fx.kind.iloc[0]  # labelled as hindsight
    rs = ph["posthoc_jm_refit_summary"].iloc[0]
    assert rs.n_refits == 3 and rs.n_single_state == 1 and rs.n_bear_majority == 1 and rs.n_bear_lower_vol == 1
    assert rs.median_share_bear == pytest.approx(0.4) and rs.median_sd_ratio == pytest.approx(1.2)


# ---------------------------------------------------------------------------------------- break-even
def test_breakeven_cost_rule():
    rng = np.random.default_rng(0)
    y = rng.standard_normal(1500) * 0.01 - 0.0001
    w_bh = np.ones(1500)
    w = (y > np.quantile(y, 0.2)).astype(float)  # avoids the worst 20% of days: higher gross return, higher turnover
    be = economic.breakeven_cost_bps(w, w_bh, y)
    assert np.isfinite(be) and be > 0
    g = lambda ww, c: ww * np.expm1(y) - np.abs(np.diff(np.r_[0.0, ww])) * c / 1e4
    assert economic.ann_return(g(w, be)) - economic.ann_return(g(w_bh, be)) == pytest.approx(0.0, abs=1e-8)
    assert np.isnan(economic.breakeven_cost_bps(w_bh, w, y))  # lower gross than B&H -> undetermined
    assert np.isnan(economic.breakeven_cost_bps(w_bh, w_bh, y))  # turnover not above B&H


# ---------------------------------------------------------------------------------------- significance
def _ls(n=420, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2015-01-05", periods=n, name="date")
    base = rng.standard_normal(n) * 0.3
    ar = lambda s: np.convolve(rng.standard_normal(n + 20) * s, np.ones(8) / 8, mode="same")[10 : n + 10]  # autocorrelated
    cols = {"BOCPD-t": base}
    for k, (name, mu) in enumerate(zip(("STATIC-t", "BOCPD-N", "EWMA-t", "GARCH-t"), (0.08, -0.04, 0.02, -0.12))):
        cols[name] = base - mu - ar(0.5)
    cols["BOCPD-t"][[3, 17, 61, 99, 150]] += 6.0  # five outliers for the drop-5 variant
    return pd.DataFrame(cols, index=idx)


def _holm(p):
    p = np.asarray(p)
    order = np.argsort(p)
    out, run = np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(p) - rank) * p[i])
        out[i] = min(1.0, run)
    return out


def test_d_table_golden_sign_holm_drop5_lag():
    ls = _ls()
    tab = significance.d_table(ls)
    assert list(tab.test) == ["D1", "D2", "D3", "D4"] and list(tab.vs) == ["STATIC-t", "BOCPD-N", "EWMA-t", "GARCH-t"]
    for _, row in tab.iterrows():
        d = (ls["BOCPD-t"] - ls[row.vs]).to_numpy()  # positive favours BOCPD-t
        a, b = stats_tests.dm_test(d, lag=7, h=2), stats_tests.dm_test(d, lag=21, h=2)
        assert row.mean_diff == pytest.approx(d.mean()) and row["T"] == len(d)
        assert row.stat == pytest.approx(a["stat"]) and row.p == pytest.approx(a["p"])
        assert row.p_lag21 == pytest.approx(b["p"]) and abs(a["p"] - b["p"]) > 1e-6  # the two lags really differ
        keep = np.delete(d, np.argsort(-np.abs(d))[:5])
        assert row.mean_diff_drop5 == pytest.approx(keep.mean())
        assert row.p_drop5 == pytest.approx(stats_tests.dm_test(keep, lag=7, h=2)["p"])
        assert row.boot_lo < row.mean_diff < row.boot_hi or row.p_boot < 0.05
    np.testing.assert_allclose(tab.p_holm, _holm(tab.p.to_numpy()), atol=1e-12)
    assert tab.mean_diff.iloc[0] > 0 > tab.mean_diff.iloc[3]  # D1: BOCPD-t better than STATIC-t; D4: worse than GARCH-t


def test_bootstrap_p_is_never_zero_and_uses_plus_one_rule():
    d = np.random.default_rng(0).standard_normal(300) * 0.1 + 1.0  # overwhelming effect: no bootstrap draw reaches |mean|
    out = significance.bootstrap_mean_test(d, B=500, block=10)
    assert out["p_boot"] == pytest.approx(1 / 501)
    z = np.random.default_rng(1).standard_normal(300)
    pz = significance.bootstrap_mean_test(z, B=500, block=10)["p_boot"]
    assert 1 / 501 <= pz <= 1.0 and (pz * 501) == pytest.approx(round(pz * 501))  # (1 + k) / (B + 1)


def test_stationary_bootstrap_sanity():
    rng = np.random.default_rng(0)
    idx = significance.stationary_bootstrap_indices(2000, 400, 21.0, rng)
    assert idx.min() >= 0 and idx.max() < 2000
    breaks = (np.diff(idx, axis=1) % 2000 != 1).mean()
    assert breaks == pytest.approx(1 / 21, rel=0.1)
    d = np.random.default_rng(1).standard_normal(1500) + 0.3
    out = significance.bootstrap_mean_test(d, B=2000, block=10)
    se = 1 / np.sqrt(1500)
    assert out["lo"] < 0.3 < out["hi"] or abs(out["mean"] - 0.3) > 2 * se
    assert (out["hi"] - out["lo"]) == pytest.approx(2 * 1.96 * se, rel=0.2)
    assert out["p_boot"] < 0.01


def test_scores_from_frame_and_extra_tables_golden():
    ls = _ls(n=300, seed=1)
    rng = np.random.default_rng(5)
    rows = []
    for m in ls.columns:
        rows.append(pd.DataFrame({"date": ls.index, "model": m, "logscore": ls[m].to_numpy(), "var": rng.uniform(1e-4, 4e-4, len(ls)),
                                  "proxy_next": rng.uniform(5e-5, 5e-4, len(ls))}))
    f = pd.concat(rows, ignore_index=True)
    ls2, ql = significance.scores_from_frame(f)
    pd.testing.assert_frame_equal(ls2[ls.columns], ls, check_names=False, check_freq=False)
    x = f[f.model == "EWMA-t"].set_index("date")
    ratio = (x.proxy_next / x["var"]).to_numpy()
    np.testing.assert_allclose(ql["EWMA-t"].to_numpy(), ratio - np.log(ratio) - 1.0, atol=1e-12)
    ex = significance.extra_tables(ls2, ql)
    yearly = ex["yearly"]
    for o in ("STATIC-t", "GARCH-t"):
        exp = (ls["BOCPD-t"] - ls[o]).groupby(ls.index.year).mean()
        np.testing.assert_allclose(yearly[o].to_numpy(), exp.to_numpy(), atol=1e-12)
    q = ex["qlike"].set_index("vs")
    dq = (ql["GARCH-t"] - ql["BOCPD-t"]).dropna().to_numpy()  # positive: BOCPD-t has the lower loss
    assert q.loc["GARCH-t", "mean_qlike_diff(other-main)"] == pytest.approx(dq.mean())
    assert q.loc["GARCH-t", "p_descriptive"] == pytest.approx(stats_tests.dm_test(dq, lag=7, h=2)["p"])
    a = ex["all_models"].set_index("vs")
    assert a.loc["EWMA-t", "mean_logscore_diff(main-other)"] == pytest.approx((ls["BOCPD-t"] - ls["EWMA-t"]).mean())


def test_m1_table_matching_and_gap_check(monkeypatch):
    ls = _ls(n=200, seed=2)
    rng = np.random.default_rng(6)
    y_next = pd.Series(rng.standard_normal(200) * 0.01, index=ls.index)
    mk = lambda name, mean: pd.DataFrame({"date": ls.index, "outcome_end": ls.index + pd.Timedelta(days=2), "model": name,
                                          "logscore": rng.standard_normal(200) * 0.2 + mean, "y_next": y_next.to_numpy()})
    vna = pd.concat([mk("EWMA(0.94)", 3.0), mk("BEST-X", 3.5), mk("OTHER", 1.0)], ignore_index=True)
    monkeypatch.setattr(data_vnc, "load_vn_a_forecasts", lambda: vna)
    t = significance.m1_table(ls, y_next)
    assert list(t.label) == ["EWMA", "BEST"] and list(t.vn_a_model) == ["EWMA(0.94)", "BEST-X"]
    g = vna[vna.model == "BEST-X"].set_index("date")["logscore"]
    d = (ls["BOCPD-t"] - g.loc[ls.index]).to_numpy()
    assert t.loc[1, "mean_diff(BOCPD-t - VN-A)"] == pytest.approx(d.mean()) and t.loc[1, "n_matched"] == 200
    with pytest.raises(ValueError, match="y_next mismatch"):
        significance.m1_table(ls, y_next + 1e-6)
