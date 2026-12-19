"""Alignment of the US overnight signal with ASX trading dates."""

import numpy as np
import pandas as pd

from australia.us_signal import overnight_signal
from core import features


def _us(closes: dict) -> pd.Series:
    return pd.Series(closes, dtype=float).rename(index=pd.Timestamp).sort_index()


# US closes; log returns: Thu 2021-06-10 -> Fri 06-11: ln(101/100), Fri -> Mon 06-14: ln(103/101), Mon -> Tue: ln(104/103)
US = _us({"2021-06-10": 100.0, "2021-06-11": 101.0, "2021-06-14": 103.0, "2021-06-15": 104.0})


def test_monday_gets_us_friday_session():
    asx = pd.DatetimeIndex(["2021-06-11", "2021-06-15"])  # ASX closed Mon 14 June 2021 (holiday)
    z = overnight_signal(asx, US)
    # Tue 15 June: new US sessions since ASX Fri 11 June open: US Fri 11 + US Mon 14
    assert np.isclose(z["2021-06-15"], np.log(103 / 100))
    assert np.isnan(z["2021-06-11"])  # first ASX date has no previous open


def test_plain_weekday_and_weekend():
    asx = pd.DatetimeIndex(["2021-06-10", "2021-06-11", "2021-06-14", "2021-06-15"])
    z = overnight_signal(asx, US)
    assert np.isnan(z["2021-06-11"])  # needs the US Thu 10 June return, not computable (first close in toy data)
    assert np.isclose(z["2021-06-14"], np.log(101 / 100))  # Monday <- US Friday
    assert np.isclose(z["2021-06-15"], np.log(103 / 101))  # Tuesday <- US Monday
    # US session of D itself (Tue 15) must never be used for D
    assert not np.isclose(z["2021-06-15"], np.log(104 / 103))


def test_us_holiday_gives_zero():
    us = _us({"2021-07-01": 100.0, "2021-07-02": 101.0, "2021-07-06": 102.0})  # US closed Mon 5 July
    asx = pd.DatetimeIndex(["2021-07-05", "2021-07-06"])
    z = overnight_signal(asx, us)
    assert np.isclose(z["2021-07-06"], 0.0)  # US Fri 2 July was already known before ASX Mon 5 July


def test_features_put_next_day_signal_on_row_t(prices):
    z = pd.Series(np.arange(len(prices), dtype=float), index=prices.index)
    f = features.build(prices, overnight=z)
    t = 100
    assert f["z"].iloc[t] == z.iloc[t + 1]  # decision for row t is made before open_{t+1}
    assert f["zneg"].iloc[t] == max(-z.iloc[t + 1], 0.0)
    assert np.isnan(f["z"].iloc[-1])
