"""Baseline volatility forecasters: EWMA, HAR by OLS, GARCH(1,1)-t."""

from __future__ import annotations

import warnings

import numpy as np

from core.models.base import (
    Forecast,
    InfoSet,
    NormalForecast,
    StudentTForecast,
    mixture_from_logvar,
)


class EWMA:
    """RiskMetrics: h <- lam*h + (1-lam)*proxy_{t-1}. Forecast N(0, h) for y_{t+1}."""

    def __init__(self, lam: float = 0.94, init_n: int = 22):
        self.lam, self.init_n = lam, init_n
        self.name = f"EWMA({lam})"
        self._h = None
        self._seen = 0

    def forecast(self, info: InfoSet) -> Forecast:
        p = info.proxy
        if self._h is None:
            self._h = float(np.nanmean(p[: self.init_n]))
            self._seen = self.init_n
        for s in range(self._seen, len(p)):
            self._h = self.lam * self._h + (1 - self.lam) * p[s]
        self._seen = len(p)
        return NormalForecast(self._h)


class HAROLS:
    """HAR on log variance proxy, refit by OLS every day on all known pairs
    (window=None) or the last `window` pairs. Predictive for x is Normal with
    the classical prediction variance s^2 (1 + z'(X'X)^{-1} z); the return
    density is the normal scale mixture over that predictive."""

    def __init__(self, window: int | None = None, min_obs: int = 250, us: bool = False, iv: bool = False,
                 base_k: int = 5):
        if iv and not us:
            raise ValueError("iv=True requires us=True (column order: base, US, IV)")
        self.window, self.min_obs = window, min_obs
        self.k = base_k + 2 * us + iv  # first k columns of InfoSet.Z (base_k=4 for close-to-close data)
        self.name = "HAR-OLS" + ("" if window is None else f"(roll {window})") + ("+US" if us else "") + ("+IV" if iv else "")

    def forecast(self, info: InfoSet) -> Forecast:
        n = len(info.target)
        X, yv = info.Z[:n, : self.k], info.target
        ok = np.isfinite(yv) & np.isfinite(X).all(axis=1)
        X, yv = X[ok], yv[ok]
        if self.window is not None:
            X, yv = X[-self.window :], yv[-self.window :]
        if len(yv) < self.min_obs:
            raise ValueError(f"{self.name}: only {len(yv)} training pairs")
        beta, *_ = np.linalg.lstsq(X, yv, rcond=None)
        resid = yv - X @ beta
        s2 = resid @ resid / (len(yv) - X.shape[1])
        z = info.Z[info.i, : self.k]
        XtX_inv = np.linalg.inv(X.T @ X)
        scale = np.sqrt(s2 * (1.0 + z @ XtX_inv @ z))
        return mixture_from_logvar(float(z @ beta), float(scale))


class GARCHt:
    """GARCH(1,1) with standardized Student-t errors on open-to-open returns.

    Refit by MLE (arch package) every `refit_every` decisions on all known
    returns; between refits the variance is rolled forward with fixed
    parameters. Known returns end at y_{t-1}, so y_{t+1} is a 2-step forecast:
        h_t     = omega + alpha*y_{t-1}^2 + beta*h_{t-1}
        h_{t+1} = omega + (alpha+beta)*h_t
    """

    SCALE = 100.0  # arch is numerically happier with percent returns

    def __init__(self, refit_every: int = 21, min_obs: int = 500):
        self.refit_every, self.min_obs = refit_every, min_obs
        self.name = "GARCH(1,1)-t"
        self._params = None
        self._last_fit = -(10**9)
        self._h = None  # variance of y_s (percent^2) for the last processed s
        self._seen = 0  # number of returns folded into _h

    def _fit(self, y: np.ndarray) -> None:
        from arch import arch_model

        am = arch_model(y * self.SCALE, mean="Zero", vol="GARCH", p=1, q=1, dist="t")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = am.fit(disp="off")
        self._params = res.params[["omega", "alpha[1]", "beta[1]", "nu"]].to_numpy(float)
        cv = res.conditional_volatility
        # cv[s] is the variance of y_s given y_{<s}; fold in the last return.
        om, a, b, _ = self._params
        self._h = om + a * (y[-1] * self.SCALE) ** 2 + b * cv[-1] ** 2  # variance of y_t
        self._seen = len(y)

    def forecast(self, info: InfoSet) -> Forecast:
        y = info.y
        y = y[np.isfinite(y)]
        if len(y) < self.min_obs:
            raise ValueError(f"{self.name}: only {len(y)} returns")
        if self._params is None or info.i - self._last_fit >= self.refit_every:
            self._fit(y)
            self._last_fit = info.i
        else:
            om, a, b, _ = self._params
            for s in range(self._seen, len(y)):
                self._h = om + a * (y[s] * self.SCALE) ** 2 + b * self._h
            self._seen = len(y)
        om, a, b, nu = self._params
        h_next = om + (a + b) * self._h
        return StudentTForecast(h_next / self.SCALE**2, nu)
