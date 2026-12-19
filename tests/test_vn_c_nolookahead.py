"""VN-C: NO LOOK-AHEAD for every forecast, signal AND internal quantity (PLAN section 3 test g).

Method: perturb the data strictly after day T0; everything computed at days <= T0 must be unchanged bit for bit
(the weight / forecast at index t uses y_{0..t} only). T0 is parametrised over refit days, the days around them and
month starts, because a refit that peeks one day ahead is only visible when T0 is exactly a refit day.
Continuous internals are compared too: GARCH / HMM parameters, JM standardisation moments (mu, sd), centroids, bear
state and the standardised features. Synthetic data."""

import numpy as np
import pytest

from vietnam.method2_bocpd_vs_jump import baselines, bocpd, hmm, jump, signals, simulate

T = 700


def _base():
    y, _ = simulate.simulate_chain(np.random.default_rng(11), "t5", "B", True, T=T)
    return y


def _perturb(y, t0):
    y2 = y.copy()
    y2[t0 + 1 :] = np.random.default_rng(12).standard_normal(T - t0 - 1) * 6.0 + 3.0
    return y2


def same(a, b, n):
    np.testing.assert_array_equal(np.asarray(a)[:n], np.asarray(b)[:n])


@pytest.fixture(scope="module")
def y():
    return _base()


# ---------------------------------------------------------------- BOCPD, EWMA, vol target
# T0 >= 249: the prior centre m0 uses y[0:250] by design (PLAN 8.6; scored only from 2015)
@pytest.mark.parametrize("t0", [249, 250, 251, 395, 396, 501, 502, 505, 520])
@pytest.mark.parametrize("kind,H", [("N", 1 / 250), ("t", 1 / 250), ("t", 0.0), ("t", 1 / 125)])
def test_bocpd_forecasts_and_signals(y, t0, kind, H):
    y2 = _perturb(y, t0)
    a, b = bocpd.bocpd_run(y, kind, H), bocpd.bocpd_run(y2, kind, H)
    for k in ("pi", "W2", "var2", "med"):
        same(a[k], b[k], t0 + 1)
    same(a["logscore2"], b["logscore2"], t0 - 1)  # the score at t uses y_{t+2}
    sa, sb = bocpd.bocpd_signal(a, 230), bocpd.bocpd_signal(b, 230)
    for k in ("p", "w_hyst", "w_half", "ref"):
        same(sa[k], sb[k], t0 + 1)


@pytest.mark.parametrize("t0", [300, 395, 501, 502, 505, 520])
def test_ewma_and_vol_target(y, t0):
    y2 = _perturb(y, t0)
    fa, fb = baselines.ewma_var(y), baselines.ewma_var(y2)
    same(fa, fb, t0 + 1)
    wa = signals.vol_target_weights(fa[300:], 0.01)
    wb = signals.vol_target_weights(fb[300:], 0.01)
    same(wa, wb, t0 + 1 - 300)


# ---------------------------------------------------------------- GARCH (refits at 199, 220, 241, ...)
@pytest.fixture(scope="module")
def garch_base(y):
    return {nf: baselines.garch_run(y[:420], min_obs=200, refit=21, nu_fixed=nf) for nf in (None, 5.0)}


@pytest.mark.parametrize("nu_fixed", [None, 5.0])
@pytest.mark.parametrize("t0", [198, 199, 200, 219, 220, 241, 262])
def test_garch_forecasts_and_parameters(y, garch_base, t0, nu_fixed):
    ya = y[:420]
    y2 = ya.copy()
    y2[t0 + 1 :] = np.random.default_rng(12).standard_normal(420 - t0 - 1) * 6.0 + 3.0
    ga, gb = garch_base[nu_fixed], baselines.garch_run(y2, min_obs=200, refit=21, nu_fixed=nu_fixed)
    same(ga["var2"], gb["var2"], t0 + 1)
    same(ga["nu"], gb["nu"], t0 + 1)
    fa = [f for f in ga["fits"] if f["r"] <= t0]
    fb = [f for f in gb["fits"] if f["r"] <= t0]
    assert fa == fb  # omega, alpha, beta, nu of every refit made on or before t0 are identical


# ---------------------------------------------------------------- HMM
@pytest.fixture(scope="module")
def hmm_base(y):
    return hmm.hmm_run(y[:420], min_obs=200, n_init=2)


@pytest.mark.parametrize("t0", [198, 199, 200, 219, 220, 241, 262])
def test_hmm_forecast_signal_and_parameters(y, hmm_base, t0):
    y2 = y[:420].copy()
    y2[t0 + 1 :] = np.random.default_rng(12).standard_normal(420 - t0 - 1) * 6.0 + 3.0
    ha, hb = hmm_base, hmm.hmm_run(y2, min_obs=200, n_init=2)
    for k in ("p_high", "w2", "var2", "s2"):
        same(ha[k], hb[k], t0 + 1)
    same(signals.hmm_signal(ha["p_high"]), signals.hmm_signal(hb["p_high"]), t0 + 1)
    fa = [f for f in ha["fits"] if f[0] <= t0]
    fb = [f for f in hb["fits"] if f[0] <= t0]
    assert len(fa) == len(fb)
    for (ra, Aa, sa, la), (rb, Ab, sb, lb) in zip(fa, fb):
        assert ra == rb and la == lb
        np.testing.assert_array_equal(Aa, Ab)
        np.testing.assert_array_equal(sa, sb)


# ---------------------------------------------------------------- jump model (first refit 269, then 395, 521, 647)
JM_KW = dict(fit_min=150, n_init=3)
JM_T0 = [268, 269, 270, 394, 395, 396, 520, 521, 522, 646, 647]


@pytest.fixture(scope="module")
def jm_base(y):
    return {"sortino": jump.jm_path(y, jump.sortino_features(y), 50.0, "mean", **JM_KW),
            "vol": jump.jm_path(y, jump.vol_feature(y), 50.0, "feat0", **JM_KW)}


@pytest.mark.parametrize("t0", JM_T0)
@pytest.mark.parametrize("name,feat,rule", [("sortino", jump.sortino_features, "mean"), ("vol", jump.vol_feature, "feat0")])
def test_jump_model_weights_and_internals(y, jm_base, t0, name, feat, rule):
    y2 = _perturb(y, t0)
    a = jm_base[name]
    b = jump.jm_path(y2, feat(y2), 50.0, rule, **JM_KW)
    same(feat(y), feat(y2), t0 + 1)  # features are causal
    same(a["w"], b["w"], t0 + 1)
    assert np.isfinite(a["w"][t0]) == (t0 >= 269) and np.isnan(a["w"][0])
    fa = [f for f in a["fits"] if f["r"] <= t0]
    fb = [f for f in b["fits"] if f["r"] <= t0]
    assert len(fa) == len(fb) == len([r for r in (269, 395, 521, 647) if r <= t0])
    for u, v in zip(fa, fb):
        for k in ("r", "a", "bear", "n_states", "obj", "share_bear", "mean_bear", "sd_bear"):
            assert u[k] == v[k] or (np.isnan(u[k]) and np.isnan(v[k])), k
        for k in ("mu", "sd", "cent"):
            np.testing.assert_array_equal(u[k], v[k])
        X, X2 = feat(y), feat(y2)
        np.testing.assert_array_equal(((X - u["mu"]) / u["sd"])[: t0 + 1], ((X2 - v["mu"]) / v["sd"])[: t0 + 1])


CV_MONTHS = list(range(400, T - 2, 21))


@pytest.fixture(scope="module")
def cv_base(y):
    X = jump.sortino_features(y)
    paths = {lam: jump.jm_path(y, X, lam, "mean", **JM_KW)["w"] for lam in (5.0, 35.0, 150.0)}
    return paths, jump.jm_cv(paths, y, CV_MONTHS, T - 2, n_val=100)


@pytest.mark.parametrize("t0", [399, 400, 401, 420, 421, 422, 463, 520, 521])
def test_jm_cv_choice_and_weights(y, cv_base, t0):
    y2 = _perturb(y, t0)
    X2 = jump.sortino_features(y2)
    pb = {lam: jump.jm_path(y2, X2, lam, "mean", **JM_KW)["w"] for lam in (5.0, 35.0, 150.0)}
    wb, cb = jump.jm_cv(pb, y2, CV_MONTHS, T - 2, n_val=100)
    pa, (wa, ca) = cv_base
    same(wa, wb, t0 + 1)
    assert all(ca[t] == cb[t] for t in CV_MONTHS if t <= t0)
    for lam in pa:
        same(pa[lam], pb[lam], t0 + 1)


def test_perturbation_actually_changes_the_future(y):
    """Guard against a vacuous test: outputs after T0 must differ."""
    y2 = _perturb(y, 520)
    a, b = bocpd.bocpd_run(y, "t", 1 / 250), bocpd.bocpd_run(y2, "t", 1 / 250)
    assert not np.allclose(a["var2"][525:], b["var2"][525:])
    fa = jump.jm_path(y, jump.vol_feature(y), 50.0, "feat0", **JM_KW)
    fb = jump.jm_path(y2, jump.vol_feature(y2), 50.0, "feat0", **JM_KW)
    assert not np.array_equal(fa["w"][525:], fb["w"][525:]) or not np.array_equal(fa["fits"][-1]["mu"], fb["fits"][-1]["mu"])
