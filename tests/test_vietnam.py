"""Close-to-close (Vietnam) features, model base_k, and the 3-source consolidation."""

import numpy as np
import pandas as pd

from core import features, walkforward
from core.models import BayesHAR, Calibrated, HAROLS
from vietnam import data as vn


def _cc(prices):
    return prices[["close", "high", "low"]]


def test_true_range_gk_contains_both_closes():
    # range [99, 101] but both closes outside it: the range must widen to [95, 103]
    v = features.true_range_gk([95.0], [101.0], [99.0], [103.0])
    expect = features.garman_klass(95.0, 103.0, 95.0, 103.0)
    assert np.isclose(v[0], expect) and v[0] >= 0


def test_build_close_timing(prices):
    p = _cc(prices)
    f = features.build_close(p)
    c = p["close"].to_numpy()
    t = 100
    assert np.isclose(f["y"].iloc[t], np.log(c[t + 1] / c[t]))  # return close_t -> close_{t+1}
    assert np.isclose(f["y_next"].iloc[t], np.log(c[t + 2] / c[t + 1]))
    assert np.isclose(f["d"].iloc[t], f["x"].iloc[t - 1])
    assert np.isclose(f["w"].iloc[t], f["x"].iloc[t - 5 : t - 1].mean())
    assert np.isclose(f["m"].iloc[t], f["x"].iloc[t - 21 : t - 5].mean())
    assert "g" not in f.columns


def test_build_close_regressors_ignore_future_prices(prices):
    p = _cc(prices)
    t = 400
    q = p.copy()
    q.iloc[t + 1 :] *= np.exp(np.random.default_rng(1).normal(0, 0.05, (len(q) - t - 1, 1)))
    f0, f1 = features.build_close(p), features.build_close(q)
    cols = ["const", "d", "w", "m"]
    pd.testing.assert_frame_equal(f0[cols].iloc[: t + 1], f1[cols].iloc[: t + 1])


def test_close_forecasts_unchanged_when_future_prices_change(prices):
    p = _cc(prices)
    t_cut = 600
    q = p.copy()
    q.iloc[t_cut + 2 :] *= 1.3  # changes y and proxy only from row t_cut + 1 on
    q.iloc[t_cut + 2 :, q.columns.get_loc("high")] *= 1.1
    models = lambda: [HAROLS(base_k=4), Calibrated(BayesHAR(0.995, base_k=4))]  # noqa: E731
    start = p.index[300]
    end = p.index[t_cut]
    a = walkforward.run(models(), features.build_close(p), start, end)
    b = walkforward.run(models(), features.build_close(q), start, end)
    pd.testing.assert_series_equal(a["var"], b["var"])


def test_base_k_default_unchanged():
    assert HAROLS().k == 5 and BayesHAR().k == 5 and BayesHAR(us=True, iv=True).k == 8
    assert HAROLS(base_k=4, us=True).k == 6 and BayesHAR(base_k=4, us=True).k == 6


def _src(dates, closes, scale_hl=0.01):
    c = pd.Series(closes, index=pd.DatetimeIndex(dates), dtype=float)
    return pd.DataFrame({"close": c, "high": c * (1 + scale_hl), "low": c * (1 - scale_hl)})


def test_consolidate_rules():
    d = pd.bdate_range("2015-01-05", periods=6)
    vni = _src(d, [500, 505, 500, 510, 515, 520])  # VN-Index: day 3 is +2.0%
    cafef = _src(d[[0, 1, 2, 3, 5]], [100, 101, 100, 130.0, 104])  # day 3 gross error; day 4 missing
    vci = _src(d[[0, 1, 2, 3, 4, 5]], [100, 101.02, 100, 102.0, 103, 104])
    out = vn.consolidate({"cafef": cafef, "vci": vci, "vni": vni}, last_day=None)
    st = out["status"].to_list()
    assert st[0] == "consensus" and st[1] == "consensus"  # 101 vs 101.02 agree within 0.05%
    assert st[3] == "arbitrated" and out["close"].iloc[3] == 102.0  # +2% matches VN-Index, 130 rejected
    assert st[4] == "single" and out["close"].iloc[4] == 103  # only VCI (calendar: VCI + VN-Index)
    assert np.isclose(out["high"].iloc[0], 101.0)


def test_consolidate_rejects_bad_ranges():
    # deviation 1: a gross high/low in one of two sources must not pass through the median
    d = pd.bdate_range("2015-01-05", periods=4)
    vni = _src(d, [500, 501, 502, 503])
    cafef = _src(d, [100, 101, 102, 103])
    vci = _src(d, [100, 101, 102, 103])
    cafef.loc[d[1], "low"] = 10.1  # typo: 10x too low (outside the +-7% band)
    cafef.loc[d[2], ["close", "high", "low"]] = [150.0, 151.0, 149.0]  # wrong print, close disagrees
    vci.loc[d[3], ["high", "low"]] = [102.0, 101.0]  # inconsistent: close 103 above high
    out = vn.consolidate({"cafef": cafef, "vci": vci, "vni": vni}, last_day=None)
    assert np.isclose(out["low"].iloc[1], 101 * 0.99)  # VCI only
    assert np.isclose(out["high"].iloc[2], 102 * 1.01) and out["close"].iloc[2] == 102.0
    assert np.isclose(out["high"].iloc[3], 103 * 1.01)  # CafeF only
    assert out["n_range_sources"].to_list() == [2, 1, 1, 1]


def test_true_range_gk_missing_range_uses_closes():
    v = features.true_range_gk([100.0], [np.nan], [np.nan], [102.0])
    assert np.isclose(v[0], features.garman_klass(100.0, 102.0, 100.0, 102.0))


def test_consolidate_calendar_needs_two_sources():
    d = pd.bdate_range("2015-01-05", periods=4)
    vni = _src(d[[0, 1, 2]], [500, 501, 502])
    vci = _src(d, [100, 101, 102, 103])  # last day only in VCI -> dropped
    out = vn.consolidate({"vci": vci, "vni": vni}, last_day=None)
    assert list(out.index) == list(d[[0, 1, 2]])
