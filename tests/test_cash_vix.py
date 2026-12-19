import numpy as np
import pandas as pd

from australia.au_vix import implied_log_variance
from australia.rates import cash_return_next
from core import backtest, features


def test_cash_return_covers_next_holding_period():
    dates = pd.DatetimeIndex(["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"])
    tri = pd.Series([100.0, 101.0, 103.0, 106.0], index=dates)
    c = cash_return_next(dates, tri)
    # row 0 = position held open_{1} -> open_{2}: TRI(2024-01-04)/TRI(2024-01-03) - 1
    assert np.isclose(c.iloc[0], 103 / 101 - 1)
    assert np.isclose(c.iloc[1], 106 / 103 - 1)
    assert c.iloc[2:].isna().all()


def test_backtest_cash_leg_and_excess_sharpe():
    cfg = backtest.BacktestConfig(sigma_star=0.01, cost_bps_side=0.0, band=0.0)
    var = np.array([4e-4, 4e-4])  # weight 0.5
    pnl = backtest.run(var, np.log([1.02, 1.00]), cfg, cash_next=np.array([0.001, 0.001]))
    assert np.allclose(pnl["ret"], [0.5 * 0.02 + 0.5 * 0.001, 0.5 * 0.001])
    # all-cash strategy has zero excess return
    flat = backtest.run(None, np.zeros(3), cfg, w=np.zeros(3), cash_next=np.full(3, 0.001))
    assert np.allclose(flat["ret"] - flat["cash"], 0.0)


def test_implied_variance_is_causal_and_robust_to_single_bad_print():
    d = pd.bdate_range("2018-06-01", periods=6)
    vix = pd.Series([12.0, 12.2, 7.39, 12.1, 12.3, 30.0], index=d)  # day 2 = bad print
    iv, _ = implied_log_variance(d, vix)
    level = 100 * np.sqrt(np.exp(iv) * 252)
    assert np.isclose(level.iloc[2], 12.0)  # median(12.0, 12.2, 7.39): bad print ignored
    assert np.isclose(level.iloc[5], 12.3)  # median(12.1, 12.3, 30.0): uses only past + today
    # changing a future value never changes earlier rows
    vix2 = vix.copy()
    vix2.iloc[5] = 99.0
    iv2, _ = implied_log_variance(d, vix2)
    assert np.allclose(iv.iloc[:5], iv2.iloc[:5])


def test_features_put_same_day_implied_on_row_t(prices):
    iv = pd.Series(np.arange(len(prices), dtype=float), index=prices.index)
    f = features.build(prices, implied=iv)
    assert f["iv"].iloc[50] == 50.0
