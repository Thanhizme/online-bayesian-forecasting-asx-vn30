import numpy as np
from scipy import stats

from core.models.bayes_har import BayesHAR
from core.models.smc import SMCHAR


def _data(n=300, seed=0, tdf=None):
    rng = np.random.default_rng(seed)
    Z = np.c_[np.ones(n), rng.standard_normal((n, 4))]
    beta = np.array([-9.0, 0.3, 0.2, -0.1, 0.1])
    e = rng.standard_t(tdf, n) if tdf else rng.standard_normal(n)
    return Z, Z @ beta + 0.8 * e


def _closed_form_quantiles(Z, x, lam, z_new, u):
    m = BayesHAR(lam=lam, k=5)
    for zi, xi in zip(Z, x):
        m.update(zi, xi)
    loc, scale, df = m.predictive(z_new)
    return stats.t.ppf(u, df, loc=loc, scale=scale)


def test_smc_normal_matches_closed_form_lam1_and_forgetting():
    Z, x = _data()
    z_new = np.array([1.0, 0.5, -0.5, 0.2, 0.0])
    u = np.array([0.05, 0.25, 0.5, 0.75, 0.95])
    for lam in (1.0, 0.98):
        smc = SMCHAR(lam=lam, dist="normal", us=False, iv=False, n_particles=3000, seed=1)
        for zi, xi in zip(Z, x):
            smc.update(zi, xi)
        q_smc = smc.predictive_quantiles(z_new, u)
        q_cf = _closed_form_quantiles(Z, x, lam, z_new, u)
        assert np.allclose(q_smc, q_cf, atol=0.05), (lam, q_smc, q_cf)
        assert smc.n_resample > 0


def test_t_loglik_matches_scipy():
    smc = SMCHAR(dist="t", us=False, iv=False, n_particles=3, seed=2)
    u = smc.u.copy()
    X = np.array([[1.0, 0.1, 0.2, 0.3, 0.4]])
    y = np.array([-8.7])
    ll = smc._loglik(u, X, y)[:, 0]
    beta, s2, nu = smc._split(u)
    ref = stats.t.logpdf(y[0], nu, loc=beta @ X[0], scale=np.sqrt(s2))
    assert np.allclose(ll, ref)


def test_t_model_learns_heavy_tails():
    Z, x = _data(n=600, seed=3, tdf=3)
    smc = SMCHAR(dist="t", us=False, iv=False, n_particles=1500, seed=4)
    for zi, xi in zip(Z, x):
        smc.update(zi, xi)
    _, w = smc._ess()
    nu = smc._split(smc.u)[2]
    assert w @ nu < 8  # true nu = 3, prior mean 22


def test_logweight_typo_collapses_ess():
    """The printed weight (missing -x^2/(2 sigma^2)) degenerates when |x|/sigma is large."""
    Z, x = _data(n=200, seed=5)  # x ~ -9: |x|/sigma ~ 11
    good = SMCHAR(dist="normal", us=False, iv=False, n_particles=1000, seed=6)
    bad = SMCHAR(dist="normal", us=False, iv=False, n_particles=1000, seed=6, typo_logweight=True)
    for zi, xi in zip(Z, x):
        good.update(zi, xi)
        bad.update(zi, xi)
    assert min(bad.ess_path) < 5 < min(good.ess_path)
    # after the collapse the cloud degenerates to (almost) a single point: ESS then looks
    # healthy only because all particles are copies -> measure particle diversity instead
    spread = lambda m: np.std(m.u[:, m.k])  # noqa: E731  posterior sd of log sigma^2
    assert spread(bad) < 0.1 * spread(good)
    # and the posterior is badly wrong (true intercept -9, sigma 0.8); the correct weight recovers it
    mean_b0 = lambda m: m._ess()[1] @ m.u[:, 0]  # noqa: E731
    assert abs(mean_b0(good) + 9) < 0.2 and abs(mean_b0(bad) + 9) > 2
