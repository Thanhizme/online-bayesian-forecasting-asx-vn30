"""Variance calibration for proxy-based forecasters (trial 4).

Models that learn from the variance proxy (EWMA, HAR, BayesHAR) inherit its
bias: on STW (dev 2013-2023) mean(y^2)/mean(proxy) = 1.17. `Calibrated(model)` multiplies
the model's forecast variance(s) by

    c_i = sum_{s < i} y_s^2 / sum_{s < i} proxy_s

computed from every return and proxy already known at decision row i (expanding,
from the start of the sample). Both y_s and proxy_s for s <= i-1 are known at the
open of day i, i.e. before decision i.
"""

from __future__ import annotations

import numpy as np

from core.models.base import Forecast, InfoSet, NormalForecast, NormalMixtureForecast


def calibration_factor(info: InfoSet) -> float:
    y, p = info.y, info.proxy
    ok = np.isfinite(y) & np.isfinite(p)
    return float(np.sum(y[ok] ** 2) / np.sum(p[ok]))


class Calibrated:
    def __init__(self, model):
        self.model = model
        self.name = model.name + "+cal"
        self.last_factor = np.nan

    def forecast(self, info: InfoSet) -> Forecast:
        fc = self.model.forecast(info)
        c = calibration_factor(info)
        self.last_factor = c
        if isinstance(fc, NormalMixtureForecast):
            return NormalMixtureForecast(fc.v * c)
        if isinstance(fc, NormalForecast):
            return NormalForecast(fc.var * c)
        raise TypeError(f"cannot calibrate {type(fc).__name__}")
