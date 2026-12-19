"""VN-C round-1: golden tests of HMM / GARCH / jump model / lambda-CV against independent implementations
(pure-python loops, pandas, arch, scipy). Synthetic data only."""

import inspect
import itertools

import numpy as np
import pandas as pd
import pytest
from scipy.optimize import minimize

from vietnam.method2_bocpd_vs_jump import baselines, hmm, jump


# ---------- HMM ----------
def _fwd(y, A, s2):
    """Independent scaled forward filter (pure python). Returns alpha (T x 2) and the log-likelihood."""
    A = np.asarray(A, float)
    pi0 = np.array([A[1, 0], A[0, 1]]) / (A[0, 1] + A[1, 0])
    alpha, ll, prev = [], 0.0, None
    for v in y:
        em = np.exp(-0.5 * v * v / s2) / np.sqrt(2 * np.pi * s2)
        a = (pi0 if prev is None else prev @ A) * em
        z = a.sum()
        ll += np.log(z)
        prev = a / z
        alpha.append(prev)
    return np.array(alpha), ll


def _asym_series(T=330, seed=2):
    rng = np.random.default_rng(seed)
    reg = np.zeros(T, int)
    for lo, hi in ((90, 120), (210, 230), (280, 300)):  # long calm spells, short turbulent ones
        reg[lo:hi] = 1
    return rng.standard_normal(T) * np.where(reg == 1, 2.2, 0.6)


def test_hmm_run_matches_independent_filter_with_asymmetric_transition_matrix():
    y = _asym_series()
    T = len(y)
    res = hmm.hmm_run(y, min_obs=200, refit=21, n_init=2)
    fits = res["fits"]
    assert [f[0] for f in fits] == list(range(199, T, 21))  # schedule anchored at min_obs-1
    assert np.isnan(res["p_high"][:199]).all() and np.isfinite(res["p_high"][199:]).all()
    assert max(abs(f[1][0, 1] - f[1][1, 0]) for f in fits) > 5e-3  # A is genuinely asymmetric
    for r, A, s2, ll in fits:
        b = min(r + 21, T) - 1
        _, ll_ind = _fwd(y[: r + 1], A, s2)
        assert ll == pytest.approx(ll_ind, abs=1e-8)  # stored loglik is the loglik of the fit window
        alpha, _ = _fwd(y[: b + 1], A, s2)
        for t in range(r, b + 1):
            assert res["p_high"][t] == pytest.approx(alpha[t, 1], abs=1e-12)
            w2 = alpha[t] @ A @ A  # row vector times P^2 (not P^2 times column, not P^1)
            np.testing.assert_allclose(res["w2"][t], w2, atol=1e-12)
            np.testing.assert_allclose(res["s2"][t], s2)
            assert res["var2"][t] == pytest.approx(w2 @ s2, rel=1e-12)
        assert s2[0] < s2[1]  # state 1 = high variance
    ls = hmm.hmm_logscore2(res, y)  # density: log sum_k w2[t,k] N(y_{t+2}; 0, s2[t,k])
    assert len(ls) == T - 2
    for t in (199, 230, 300):
        w2, s2 = res["w2"][t], res["s2"][t]
        dens = (w2 * np.exp(-0.5 * y[t + 2] ** 2 / s2) / np.sqrt(2 * np.pi * s2)).sum()
        assert ls[t] == pytest.approx(np.log(dens), abs=1e-10)


def _baum_welch_step(y, A, s2, floor):
    """One EM step in pure python (scaled forward/backward); initial law = stationary law of A, not re-estimated."""
    T = len(y)
    pi0 = np.array([A[1, 0], A[0, 1]]) / (A[0, 1] + A[1, 0])
    B = np.exp(-0.5 * y[:, None] ** 2 / s2) / np.sqrt(2 * np.pi * s2)
    al, c = np.zeros((T, 2)), np.zeros(T)
    for t in range(T):
        a = (pi0 if t == 0 else al[t - 1] @ A) * B[t]
        c[t] = a.sum()
        al[t] = a / c[t]
    be = np.ones((T, 2))
    for t in range(T - 2, -1, -1):
        be[t] = (A @ (B[t + 1] * be[t + 1])) / c[t + 1]
    gam = al * be
    xi = sum(np.outer(al[t], B[t + 1] * be[t + 1]) * A / c[t + 1] for t in range(T - 1))
    return xi / xi.sum(axis=1, keepdims=True), np.maximum((gam * y[:, None] ** 2).sum(0) / gam.sum(0), floor)


def test_hmm_em_steps_match_an_independent_baum_welch():
    """_em after k iterations equals k pure-python Baum-Welch steps (while the likelihood is still increasing)."""
    rng = np.random.default_rng(1)
    reg = (np.arange(500) // 100) % 2
    y = rng.standard_normal(500) * np.where(reg == 1, 2.0, 0.6)
    v = y.var()
    A, s2 = np.array([[0.7, 0.3], [0.4, 0.6]]), np.array([0.6 * v, 1.5 * v])  # asymmetric, poor start
    lls = [_fwd(y, A, s2)[1]]
    Ar, s2r = A.copy(), s2.copy()
    for k in (1, 2, 3, 4):
        Ar, s2r = _baum_welch_step(y, Ar, s2r, 1e-3 * v)
        lls.append(_fwd(y, Ar, s2r)[1])
        assert lls[-1] > lls[-2]  # set-up check: still in the monotone phase
        A_k, s2_k, ll_k = hmm._em(y, A, s2, 1e-3 * v, k, 1e-12)
        np.testing.assert_allclose(A_k, Ar, atol=1e-10)
        np.testing.assert_allclose(s2_k, s2r, rtol=1e-10)
        assert ll_k == pytest.approx(lls[-1], abs=1e-8)


def test_hmm_em_floor_binds_in_the_m_step():
    y = np.r_[np.random.default_rng(2).standard_normal(200) * 2.0, np.zeros(100)]
    v = y.var()
    A, s2, _ = hmm._em(y, np.array([[0.9, 0.1], [0.1, 0.9]]), np.array([0.5 * v, 2 * v]), 0.4 * v, 200, 1e-12)
    assert s2.min() >= 0.4 * v - 1e-12 and s2.min() == pytest.approx(0.4 * v, rel=1e-6)


def test_hmm_em_keeps_the_best_iterate():
    """Started at the numerical maximum of the likelihood WITH stationary initial law, one EM step moves to a slightly
    worse point (the M-step ignores pi0); the returned parameters must be the better starting point."""
    rng = np.random.default_rng(1)
    reg = (np.arange(900) // 150) % 2
    y = rng.standard_normal(900) * np.where(reg == 1, 2.0, 0.6)

    def nll(th):
        p00, p11 = 1 / (1 + np.exp(-th[0])), 1 / (1 + np.exp(-th[1]))
        Am = np.array([[p00, 1 - p00], [1 - p11, p11]])
        return -hmm.filter_probs(y, Am, np.exp(th[2:]))[1]

    r = minimize(nll, np.r_[4.0, 4.0, np.log(0.4), np.log(4.0)], method="Nelder-Mead",
                 options=dict(xatol=1e-10, fatol=1e-12, maxiter=8000))
    p00, p11 = 1 / (1 + np.exp(-r.x[0])), 1 / (1 + np.exp(-r.x[1]))
    A0, s0 = np.array([[p00, 1 - p00], [1 - p11, p11]]), np.exp(r.x[2:])
    ll0 = -r.fun
    A, s2, ll = hmm._em(y, A0, s0, 1e-3 * y.var(), 50, 1e-9)
    assert ll >= ll0 - 1e-9  # never worse than the start
    assert ll == pytest.approx(hmm.filter_probs(y, A, s2)[1], abs=1e-8)  # reported loglik belongs to returned params
    lls = [hmm._em(y, A0, s0, 1e-3 * y.var(), k, 1e-9)[2] for k in (1, 2, 5, 20)]
    assert all(b >= a - 1e-12 for a, b in zip(lls, lls[1:]))


def test_hmm_floor_is_respected_and_fit_orders_states():
    y = np.random.default_rng(0).standard_normal(300) * 0.01
    _, s2, _ = hmm.fit_hmm(y, n_init=2)
    assert (s2 >= 1e-3 * y.var() - 1e-18).all() and s2[0] <= s2[1]
    y2 = np.r_[np.random.default_rng(1).standard_normal(300) * 3, np.zeros(300) + 1e-9]  # forces a variance collapse
    _, s2b, _ = hmm.fit_hmm(y2, n_init=2)
    assert (s2b >= 1e-3 * y2.var() * (1 - 1e-12)).all()


# ---------- GARCH ----------
def test_garch_variance_path_matches_arch_two_step_forecast():
    from arch import arch_model

    y = np.random.default_rng(3).standard_t(6, 330) * 1.2
    g = baselines.garch_run(y, min_obs=200, refit=21)
    assert g["n_fail"] == 0 and len(g["fits"]) == len(range(199, 330, 21)) and (g["nu"][199:] > 2).all()
    for f in g["fits"][:3]:
        r = f["r"]
        res = arch_model(y[: r + 1], mean="Zero", vol="GARCH", p=1, q=1, dist="t", rescale=False).fit(disp="off", show_warning=False)
        assert f["omega"] == pytest.approx(res.params["omega"]) and f["nu"] == pytest.approx(res.params["nu"])
        par = [f["omega"], f["alpha"], f["beta"], f["nu"]]
        for t in (r, r + 1, r + 7, r + 20):  # refit day and days in between: same parameters, new data
            if t >= len(y):
                continue
            fixed = arch_model(y[: t + 1], mean="Zero", vol="GARCH", p=1, q=1, dist="t", rescale=False).fix(par)
            h2 = fixed.forecast(horizon=2, reindex=False).variance.to_numpy()[-1, 1]
            assert g["var2"][t] == pytest.approx(h2, rel=1e-8)
            assert g["nu"][t] == pytest.approx(f["nu"])


def test_garch_t5_is_a_true_refit_with_nu_fixed_at_five():
    from arch import arch_model

    y = np.random.default_rng(4).standard_t(9, 330) * 0.9
    g5 = baselines.garch_run(y, min_obs=250, refit=21, nu_fixed=5.0)
    gt = baselines.garch_run(y, min_obs=250, refit=21)
    assert (np.abs(g5["nu"][249:] - 5.0) < 1e-5).all() and g5["n_fail"] == 0 and "n_nonconv" in g5
    f5, ft = g5["fits"][0], gt["fits"][0]
    assert abs(ft["nu"] - 5.0) > 0.5  # the free fit really prefers another nu on this series
    assert (f5["omega"], f5["alpha"], f5["beta"]) != pytest.approx((ft["omega"], ft["alpha"], ft["beta"]), rel=1e-3)
    am = arch_model(y[:250], mean="Zero", vol="GARCH", p=1, q=1, dist="t", rescale=False)
    ll = lambda om, al, be: am.fix([om, al, be, 5.0]).loglikelihood
    best = ll(f5["omega"], f5["alpha"], f5["beta"])
    assert best > ll(ft["omega"], ft["alpha"], ft["beta"]) + 1e-3  # better than re-using the free-nu parameters at nu = 5
    for k, scale in itertools.product(range(3), (0.97, 1.03)):  # local optimum in (omega, alpha, beta)
        p = [f5["omega"], f5["alpha"], f5["beta"]]
        p[k] *= scale
        if p[1] + p[2] < 1:
            assert best >= ll(*p) - 1e-6
    r = f5["r"]  # the variance path is the recursion of THIS fit
    fixed = arch_model(y[: r + 1], mean="Zero", vol="GARCH", p=1, q=1, dist="t", rescale=False).fix(
        [f5["omega"], f5["alpha"], f5["beta"], 5.0])
    assert g5["var2"][r] == pytest.approx(fixed.forecast(horizon=2, reindex=False).variance.to_numpy()[-1, 1], rel=1e-8)
    assert not np.allclose(g5["var2"][249:], gt["var2"][249:], rtol=1e-6)


# ---------- jump model: features, schedule, window, labels, bear state ----------
def _regime_y(T=420, seed=6):
    rng = np.random.default_rng(seed)
    reg = ((np.arange(T) // 70) % 3 == 2).astype(int)
    return rng.standard_normal(T) * np.where(reg == 1, 1.8, 0.6) + np.where(reg == 1, -0.25, 0.08)


def test_features_match_pandas_definitions():
    y = np.random.default_rng(1).standard_normal(250) * 1.3 + 0.1
    ew = lambda x, hl: pd.Series(x).ewm(halflife=hl, adjust=False).mean().to_numpy()
    neg2 = np.minimum(y, 0.0) ** 2  # DOWNSIDE deviation
    exp = [np.sqrt(ew(neg2, 10))] + [ew(y, hl) / np.maximum(np.sqrt(ew(neg2, hl)), 1e-8) for hl in (20, 60)]
    np.testing.assert_allclose(jump.sortino_features(y), np.column_stack(exp), atol=1e-11)
    np.testing.assert_allclose(jump.vol_feature(y)[:, 0], np.log(np.sqrt(ew(y**2, 10))), atol=1e-11)
    assert not np.allclose(jump.sortino_features(y)[:, 0], np.sqrt(ew(np.maximum(y, 0.0) ** 2, 10)))


def test_plan_constants_of_the_jump_model():
    assert (jump.BURN, jump.FIT_MAX, jump.FIT_MIN, jump.REFIT) == (120, 1000, 500, 126)
    assert jump.LAMBDAS == (5.0, 15.0, 35.0, 70.0, 150.0) and jump.LAM_FIX == 50.0 and jump.N_INIT == 10
    p = inspect.signature(jump.cv_select).parameters
    assert p["n_val"].default == 500 and p["cost_side_bps"].default == 27.5
    assert inspect.signature(jump.jm_cv).parameters["n_val"].default == 500


def _online_ref(Xs, cent, lam, t, W, lo):
    """Independent pure-python online DP label at day t over rows max(lo, t-W+1)..t (ties -> lowest state)."""
    s0 = max(lo, t - W + 1)
    V = None
    for u in range(s0, t + 1):
        loss = 0.5 * ((Xs[u][None, :] - cent) ** 2).sum(axis=1)
        V = loss if V is None else np.minimum(V, V.min() + lam) + loss
    return int(np.argmin(V))


@pytest.mark.parametrize("rule,feat", [("mean", jump.sortino_features), ("feat0", jump.vol_feature)])
def test_jm_path_schedule_window_standardisation_bear_and_online_labels(rule, feat):
    y = _regime_y()
    X = feat(y)
    valid0, fit_min, fit_max, step, lam = 25, 90, 130, 55, 4.0
    out = jump.jm_path(y, X, lam, rule, valid0=valid0, step=step, n_init=2, fit_min=fit_min, fit_max=fit_max)
    w, fits = out["w"], out["fits"]
    first = valid0 + fit_min - 1
    assert [f["r"] for f in fits] == list(range(first, len(y), step))
    assert np.isnan(w[:first]).all() and np.isfinite(w[first:]).all()
    saw_expanding = saw_rolling = False
    for i, f in enumerate(fits):
        r = f["r"]
        a = max(valid0, r - fit_max + 1)
        saw_expanding |= a == valid0
        saw_rolling |= a > valid0
        Xw = X[a : r + 1]
        mu, sd = Xw.mean(axis=0), Xw.std(axis=0)
        np.testing.assert_allclose(f["mu"], mu, atol=1e-12)
        np.testing.assert_allclose(f["sd"], sd, atol=1e-12)
        cent, labels, _ = jump.jm_fit((Xw - mu) / sd, lam, n_init=2)
        np.testing.assert_allclose(f["cent"], cent, atol=1e-12)
        if len(np.unique(labels)) < 2:
            bear = -1
        elif rule == "mean":
            bear = int(np.argmin([y[a : r + 1][labels == k].mean() for k in range(2)]))
        else:
            bear = int(np.argmax(cent[:, 0]))
        assert f["bear"] == bear
        nxt = fits[i + 1]["r"] if i + 1 < len(fits) else len(y)
        Xs = (X - mu) / sd  # standardised with the FIT-WINDOW moments, kept until the next refit
        for t in (r, r + 1, (r + nxt) // 2, nxt - 1):
            lab = _online_ref(Xs, cent, lam, t, fit_max, valid0)
            assert w[t] == (1.0 if bear < 0 or lab != bear else 0.0), (rule, r, t)
    assert saw_expanding and saw_rolling


def test_jm_single_state_fit_means_always_long_and_bear_rules():
    y = _regime_y()
    X = jump.sortino_features(y)
    out = jump.jm_path(y, X, 1e7, "mean", valid0=25, step=60, n_init=2, fit_min=90, fit_max=200)
    assert all(f["n_states"] == 1 and f["bear"] == -1 for f in out["fits"])
    assert (out["w"][114:] == 1.0).all()
    c = np.array([[0.2, 1.0], [1.5, -1.0]])
    lab = np.array([0, 0, 1, 1, 1])
    yw = np.array([1.0, 1.0, -1.0, -2.0, -3.0])
    assert jump.bear_state(c, lab, yw, "mean") == 1 and jump.bear_state(c, lab, -yw, "mean") == 0
    assert jump.bear_state(c, lab, yw, "feat0") == 1 and jump.bear_state(c[::-1], lab, yw, "feat0") == 0
    assert jump.bear_state(c, np.zeros(5, int), yw, "mean") == -1


def test_cluster_diagnosis_by_hand():
    y = np.array([1.0, 3.0, -2.0, -4.0, -6.0])
    d = jump.cluster_diagnosis(y, np.array([0, 0, 1, 1, 1]), 1)
    assert d["share_bear"] == pytest.approx(0.6) and d["mean_bear"] == pytest.approx(-4.0) and d["mean_other"] == pytest.approx(2.0)
    assert d["sd_bear"] == pytest.approx(2.0) and d["sd_other"] == pytest.approx(np.sqrt(2.0))
    assert d["sd_ratio"] == pytest.approx(2.0 / np.sqrt(2.0))
    one = jump.cluster_diagnosis(y, np.zeros(5, int), -1)
    assert one["share_bear"] == 0.0 and np.isnan(one["sd_ratio"]) and one["mean_other"] == pytest.approx(y.mean())


def test_online_lambda_matters():
    """lambda in the online DP: a large penalty keeps the label sticky, a small one follows the data."""
    Xs = np.r_[np.zeros(30), np.full(3, 2.0)][:, None]
    cent = np.array([[0.0], [2.0]])
    assert jump.online_labels(Xs, cent, 0.5, 32, 32)[0] == 1
    assert jump.online_labels(Xs, cent, 50.0, 32, 32)[0] == 0
    assert _online_ref(Xs, cent, 0.5, 32, 1000, 0) == 1 and _online_ref(Xs, cent, 50.0, 32, 1000, 0) == 0


def test_refit_days_schedule():
    assert jump.refit_days(1000, 619) == [619, 745, 871, 997]
    assert jump.refit_days(10, 3, 4) == [3, 7]


# ---------- CV of lambda ----------
def _background(T=700, seed=0):
    return np.random.default_rng(seed).standard_normal(T) * 0.5 + 0.02


def _paths_avoiding(crash_day, T):
    """lambda 5 is cash exactly on the decision whose return is y[crash_day]; lambda 15 is always long.
    Both stay long otherwise, so they tie unless the crash is inside the validation window (tie -> larger lambda)."""
    long_ = np.ones(T)
    avoid = long_.copy()
    avoid[crash_day - 2] = 0.0
    return {5.0: avoid, 15.0: long_}


@pytest.mark.parametrize("offset,expected", [(-1, 5.0), (0, 5.0), (1, 15.0), (2, 15.0)])
def test_cv_window_upper_edge_with_planted_crash(offset, expected):
    """At decision day t the last known decision is t-2 (it earns y_t). A crash at y_t is visible, one at y_{t+1} is not."""
    t = 600
    y = _background()
    y[t + offset] = -25.0
    assert jump.cv_select(_paths_avoiding(t + offset, len(y)), y, t, n_val=100) == expected


@pytest.mark.parametrize("n_val,expected", [(100, 5.0), (99, 15.0)])
def test_cv_window_lower_edge_and_length_with_planted_crash(n_val, expected):
    """Decisions s_lo..s_hi = t-2 (n_val of them). The crash is earned by the OLDEST decision of the 100-window."""
    t = 600
    y = _background()
    crash_day = (t - 2) - 100 + 1 + 2
    y[crash_day] = -25.0
    assert jump.cv_select(_paths_avoiding(crash_day, len(y)), y, t, n_val=n_val) == expected
    y2 = _background()
    y2[crash_day - 1] = -25.0  # one day older than the window: ignored for n_val = 100
    assert jump.cv_select(_paths_avoiding(crash_day - 1, len(y2)), y2, t, n_val=100) == 15.0


def test_cv_pairs_weights_with_the_return_two_days_later():
    T, t = 700, 600
    y = np.random.default_rng(5).standard_normal(T) * 0.5
    perfect = (np.r_[y[2:], 0.0, 0.0] > 0).astype(float)  # long exactly when y_{s+2} > 0: foresight, clearly best
    shifted = np.r_[0.0, perfect[:-1]]
    assert jump.cv_select({5.0: shifted, 15.0: perfect}, y, t, n_val=300) == 15.0
    assert jump.cv_select({5.0: perfect, 15.0: shifted}, y, t, n_val=300) == 5.0


def test_cv_charges_transaction_costs():
    T, t = 700, 600
    y = np.random.default_rng(5).standard_normal(T) * 0.5
    base = np.ones(T)
    even = np.arange(0, T, 2)
    flip = base.copy()
    flip[even] = (y[np.minimum(even + 2, T - 1)] > 0).astype(float)  # tiny edge, many trades
    sl = slice(t - 301, t - 1)
    ys = y[t - 299 : t + 1]
    sh_gross, sh_net = jump.net_sharpe(flip[sl], ys, 0.0), jump.net_sharpe(flip[sl], ys, 27.5)
    sh_bh = jump.net_sharpe(base[sl], ys, 27.5)
    assert sh_gross > sh_bh > sh_net  # set-up check: gross edge, but costs reverse the ranking
    assert jump.cv_select({5.0: flip, 15.0: base}, y, t, n_val=300) == 15.0


def test_cv_ties_and_all_neg_inf_and_nan_handling():
    T = 700
    y = np.random.default_rng(1).standard_normal(T)
    flat = np.ones(T)
    assert jump.cv_select({5.0: flat, 15.0: flat, 35.0: flat}, y, 650) == 35.0
    assert jump.cv_select({5.0: np.zeros(T), 15.0: np.zeros(T)}, y, 650) == jump.LAM_FIX
    nanpath = np.full(T, np.nan)
    assert jump.cv_select({5.0: nanpath, 15.0: flat}, y, 650) == 15.0
    assert jump.cv_select({5.0: nanpath}, y, 650) == jump.LAM_FIX


def test_jm_cv_uses_paths_per_month_without_shift_and_the_lambda_50_fallback():
    T = 700
    rng = np.random.default_rng(2)
    y = rng.standard_normal(T) * 0.5 + 0.03
    y[430], y[540] = -25.0, -25.0
    long_ = np.ones(T)
    early, late = long_.copy(), long_.copy()
    early[428] = 0.0  # avoids the crash earned at day 430
    late[538] = 0.0   # avoids the crash earned at day 540
    paths = {5.0: early, 15.0: late, 35.0: long_}
    months = [450, 471, 500, 530, 560]
    w, chosen = jump.jm_cv(paths, y, months, 600, n_val=60)
    assert chosen == {450: 5.0, 471: 5.0, 500: 35.0, 530: 35.0, 560: 15.0}  # window moves past one crash, then meets the other
    assert np.isnan(w[:450]).all() and np.isnan(w[600:]).all()
    for i, t0 in enumerate(months):
        t1 = months[i + 1] if i + 1 < len(months) else 600
        np.testing.assert_array_equal(w[t0:t1], paths[chosen[t0]][t0:t1])
    assert w[450:471].min() == 1.0 and w[428:429].size == 1  # early path (cash at 428) is outside [450, 600)
    rp = {lam: (rng.random(T) > p).astype(float) for lam, p in ((5.0, 0.4), (15.0, 0.3), (35.0, 0.5))}
    wr, cr = jump.jm_cv(rp, y, months, 600, n_val=100)
    for i, t0 in enumerate(months):
        assert cr[t0] == jump.cv_select(rp, y, t0, 100)
        t1 = months[i + 1] if i + 1 < len(months) else 600
        np.testing.assert_array_equal(wr[t0:t1], rp[cr[t0]][t0:t1])
    # all candidates have Sharpe -inf (zero weights): use the lambda = 50 path, which is NOT a CV candidate
    zeros = {5.0: np.zeros(T), 15.0: np.zeros(T)}
    fix = (rng.random(T) > 0.5).astype(float)
    w2, ch2 = jump.jm_cv(zeros, y, [450, 480], 520, n_val=100, fallback=fix)
    assert set(ch2.values()) == {jump.LAM_FIX}
    np.testing.assert_array_equal(w2[450:520], fix[450:520])
    with pytest.raises(KeyError):
        jump.jm_cv(zeros, y, [450, 480], 520, n_val=100)
    # if 50 is itself a candidate and the best one, its own path is used (not the fallback)
    w3, ch3 = jump.jm_cv({**zeros, 50.0: fix}, y, [450], 520, n_val=100, fallback=np.ones(T))
    assert ch3[450] == 50.0
    np.testing.assert_array_equal(w3[450:520], fix[450:520])


def test_jm_fit_returns_the_best_of_its_starts_and_standardisation_guards_constant_columns():
    rng = np.random.default_rng(3)
    X = np.vstack([rng.normal(0, .5, (100, 2)), rng.normal(6, .5, (100, 2)), rng.normal(12, .5, (100, 2))])
    X = X[rng.permutation(300)]  # three groups but K = 2: different starts end in different local optima
    lam = 0.0
    r = np.random.default_rng(jump.SEED)
    objs = [jump.fit_from_init(X, lam, jump.kmeanspp(X, 2, r))[2] for _ in range(6)]
    cent, labels, obj = jump.jm_fit(X, lam, n_init=6)
    assert obj == pytest.approx(min(objs)) and len(set(np.round(objs, 6))) > 1  # starts really differ
    y = _regime_y()
    Xc = np.column_stack([jump.sortino_features(y), np.full(len(y), 3.0)])  # constant feature: sd = 0 -> treated as 1
    out = jump.jm_path(y, Xc, 4.0, "mean", valid0=25, step=100, n_init=2, fit_min=90, fit_max=200)
    assert all(f["sd"][-1] == 1.0 and np.isfinite(f["cent"]).all() for f in out["fits"])


# ---------- second-round additions (written after the first mutation run) ----------
def test_fit_hmm_sorts_states_and_uses_the_previous_solution():
    y = _asym_series()
    A, s2, ll = hmm.fit_hmm(y, n_init=3)
    # previous solution given with the states in the WRONG order (high variance first); only that start is used
    A_sw, s2_sw = A[::-1, ::-1].copy(), s2[::-1].copy()
    A2, s22, ll2 = hmm.fit_hmm(y, prev=(A_sw, s2_sw), n_init=0)
    assert s22[0] < s22[1]  # reordered: state 1 = high variance
    np.testing.assert_allclose(A2, A, atol=1e-6)
    np.testing.assert_allclose(s22, s2, rtol=1e-6)
    assert ll2 == pytest.approx(ll, abs=1e-6)
    with pytest.raises(TypeError):  # no random start and no previous solution: nothing to fit
        hmm.fit_hmm(y, prev=None, n_init=0)
    # the previous solution competes with the random starts and can win
    A3, s23, ll3 = hmm.fit_hmm(y, prev=(A, s2), n_init=1)
    assert ll3 >= ll - 1e-9


def test_hmm_and_garch_default_schedule_is_the_plans():
    h = inspect.signature(hmm.hmm_run).parameters
    assert (h["min_obs"].default, h["refit"].default, h["n_init"].default) == (500, 21, 10)
    g = inspect.signature(baselines.garch_run).parameters
    assert (g["min_obs"].default, g["refit"].default, g["nu_fixed"].default) == (500, 21, None)
    assert inspect.signature(hmm.fit_hmm).parameters["max_iter"].default == 500
    assert inspect.signature(hmm.fit_hmm).parameters["tol"].default == 1e-6


def test_fixed_nu_distribution_is_squeezed_to_nu():
    d = baselines._fixed_nu_dist(5.0)
    lo, hi = d.bounds(None)[0]
    assert 5.0 - 2e-6 < lo < 5.0 < hi < 5.0 + 2e-6
    A, b = d.constraints()
    np.testing.assert_allclose(A, [[1.0], [-1.0]])
    assert b[0] == pytest.approx(5.0 - 1e-6) and b[1] == pytest.approx(-(5.0 + 1e-6))
    np.testing.assert_array_equal(d.starting_values(np.zeros(10)), [5.0])


def test_garch_counts_nonconverged_fits(monkeypatch):
    import types

    import arch

    real = arch.arch_model

    class Proxy:
        def __init__(self, m):
            self.m = m

        def fit(self, **kw):
            r = self.m.fit(**kw)
            return types.SimpleNamespace(params=r.params, conditional_volatility=r.conditional_volatility, convergence_flag=1)

    monkeypatch.setattr(arch, "arch_model", lambda *a, **k: Proxy(real(*a, **k)))
    y = np.random.default_rng(7).standard_t(7, 260) * 1.1
    g = baselines.garch_run(y, min_obs=200, refit=21)
    assert g["n_nonconv"] == len(g["fits"]) == 3 and all(f["flag"] == 1 for f in g["fits"]) and g["n_fail"] == 0


def test_online_window_is_exactly_W_rows():
    Xs = np.array([[2.0], [1.0]])
    cent = np.array([[0.0], [2.0]])
    assert jump.online_labels(Xs, cent, 1.0, 1, 1, window=1, lo=0)[0] == 0  # only row 1: tie -> lowest state
    assert jump.online_labels(Xs, cent, 1.0, 1, 1, window=2, lo=0)[0] == 1  # rows 0 and 1: the row-0 evidence counts
    assert _online_ref(Xs, cent, 1.0, 1, 1, 0) == 0 and _online_ref(Xs, cent, 1.0, 1, 2, 0) == 1
    # lo: rows before `lo` are never used
    assert jump.online_labels(Xs, cent, 1.0, 1, 1, window=5, lo=1)[0] == 0
