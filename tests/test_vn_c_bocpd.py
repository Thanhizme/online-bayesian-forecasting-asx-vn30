"""VN-C BOCPD correctness (PLAN section 3 tests a-d, two-step identity, CDF helpers). Synthetic data only."""

import numpy as np
import pytest
from scipy import stats

from vietnam.method2_bocpd_vs_jump import bocpd


def _series(T, seed=0, scale=1.0):
    return np.random.default_rng(seed).standard_normal(T) * scale


def test_a_conjugate_inverse_gamma_matches_grid():
    """BOCPD-N with H=0 on a fine grid with an inverse-gamma prior equals the exact Student-t predictive."""
    a, b = 3.0, 2.0
    x = np.linspace(np.log(0.01), np.log(60.0), 40001)  # log sigma
    prior = np.exp(-2 * a * x - b * np.exp(-2 * x))
    prior /= prior.sum()
    y = _series(7, seed=1, scale=1.3)
    L = bocpd.loglik_matrix(y, x, "N")
    _, logp = bocpd.filter_grid(L, prior, 0.0)
    for n in range(len(y)):
        an, bn = a + n / 2, b + 0.5 * np.sum(y[:n] ** 2)
        exact = stats.t.logpdf(y[n], df=2 * an, scale=np.sqrt(bn / an))
        assert logp[n] == pytest.approx(exact, abs=2e-4)


@pytest.mark.parametrize("kind", ["N", "t"])
@pytest.mark.parametrize("H", [0.0, 0.15, 0.6])
def test_b_enumeration_and_run_length_recursion(kind, H):
    x = bocpd.make_grid(kind, 9)
    prior = bocpd.prior_weights(x, x.mean(), 0.5)
    y = np.array([0.3, -1.1, 2.5, 0.2, -0.4, 3.9, -0.2, 0.9])
    L = bocpd.loglik_matrix(y, x, kind)
    pi, logp = bocpd.filter_grid(L, prior, H)
    total_enum = bocpd.enumerate_segmentations(L, prior, H)
    assert logp.sum() == pytest.approx(total_enum, abs=1e-9)
    rl, pi_rl, logp_rl = bocpd.run_length_filter(L, prior, H)
    np.testing.assert_allclose(pi_rl, pi, atol=1e-12)
    np.testing.assert_allclose(logp_rl, logp, atol=1e-12)
    np.testing.assert_allclose(rl.sum(axis=1), 1.0, atol=1e-12)


@pytest.mark.parametrize("kind", ["N", "t"])
def test_c_density_integrates_to_one(kind):
    x = bocpd.make_grid(kind, 6, lo=0.3, hi=3.0)
    ygrid = np.linspace(-4000, 4000, 1_600_001)
    L = bocpd.loglik_matrix(ygrid, x, kind)
    integral = np.trapezoid(np.exp(L), ygrid, axis=0)
    # t_5 tails: mass beyond +-4000 for scale 3 is ~1e-11
    np.testing.assert_allclose(integral, 1.0, atol=1e-6)
    prior = bocpd.prior_weights(x, 0.0, 0.6)
    y = _series(30, seed=2)
    Lm = bocpd.loglik_matrix(y, x, kind)
    pi, _ = bocpd.filter_grid(Lm, prior, 0.05)
    W2 = bocpd.two_step_weights(pi, prior, 0.05)
    np.testing.assert_allclose(W2.sum(axis=1), 1.0, atol=1e-12)
    np.testing.assert_allclose(pi.sum(axis=1), 1.0, atol=1e-12)


def test_d_h0_equals_static_posterior():
    y = _series(60, seed=3, scale=1.2)
    res = bocpd.bocpd_run(y, "t", 0.0, G=80, n_prior=20)
    x, prior = res["x"], res["prior"]
    L = bocpd.loglik_matrix(y, x, "t")
    cum = np.cumsum(L, axis=0)
    post = np.log(prior)[None, :] + cum
    post = np.exp(post - post.max(axis=1, keepdims=True))
    post /= post.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(res["pi"], post, atol=1e-10)
    # two-step with H = 0 is the same posterior
    np.testing.assert_allclose(res["W2"], res["pi"], atol=1e-12)
    expected = np.log((post[:-2] * np.exp(L[2:])).sum(axis=1))
    np.testing.assert_allclose(res["logscore2"], expected, atol=1e-9)


def test_two_step_predictive_identity_by_quadrature():
    """p(y_{t+2} | y_{0..t}) with y_{t+1} unobserved equals the (1-H)^2 pi + (1-(1-H)^2) prior mixture."""
    H = 0.2
    x = bocpd.make_grid("t", 5, lo=0.4, hi=2.5)
    prior = bocpd.prior_weights(x, 0.0, 0.5)
    y = np.array([0.5, -0.8, 1.4, 0.1])
    L = bocpd.loglik_matrix(y, x, "t")
    pi, _ = bocpd.filter_grid(L, prior, H)
    target = 0.7
    W2 = bocpd.two_step_weights(pi, prior, H)[-1]
    direct = float((W2 * np.exp(bocpd.loglik_matrix(np.array([target]), x, "t")[0])).sum())
    u = np.linspace(-3000, 3000, 1_200_001)
    Lu = bocpd.loglik_matrix(u, x, "t")  # (n_u, G)
    pred = (1 - H) * pi[-1] + H * prior
    pu = (pred * np.exp(Lu)).sum(axis=1)  # density of y_{t+1} = u
    post_u = pred * np.exp(Lu)
    post_u /= post_u.sum(axis=1, keepdims=True)  # pi_{t+1}(u)
    lt = np.exp(bocpd.loglik_matrix(np.array([target]), x, "t")[0])
    cond = (((1 - H) * post_u + H * prior) * lt).sum(axis=1)  # p(y_{t+2}=target | y_{..t}, u)
    integral = np.trapezoid(pu * cond, u)
    assert integral == pytest.approx(direct, rel=1e-5)


def test_cdf_median_and_prob_above_linear_in_cells():
    x = np.linspace(0.0, 4.0, 5)  # cell width 1, cells [-0.5, 0.5], ...
    W = np.array([[0.0, 0.5, 0.5, 0.0, 0.0]])
    med, p = bocpd.median_and_prob_above(W, x, np.array([1.5]))
    assert med[0] == pytest.approx(1.5)  # boundary between cells 1 and 2
    assert p[0] == pytest.approx(0.5)  # cdf at 1.5 = mass of cell 1
    _, p3 = bocpd.median_and_prob_above(W, x, np.array([2.0]))  # half way through cell 2
    assert p3[0] == pytest.approx(0.25)
    _, p4 = bocpd.median_and_prob_above(W, x, np.array([-5.0]))
    _, p5 = bocpd.median_and_prob_above(W, x, np.array([9.0]))
    assert (p4[0], p5[0]) == (1.0, 0.0)


def test_hysteresis_and_expanding_ref():
    p = np.array([0.5, 0.8, 0.5, 0.2, 0.5, 0.9, 0.31])
    np.testing.assert_array_equal(bocpd.hysteresis(p), [1, 0, 0, 1, 1, 0, 0])
    med = np.array([5.0, 1.0, 3.0, 2.0, 10.0])
    ref = bocpd.expanding_ref(med, 1)
    assert np.isnan(ref[0]) and ref[1] == 1.0 and ref[2] == 2.0 and ref[3] == 2.0 and ref[4] == 2.5


def test_prior_centre_shifts():
    y = np.abs(_series(250, seed=4)) + 0.1
    ct, cn = bocpd.prior_centre(y, "t"), bocpd.prior_centre(y, "N")
    assert cn - ct == pytest.approx(0.5 * np.log(5 / 3))
    assert ct == pytest.approx(np.log(1.4826 * np.median(y)) - np.log(1.077))


# ---------- round-1 additions: formulas checked against independent loops ----------
def _cdf_edges(W, x):
    """Independent piecewise-linear CDF of a row: edges at x +- half cell, cumulative sums."""
    dx = x[1] - x[0]
    edges = np.r_[x - dx / 2, x[-1] + dx / 2]
    return edges, np.r_[0.0, np.cumsum(W)]


def test_median_and_prob_above_vs_interp_on_random_rows():
    rng = np.random.default_rng(0)
    x = np.linspace(-1.0, 2.0, 17)
    W = rng.random((12, 17)) + 0.01
    W /= W.sum(axis=1, keepdims=True)
    ref = rng.uniform(-1.3, 2.3, 12)
    med, p = bocpd.median_and_prob_above(W, x, ref)
    for i in range(12):
        e, c = _cdf_edges(W[i], x)
        assert med[i] == pytest.approx(np.interp(0.5, c, e), abs=1e-12)
        assert p[i] == pytest.approx(1.0 - np.interp(ref[i], e, c), abs=1e-12)


def test_var2_formula_is_two_step_mixture_times_component_variance():
    """var2[t] = sum_g W2[t, g] * var_g with W2 = (1-H)^2 pi + (1-(1-H)^2) prior and var_g = s^2 nu/(nu-2) (t) or s^2 (N)."""
    y = _series(40, seed=8, scale=1.5)
    for kind in ("N", "t"):
        for H in (0.0, 0.2):
            res = bocpd.bocpd_run(y, kind, H, G=30, n_prior=20)
            x, pi, prior = res["x"], res["pi"], res["prior"]
            comp = np.exp(2 * x) * (5 / 3 if kind == "t" else 1.0)
            W2 = (1 - H) ** 2 * pi + (1 - (1 - H) ** 2) * prior[None, :]
            np.testing.assert_allclose(res["W2"], W2, atol=1e-13)
            np.testing.assert_allclose(res["var2"], (W2 @ comp)[:-2], rtol=1e-12)
            assert len(res["var2"]) == len(y) - 2 and len(res["logscore2"]) == len(y) - 2
            # forecast made at t is paired with y_{t+2}: logscore2[t] = log sum_g W2[t,g] p(y_{t+2} | g)
            L = bocpd.loglik_matrix(y, x, kind)
            t = 7
            assert res["logscore2"][t] == pytest.approx(np.log((W2[t] * np.exp(L[t + 2])).sum()), abs=1e-12)


def test_prior_and_constants_pinned_to_the_plan():
    assert bocpd.PRIOR_SD == 0.6 and bocpd.NU == 5.0
    assert bocpd.T_SCALE_CORR == pytest.approx(np.log(1.077)) and bocpd.N_SHIFT == pytest.approx(0.5 * np.log(5 / 3))
    y = _series(300, seed=5)
    res = bocpd.bocpd_run(y, "t", 1 / 250, G=50)
    expected = np.exp(-0.5 * ((res["x"] - res["centre"]) / 0.6) ** 2)
    np.testing.assert_allclose(res["prior"], expected / expected.sum(), atol=1e-14)
    assert res["x"][0] == pytest.approx(np.log(0.15)) and res["x"][-1] == pytest.approx(np.log(8.0))
    assert bocpd.make_grid("N", 50)[0] == pytest.approx(np.log(0.15) + 0.5 * np.log(5 / 3))
    # prior centre uses only the first 250 observations
    y2 = y.copy(); y2[250:] *= 10
    assert bocpd.bocpd_run(y2, "t", 1 / 250, G=50)["centre"] == res["centre"]


def _fake_res(q, med):
    """A result dict whose P(s_{t+2} > ref) equals q[t] exactly: two grid cells, ref = 0.5 (the cell boundary)."""
    q = np.asarray(q, float)
    W2 = np.column_stack([1 - q, q])
    return {"W2": W2, "pi": W2[::-1].copy(), "x": np.array([0.0, 1.0]), "med": np.asarray(med, float)}


def test_bocpd_signal_hysteresis_and_half_rule_against_hand_loop():
    q = [0.65, 0.75, 0.65, 0.35, 0.25, 0.35, 0.7, 0.71, 0.5, 0.3, 0.29, 0.5]
    n = len(q)
    res = _fake_res(q, np.full(n, 0.5))  # ref = median of identical medians = 0.5 -> p = q exactly
    sg = bocpd.bocpd_signal(res, 0)
    np.testing.assert_allclose(sg["p"], q, atol=1e-14)
    cur, w = 1.0, []
    for v in q:  # independent hysteresis: cash strictly above 0.7, long strictly below 0.3
        if v > 0.7:
            cur = 0.0
        elif v < 0.3:
            cur = 1.0
        w.append(cur)
    np.testing.assert_array_equal(sg["w_hyst"], w)
    assert w == [1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1]
    np.testing.assert_array_equal(sg["w_half"], [0 if v > 0.5 else 1 for v in q])  # exactly 0.5 stays long


def test_bocpd_signal_uses_W2_and_ref_start_and_forces_long_before():
    n = 12
    q = np.array([0.9] * n)
    res = _fake_res(q, [0.5, 0.5, 0.5, 0.5, 9.0, 9.0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5])
    res["pi"] = _fake_res(1 - q, np.zeros(n))["W2"]  # pi would give p = 0.1; the signal must use W2
    sg = bocpd.bocpd_signal(res, 4)
    assert np.isnan(sg["ref"][:4]).all()
    # before ref_start the weight is forced long even though p is undefined there
    assert (sg["w_hyst"][:4] == 1.0).all()
    # after the reference exists, p is computed against it (ref 9 is above the grid -> P(s > ref) = 0 -> long)
    assert (sg["p"][4:7] == 0.0).all() and (sg["w_hyst"][4:7] == 1.0).all()
    # the signal at t does not depend on observations later than t (here: the median of the first t+1 medians)
    for t in range(4, n):
        assert sg["ref"][t] == np.median(res["med"][4 : t + 1])


def test_hysteresis_start_and_boundaries():
    assert bocpd.hysteresis(np.array([0.7, 0.3, 0.7000001, 0.3, 0.2999999])).tolist() == [1, 1, 0, 0, 1]
    assert bocpd.hysteresis(np.array([])).tolist() == []
    np.testing.assert_array_equal(bocpd.hysteresis(np.array([0.9, 0.5, 0.1]), 0.6, 0.4), [0, 0, 1])


def test_default_thresholds_of_bocpd_signal():
    sig = __import__("inspect").signature(bocpd.bocpd_signal)
    assert sig.parameters["hi"].default == 0.7 and sig.parameters["lo"].default == 0.3
