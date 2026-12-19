import numpy as np
from scipy import stats

from core.stats_tests import dm_test, holm, long_run_variance


def test_dm_with_lag0_equals_one_sample_t_test_up_to_ddof():
    rng = np.random.default_rng(0)
    d = 0.1 + rng.standard_normal(500)
    r = dm_test(d, lag=0)
    t_classic = d.mean() / (d.std(ddof=0) / np.sqrt(len(d)))
    hln = np.sqrt((len(d) - 1) / len(d))
    assert np.isclose(r["stat"], t_classic * hln)


def test_long_run_variance_of_ar1_matches_theory():
    rng = np.random.default_rng(1)
    phi, T = 0.5, 200_000
    e = rng.standard_normal(T)
    d = np.empty(T)
    d[0] = e[0]
    for t in range(1, T):
        d[t] = phi * d[t - 1] + e[t]
    # long-run variance of AR(1) with unit innovation variance: 1 / (1 - phi)^2 = 4
    assert abs(long_run_variance(d, lag=60) - 4.0) < 0.25


def test_dm_size_under_null():
    rng = np.random.default_rng(2)
    rejections = sum(dm_test(rng.standard_normal(300))["p"] < 0.05 for _ in range(2000))
    assert 0.03 < rejections / 2000 < 0.07


def test_holm():
    adj = holm([0.01, 0.04, 0.03, 0.5])
    # sorted 0.01, 0.03, 0.04, 0.5 -> 0.04, 0.09, 0.09 (monotone), 0.5
    assert np.allclose(adj, [0.04, 0.09, 0.09, 0.5])
    assert stats.uniform  # keep scipy import used
