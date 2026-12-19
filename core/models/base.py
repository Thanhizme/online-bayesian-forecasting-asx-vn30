"""Shared types: the information set a model may see, and the forecast it returns.

Look-ahead protection lives here: a model never receives the full data table.
At decision row i it gets an InfoSet holding only what is known at the decision
time of row i: the evening of day i, or, when US/A-VIX regressors are used, the
morning of day i+1 before its opening auction (see core.features for the timeline).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats

from core.features import TARGET_DELAY

# Quantile grid used to turn a predictive distribution of the log variance x
# into a return density (a scale mixture of normals). Midpoints of K equal bins;
# the extreme 0.25% in each tail of x is truncated.
GRID_K = 200
GRID_U = (np.arange(GRID_K) + 0.5) / GRID_K * 0.995 + 0.0025


@dataclass(frozen=True)
class InfoSet:
    """Everything a model may use at the decision time of row i."""

    i: int
    Z: np.ndarray  # regressors, rows 0..i            shape (i+1, k)
    target: np.ndarray  # x_next, rows 0..i-TARGET_DELAY (known targets)
    proxy: np.ndarray  # variance proxy, rows 0..i-1
    y: np.ndarray  # open-to-open log returns, rows 0..i-1


def make_infoset(i: int, Z: np.ndarray, x_next: np.ndarray, proxy: np.ndarray, y: np.ndarray) -> InfoSet:
    def ro(a):
        v = a.view()
        v.flags.writeable = False
        return v

    return InfoSet(
        i=i,
        Z=ro(Z[: i + 1]),
        target=ro(x_next[: max(i - TARGET_DELAY + 1, 0)]),
        proxy=ro(proxy[:i]),
        y=ro(y[:i]),
    )


class Forecast:
    """Predictive distribution of next period's return y_{t+1} (zero mean)."""

    var: float  # predictive variance, used for volatility targeting

    def logpdf(self, r: float) -> float:
        raise NotImplementedError

    def cdf(self, r: float) -> float:
        raise NotImplementedError


class NormalForecast(Forecast):
    def __init__(self, var: float):
        self.var = float(var)

    def logpdf(self, r):
        return float(stats.norm.logpdf(r, scale=np.sqrt(self.var)))

    def cdf(self, r):
        return float(stats.norm.cdf(r, scale=np.sqrt(self.var)))


class StudentTForecast(Forecast):
    """Standardized Student-t scaled to have variance `var` (needs nu > 2)."""

    def __init__(self, var: float, nu: float):
        self.var, self.nu = float(var), float(nu)
        self._scale = np.sqrt(var * (nu - 2.0) / nu)

    def logpdf(self, r):
        return float(stats.t.logpdf(r, df=self.nu, scale=self._scale))

    def cdf(self, r):
        return float(stats.t.cdf(r, df=self.nu, scale=self._scale))


class NormalMixtureForecast(Forecast):
    """r ~ N(0, v) with v = exp(x) and x drawn from a predictive distribution,
    discretised on the quantile grid: p(r) = mean_k N(r; 0, v_k)."""

    def __init__(self, variances: np.ndarray):
        self.v = np.asarray(variances, float)
        self.var = float(self.v.mean())

    def logpdf(self, r):
        lp = -0.5 * (np.log(2 * np.pi * self.v) + r * r / self.v)
        m = lp.max()
        return float(m + np.log(np.mean(np.exp(lp - m))))

    def cdf(self, r):
        return float(np.mean(stats.norm.cdf(r / np.sqrt(self.v))))


def mixture_from_logvar(loc: float, scale: float, df: float | None = None) -> NormalMixtureForecast:
    """Return-density forecast from a predictive for x = log variance that is
    Normal(loc, scale^2) (df=None) or Student-t_df(loc, scale)."""
    q = stats.norm.ppf(GRID_U) if df is None else stats.t.ppf(GRID_U, df)
    return NormalMixtureForecast(np.exp(loc + scale * q))
