import numpy as np
from scipy import stats

from core.models.bayes_har import BayesHAR


def _data(n=2000, seed=1):
    rng = np.random.default_rng(seed)
    Z = np.c_[np.ones(n), rng.standard_normal((n, 2))]
    beta = np.array([-9.0, 0.4, 0.2])
    x = Z @ beta + 0.8 * rng.standard_normal(n)
    return Z, x, beta


def test_lam1_vague_prior_matches_ols():
    Z, x, _ = _data()
    m = BayesHAR(lam=1.0, k=3, prior_var=1e8, a0=1e-3, b0=1e-3)
    for z, xi in zip(Z, x):
        m.update(z, xi)
    mean, *_ = m.posterior()
    ols, *_ = np.linalg.lstsq(Z, x, rcond=None)
    assert np.allclose(mean, ols, atol=1e-4)


def test_batch_formula_equals_online_updates():
    """Discounted statistics computed in one shot equal the online recursion."""
    Z, x, _ = _data(n=300)
    lam = 0.98
    m = BayesHAR(lam=lam, k=3)
    for z, xi in zip(Z, x):
        m.update(z, xi)
    wts = lam ** np.arange(len(x) - 1, -1, -1)
    assert np.allclose(m.Szz, (Z * wts[:, None]).T @ Z)
    assert np.allclose(m.Szx, (Z * wts[:, None]).T @ x)
    assert np.isclose(m.Sn, wts.sum())


def test_forgetting_tracks_a_break_faster():
    """After the intercept jumps, lam<1 moves to the new value much faster."""
    rng = np.random.default_rng(2)
    n = 1500
    Z = np.c_[np.ones(n), rng.standard_normal(n)]
    x = np.where(np.arange(n) < 1000, -9.0, -8.0) + 0.5 * Z[:, 1] + 0.5 * rng.standard_normal(n)
    est = {}
    for lam in (1.0, 0.99):
        m = BayesHAR(lam=lam, k=2)
        for z, xi in zip(Z, x):
            m.update(z, xi)
        est[lam] = m.posterior()[0][0]
    assert abs(est[0.99] - (-8.0)) < 0.1
    assert abs(est[1.0] - (-8.0)) > 0.4


def test_shift_invariance_of_predictive_mean():
    """Adding c to every target shifts the predictive mean by c (vague intercept prior)."""
    Z, x, _ = _data(n=500)
    z_new = np.array([1.0, 0.3, -0.2])
    locs = []
    for c in (0.0, 5.0):
        m = BayesHAR(lam=0.99, k=3, prior_var=1e10)
        for z, xi in zip(Z, x + c):
            m.update(z, xi)
        locs.append(m.predictive(z_new)[0])
    assert np.isclose(locs[1] - locs[0], 5.0, atol=1e-5)


def test_predictive_matches_monte_carlo():
    """Closed-form Student-t predictive vs sampling sigma^2, beta, then x."""
    Z, x, _ = _data(n=60, seed=3)
    m = BayesHAR(lam=0.97, k=3, prior_var=10.0)
    for z, xi in zip(Z, x):
        m.update(z, xi)
    mean, Lam, a, b = m.posterior()
    z_new = np.array([1.0, 0.5, 0.5])
    rng = np.random.default_rng(4)
    S = 200_000
    s2 = stats.invgamma.rvs(a, scale=b, size=S, random_state=rng)
    cov = np.linalg.inv(Lam)
    L = np.linalg.cholesky(cov)
    beta = mean + (L @ rng.standard_normal((3, S))).T * np.sqrt(s2)[:, None]
    draws = beta @ z_new + np.sqrt(s2) * rng.standard_normal(S)
    loc, scale, df = m.predictive(z_new)
    for q in (0.05, 0.5, 0.95):
        assert np.isclose(np.quantile(draws, q), stats.t.ppf(q, df, loc=loc, scale=scale), atol=0.02)
