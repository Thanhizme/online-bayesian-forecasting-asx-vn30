"""VN-C HMM / jump model / baselines / bootstrap / units tests (PLAN section 3 e, f). Synthetic data only."""

import itertools

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from core import backtest
from vietnam.method2_bocpd_vs_jump import baselines, economic, hmm, jump, significance, signals


# ---------- HMM ----------
def _hmm_enum(y, A, s2):
    pi0 = hmm._stationary(A)
    T = len(y)
    em = np.exp(-0.5 * (np.log(2 * np.pi * s2)[None, :] + y[:, None] ** 2 / s2[None, :]))
    joint_last = np.zeros(2)
    total = 0.0
    for path in itertools.product([0, 1], repeat=T):
        p = pi0[path[0]] * em[0, path[0]]
        for t in range(1, T):
            p *= A[path[t - 1], path[t]] * em[t, path[t]]
        total += p
        joint_last[path[-1]] += p
    return joint_last / total, np.log(total)


def test_e_hmm_filter_matches_path_enumeration():
    rng = np.random.default_rng(0)
    y = rng.standard_normal(9) * np.array([0.5] * 4 + [2.0] * 5)
    A = np.array([[0.9, 0.1], [0.3, 0.7]])
    s2 = np.array([0.4, 3.0])
    alpha, ll = hmm.filter_probs(y, A, s2)
    p_last, ll_enum = _hmm_enum(y, A, s2)
    np.testing.assert_allclose(alpha[-1], p_last, atol=1e-12)
    assert ll == pytest.approx(ll_enum, abs=1e-10)


def test_hmm_em_improves_likelihood_and_orders_states():
    rng = np.random.default_rng(1)
    reg = (np.arange(900) // 150) % 2
    y = rng.standard_normal(900) * np.where(reg == 1, 2.0, 0.6)
    A, s2, ll = hmm.fit_hmm(y, n_init=3)
    assert s2[0] < s2[1]
    a0, ll0 = hmm.filter_probs(y, np.array([[0.9, 0.1], [0.1, 0.9]]), np.array([y.var() * 0.5, y.var() * 2]))
    assert ll >= ll0 - 1e-9
    assert s2[0] == pytest.approx(0.36, rel=0.25) and s2[1] == pytest.approx(4.0, rel=0.25)


# ---------- jump model ----------
def _brute(loss, lam):
    T, K = loss.shape
    best, arg = np.inf, None
    for path in itertools.product(range(K), repeat=T):
        v = sum(loss[t, path[t]] for t in range(T)) + lam * sum(path[t] != path[t - 1] for t in range(1, T))
        if v < best - 1e-12:
            best, arg = v, path
    return np.array(arg), best


@pytest.mark.parametrize("K", [2, 3])
@pytest.mark.parametrize("lam", [0.0, 0.7, 3.0, 50.0])
def test_f_dp_equals_brute_force(K, lam):
    rng = np.random.default_rng(5 + K)
    loss = rng.random((8, K)) * 4
    path, val = jump.dp_path(loss, lam)
    bpath, bval = _brute(loss, lam)
    assert val == pytest.approx(bval, abs=1e-10)
    np.testing.assert_array_equal(path, bpath)


def test_f_lambda_zero_is_kmeans_with_same_inits():
    rng = np.random.default_rng(7)
    X = np.vstack([rng.normal(0, 1, (120, 2)), rng.normal(3, 1, (80, 2))])
    X = X[rng.permutation(len(X))]
    init = jump.kmeanspp(X, 2, np.random.default_rng(3))
    cent, labels, _ = jump.fit_from_init(X, 0.0, init)
    c = init.copy()  # reference Lloyd's algorithm
    for _ in range(100):
        lab = ((X[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        new = np.array([X[lab == k].mean(0) if (lab == k).any() else c[k] for k in range(2)])
        if np.allclose(new, c):
            break
        c = new
    lab = ((X[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
    np.testing.assert_allclose(cent, c, atol=1e-10)
    np.testing.assert_array_equal(labels, lab)


def test_jm_fit_objective_includes_half_factor_and_jumps():
    X = np.array([[0.0], [0.1], [5.0], [5.1], [0.0]])
    cent, lab, obj = jump.fit_from_init(X, 1.5, np.array([[0.0], [5.0]]))
    loss = 0.5 * ((X[:, 0] - cent[lab, 0]) ** 2).sum() + 1.5 * (np.diff(lab) != 0).sum()
    assert obj == pytest.approx(loss)


def test_online_labels_equal_offline_dp_last_state():
    rng = np.random.default_rng(2)
    Xs = rng.standard_normal((60, 3))
    cent = np.array([[-1.0, 0, 0], [1.0, 0, 0]])
    lab = jump.online_labels(Xs, cent, 4.0, 20, 59, window=15, lo=0)
    for t in (20, 33, 59):
        loss = jump._loss(Xs[max(0, t - 14) : t + 1], cent)
        path, _ = jump.dp_path(loss, 4.0)
        assert lab[t - 20] == path[-1]


def test_ewm_matches_pandas_and_features_shapes():
    y = np.random.default_rng(0).standard_normal(300)
    np.testing.assert_allclose(jump.ewm(y, 10), pd.Series(y).ewm(halflife=10, adjust=False).mean().to_numpy(), atol=1e-12)
    assert jump.sortino_features(y).shape == (300, 3) and jump.vol_feature(y).shape == (300, 1)


def test_cv_select_rules_ties_and_all_neg_inf():
    T = 700
    y = np.random.default_rng(1).standard_normal(T)
    flat = np.ones(T)  # identical paths -> tie -> larger lambda
    paths = {5.0: flat, 15.0: flat, 35.0: flat}
    assert jump.cv_select(paths, y, 650) == 35.0
    cash = {5.0: np.zeros(T), 15.0: np.zeros(T)}  # zero sd -> Sharpe NaN -> -inf for all -> 50
    assert jump.cv_select(cash, y, 650) == jump.LAM_FIX
    # only returns known at t (decision s <= t-2) are used: change y after t, same choice
    y2 = y.copy()
    y2[651:] += 100
    rng = np.random.default_rng(4)
    pth = {5.0: (rng.random(T) > 0.5).astype(float), 15.0: (rng.random(T) > 0.3).astype(float)}
    assert jump.cv_select(pth, y, 650) == jump.cv_select(pth, y2, 650)


def test_net_sharpe_matches_core_backtest():
    rng = np.random.default_rng(0)
    y = rng.standard_normal(400)
    w = (rng.random(400) > 0.4).astype(float)
    pnl = backtest.run(None, y / 100.0, backtest.BacktestConfig(0.01, cost_bps_side=27.5), w=w)
    r = pnl["ret"].to_numpy()
    assert jump.net_sharpe(w, y, 27.5) == pytest.approx(r.mean() / r.std(ddof=1) * np.sqrt(252))


# ---------- baselines ----------
def test_ewma_recursion_and_units():
    y = np.random.default_rng(0).standard_normal(60) * 1.5
    F = baselines.ewma_var(y)
    assert np.isnan(F[20]) and F[21] == pytest.approx((y[:22] ** 2).mean())
    h = F[21]
    for t in range(22, 60):
        h = 0.94 * h + 0.06 * y[t] ** 2
        assert F[t] == pytest.approx(h)


def test_units_percent_to_log_return():
    y_pct, var_pct2 = 0.8, 1.7
    pct = baselines.logpdf_normal(np.array([y_pct]), np.array([var_pct2]))[0] + np.log(100.0)
    ref = stats.norm.logpdf(y_pct / 100.0, scale=np.sqrt(var_pct2 / 1e4))
    assert pct == pytest.approx(ref)
    t_pct = baselines.logpdf_t_var(np.array([y_pct]), np.array([var_pct2]), 5.0)[0] + np.log(100.0)
    sc = np.sqrt(var_pct2 / 1e4 * 3 / 5)
    assert t_pct == pytest.approx(stats.t.logpdf(y_pct / 100.0, df=5, scale=sc))
    # the t density has variance `var`: numerical check of the scale convention
    grid = np.linspace(-400, 400, 800001)
    dens = np.exp(baselines.logpdf_t_var(grid, np.full_like(grid, 2.0), 5.0))
    assert np.trapezoid(grid**2 * dens, grid) == pytest.approx(2.0, rel=2e-3)


def test_garch_runs_and_gives_sane_forecasts():
    rng = np.random.default_rng(3)
    y = rng.standard_t(6, 420) * 1.0
    g = baselines.garch_run(y, min_obs=250, refit=21)
    v = g["var2"]
    assert np.isnan(v[:249]).all() and np.isfinite(v[249:]).all() and (v[249:] > 0).all()
    assert np.nanmean(v) == pytest.approx(y.var() * 1.0, rel=0.5)
    assert (g["nu"][249:] > 2).all()


# ---------- bootstrap and economics ----------
def test_stationary_bootstrap_sanity():
    rng = np.random.default_rng(0)
    idx = significance.stationary_bootstrap_indices(2000, 400, 21.0, rng)
    assert idx.min() >= 0 and idx.max() < 2000
    breaks = (np.diff(idx, axis=1) % 2000 != 1).mean()  # new block start <=> not previous+1 (rarely coincides)
    assert breaks == pytest.approx(1 / 21, rel=0.1)
    d = np.random.default_rng(1).standard_normal(1500) + 0.3
    out = significance.bootstrap_mean_test(d, B=2000, block=10)
    se = 1 / np.sqrt(1500)
    assert out["lo"] < 0.3 < out["hi"] or abs(out["mean"] - 0.3) > 2 * se
    assert (out["hi"] - out["lo"]) == pytest.approx(2 * 1.96 * se, rel=0.2)
    assert out["p_boot"] < 0.01


def test_sharpe_diff_bootstrap_ci_contains_estimate():
    rng = np.random.default_rng(2)
    ra, rb = rng.standard_normal(800) * 0.01 + 0.0004, rng.standard_normal(800) * 0.01
    out = economic.sharpe_diff_bootstrap(ra, rb, 21, B=1000)
    assert out["lo"] < out["diff"] < out["hi"]


def test_breakeven_cost_rule():
    rng = np.random.default_rng(0)
    y = rng.standard_normal(1500) * 0.01 - 0.0001
    w_bh = np.ones(1500)
    # a strategy that avoids the worst 20% of days has higher gross return and higher turnover than B&H
    w = (y > np.quantile(y, 0.2)).astype(float)
    be = economic.breakeven_cost_bps(w, w_bh, y)
    if np.isfinite(be):
        g = lambda ww, c: ww * np.expm1(y) - np.abs(np.diff(np.r_[0.0, ww])) * c / 1e4
        diff = economic.ann_return(g(w, be)) - economic.ann_return(g(w_bh, be))
        assert diff == pytest.approx(0.0, abs=1e-8)
    assert np.isnan(economic.breakeven_cost_bps(w_bh, w, y))  # lower gross than B&H -> undetermined
    assert np.isnan(economic.breakeven_cost_bps(w_bh, w_bh, y))  # turnover not above B&H


# ---------- signal helpers ----------
def test_lag_and_month_starts_and_hmm_signal():
    w = np.array([1.0, 0.0, 1.0, 1.0])
    np.testing.assert_array_equal(signals.lag_weights(w, 2), [0, 0, 1, 0])
    np.testing.assert_array_equal(signals.lag_weights(w, 0), w)
    d = pd.DatetimeIndex(["2017-01-03", "2017-01-04", "2017-02-01", "2017-02-02", "2017-03-01"])
    assert signals.month_start_days(d, 0) == [0, 2, 4]
    ws = signals.hmm_signal(np.array([0.0, 1.0, 1.0, 0.0, 0.0]), 2)
    np.testing.assert_array_equal(ws, [1, 1, 0, 1, 1])
