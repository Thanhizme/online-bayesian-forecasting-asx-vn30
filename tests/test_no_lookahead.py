"""The key guarantee: a forecast made at decision row k must not change when
anything that happens after the evening of day k is changed."""

import numpy as np
import pandas as pd
import pytest

from core import features, walkforward
from core.models import EWMA, GARCHt, HAROLS, BayesHAR, Calibrated
from core.models.base import make_infoset
from core.models.smc import SMCHAR


def _all_models():
    return [EWMA(), HAROLS(), HAROLS(window=300), GARCHt(refit_every=50), BayesHAR(0.995), BayesHAR(1.0),
            Calibrated(BayesHAR(0.995)), Calibrated(EWMA())]


def test_forecasts_unchanged_when_future_prices_change(prices):
    k = 700  # last decision row that must be unaffected
    start = prices.index[600]
    end = prices.index[k]

    base = walkforward.run(_all_models(), features.build(prices), start, end)

    shocked = prices.copy()
    rng = np.random.default_rng(9)
    future = shocked.index > prices.index[k]  # every price from open_{k+1} on
    shocked.loc[future, ["open", "high", "low", "close"]] *= np.exp(0.2 * rng.standard_normal((future.sum(), 1)))
    shocked.loc[future, "high"] = shocked.loc[future, ["open", "high", "low", "close"]].max(axis=1)
    shocked.loc[future, "low"] = shocked.loc[future, ["open", "high", "low", "close"]].min(axis=1)

    alt = walkforward.run(_all_models(), features.build(shocked), start, end)
    assert np.allclose(base["var"].to_numpy(), alt["var"].to_numpy(), rtol=1e-12, atol=0)


def test_infoset_hides_unknown_targets(prices):
    f = features.build(prices)
    Z = f[features.REGRESSORS].to_numpy()
    info = make_infoset(500, Z, f["x_next"].to_numpy(), f["proxy"].to_numpy(), f["y"].to_numpy())
    assert len(info.target) == 500 - features.TARGET_DELAY + 1  # targets of rows 0..i-2
    assert len(info.proxy) == 500 and len(info.y) == 500  # rows 0..i-1
    with pytest.raises(ValueError):
        info.Z[0, 0] = 1.0  # read-only


def test_forecasts_unchanged_when_future_us_and_vix_change(prices):
    """Same guarantee with the US overnight signal and A-VIX regressors.

    Row k's decision is made before the opening auction of day k+1, so it may use
    the overnight signal of date k+1 and the A-VIX close of date k, nothing later."""
    rng = np.random.default_rng(3)
    idx = prices.index
    z = pd.Series(0.01 * rng.standard_normal(len(idx)), index=idx)
    iv = pd.Series(np.log((0.15 + 0.02 * rng.standard_normal(len(idx))) ** 2 / 252), index=idx)
    k = 700
    start, end = idx[600], idx[k]
    models = lambda: [HAROLS(us=True, iv=True), BayesHAR(0.995, us=True, iv=True), BayesHAR(1.0, us=True),  # noqa: E731
                      SMCHAR(0.995, dist="t", n_particles=150, seed=1)]

    base = walkforward.run(models(), features.build(prices, overnight=z, implied=iv), start, end)

    z2, iv2 = z.copy(), iv.copy()
    z2[idx > idx[k + 1]] += 0.05  # US sessions after the k+1 opening auction
    iv2[idx > idx[k]] += 1.0  # A-VIX closes after day k
    alt = walkforward.run(models(), features.build(prices, overnight=z2, implied=iv2), start, end)
    assert np.allclose(base["var"].to_numpy(), alt["var"].to_numpy(), rtol=1e-12, atol=0)

    # and the signals that ARE allowed do matter (the test is not vacuous)
    z3 = z.copy()
    z3[idx == idx[k + 1]] += 0.05
    alt3 = walkforward.run(models(), features.build(prices, overnight=z3, implied=iv), start, end)
    assert not np.allclose(base["var"].to_numpy()[-3:], alt3["var"].to_numpy()[-3:])
