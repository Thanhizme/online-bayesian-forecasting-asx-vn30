import numpy as np
import pandas as pd
import pytest
from scipy import stats

from core import backtest, evaluate, splits
from core.models.base import NormalMixtureForecast, StudentTForecast, mixture_from_logvar


def test_costs_and_timing():
    cfg = backtest.BacktestConfig(sigma_star=0.01, cost_bps_side=20, band=0.0)
    var = np.array([1e-4, 4e-4, 4e-4])  # target weights 1.0, 0.5, 0.5
    y_next = np.log([1.01, 0.98, 1.02])
    pnl = backtest.run(var, y_next, cfg)
    assert np.allclose(pnl["w"], [1.0, 0.5, 0.5])
    assert np.allclose(pnl["cost"], [20e-4, 0.5 * 20e-4, 0.0])
    assert np.allclose(pnl["ret"], [0.01 - 20e-4, 0.5 * -0.02 - 10e-4, 0.5 * 0.02])


def test_no_trade_band():
    cfg = backtest.BacktestConfig(sigma_star=0.01, band=0.05)
    w = backtest.positions(np.array([1e-4, 1.05e-4, 2e-4]), cfg)  # 1.0, 0.976, 0.707
    assert np.allclose(w, [1.0, 1.0, 1 / np.sqrt(2)])


def test_qlike_zero_at_truth():
    assert np.isclose(evaluate.qlike(np.array([2e-4]), np.array([2e-4]))[0], 0.0)
    assert evaluate.qlike(np.array([2e-4]), np.array([1e-4]))[0] > 0


def test_mixture_density_integrates_to_one():
    fc = mixture_from_logvar(np.log(1e-4), 0.5, df=6)
    r = np.linspace(-0.5, 0.5, 200_001)
    dens = np.exp([fc.logpdf(v) for v in r[::50]])
    assert np.isclose(np.trapezoid(dens, r[::50]), 1.0, atol=1e-3)
    assert np.isclose(fc.cdf(0.0), 0.5)


def test_degenerate_mixture_is_normal():
    fc = NormalMixtureForecast(np.full(10, 4e-4))
    assert np.isclose(fc.logpdf(0.01), stats.norm.logpdf(0.01, scale=0.02))


def test_student_t_forecast_has_requested_variance():
    fc = StudentTForecast(4e-4, nu=5)
    assert np.isclose(stats.t.var(5, scale=fc._scale), 4e-4)


def test_holdout_is_sealed():
    df = pd.DataFrame({"date": pd.to_datetime(["2020-01-02", "2024-02-01"])})
    assert len(splits.select(df, "dev", dev_start=pd.Timestamp("2015-07-01"))) == 1
    with pytest.raises(splits.HoldoutSealedError):
        splits.select(df, "holdout", dev_start=pd.Timestamp("2015-07-01"))


def test_dev_split_purges_decisions_whose_outcome_reaches_holdout():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2023-12-27", "2023-12-28", "2023-12-29"]),
        "outcome_end": pd.to_datetime(["2023-12-29", "2024-01-02", "2024-01-03"]),
    })
    kept = splits.select(df, "dev", dev_start=pd.Timestamp("2015-07-01"))
    assert list(kept["date"].dt.strftime("%Y-%m-%d")) == ["2023-12-27"]


def test_calibration_factor_uses_only_known_rows_and_scales_variance():
    from core.models import Calibrated, EWMA
    from core.models.base import make_infoset
    from core.models.calibration import calibration_factor
    y = np.array([0.01, -0.02, 0.03, 0.5])  # last value is the future and must be ignored
    proxy = np.array([1e-4, 2e-4, 5e-4, 1e-4])
    Z = np.ones((4, 5))
    info = make_infoset(3, Z, np.zeros(4), proxy, y)  # decision row 3 sees rows 0..2
    assert np.isclose(calibration_factor(info), (0.01**2 + 0.02**2 + 0.03**2) / 8e-4)
    raw = EWMA(init_n=3).forecast(make_infoset(3, Z, np.zeros(4), proxy, y))
    cal = Calibrated(EWMA(init_n=3)).forecast(info)
    assert np.isclose(cal.var, raw.var * calibration_factor(info))


def test_turnover_rules_are_causal_and_do_what_they_say():
    rng = np.random.default_rng(5)
    var = np.exp(np.log(1e-4) + 0.5 * rng.standard_normal(200))
    base = backtest.BacktestConfig(sigma_star=0.01)
    w0 = backtest.positions(var, base)
    w3 = backtest.positions(var, backtest.BacktestConfig(sigma_star=0.01, rebalance_every=5))
    changes3 = np.flatnonzero(np.diff(np.r_[0.0, w3]) != 0)
    assert all(k % 5 == 0 for k in changes3)  # only trades on every 5th decision
    w1 = backtest.positions(var, backtest.BacktestConfig(sigma_star=0.01, smooth_alpha=0.2))
    assert np.abs(np.diff(w1)).sum() < np.abs(np.diff(w0)).sum()  # smoothing trades less
    # causality: changing the last forecast never changes earlier positions
    var2 = var.copy(); var2[-1] *= 50
    for cfg in (base, backtest.BacktestConfig(sigma_star=0.01, smooth_alpha=0.2),
                backtest.BacktestConfig(sigma_star=0.01, rebalance_every=5)):
        assert np.allclose(backtest.positions(var, cfg)[:-1], backtest.positions(var2, cfg)[:-1])
