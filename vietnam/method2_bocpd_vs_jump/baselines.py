"""Baseline density forecasts of y_{t+2} from information up to day t: EWMA (N, t) and GARCH(1,1)-t.

All in percent units (variance in percent^2); the caller adds log(100) to log scores.
Index convention: position t of every output array is the forecast MADE at day t for y_{t+2}.
"""

from __future__ import annotations

import warnings

import numpy as np
from numba import njit
from scipy.special import gammaln

LAM_EWMA = 0.94
N_INIT_EWMA = 22
NU = 5.0
LOG2PI = np.log(2 * np.pi)


@njit(cache=True)
def _ewma(y2, lam, n0):
    T = y2.shape[0]
    h = np.full(T, np.nan)
    if T < n0:
        return h
    s = 0.0
    for t in range(n0):
        s += y2[t]
    h[n0 - 1] = s / n0
    for t in range(n0, T):
        h[t] = lam * h[t - 1] + (1.0 - lam) * y2[t]
    return h


def ewma_var(y: np.ndarray, lam: float = LAM_EWMA, n0: int = N_INIT_EWMA) -> np.ndarray:
    """F[t] = variance forecast of y_{t+2} given y_{0..t}: h_t = lam h_{t-1} + (1-lam) y_t^2, F = h_{t+1} = h_{t+2}
    (PLAN 8.9): F[t] is the recursion value updated with y_t; first value (t = n0-1) is the mean of y^2 over n0 days."""
    return _ewma(np.asarray(y, float) ** 2, lam, n0)


def logpdf_normal(y: np.ndarray, var: np.ndarray) -> np.ndarray:
    return -0.5 * (LOG2PI + np.log(var) + np.asarray(y) ** 2 / var)


def logpdf_t_var(y: np.ndarray, var: np.ndarray, nu: np.ndarray | float = NU) -> np.ndarray:
    """Student-t log density with mean 0 and VARIANCE `var` (scale^2 = var (nu-2)/nu)."""
    nu = np.asarray(nu, float)
    sc2 = var * (nu - 2.0) / nu
    z2 = np.asarray(y) ** 2 / sc2
    c = gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * np.log(nu * np.pi)
    return c - 0.5 * np.log(sc2) - 0.5 * (nu + 1) * np.log1p(z2 / nu)


def _fixed_nu_dist(nu: float, tol: float = 1e-6):
    """arch StudentsT with the shape parameter squeezed into [nu - tol, nu + tol] (bounds, constraints, start)."""
    from arch.univariate.distribution import StudentsT

    class FixedNuT(StudentsT):
        def bounds(self, resids):
            return [(nu - tol, nu + tol)]

        def starting_values(self, std_resid):
            return np.array([nu])

        def constraints(self):
            return np.array([[1.0], [-1.0]]), np.array([nu - tol, -(nu + tol)])

    return FixedNuT()


def garch_run(y: np.ndarray, min_obs: int = 500, refit: int = 21, nu_fixed: float | None = None) -> dict:
    """GARCH(1,1) with t innovations, zero mean, expanding window, refit every `refit` days (anchored at min_obs-1).

    nu_fixed=None: nu estimated (GARCH-t). nu_fixed=5.0: a TRUE refit of omega, alpha, beta with nu held at 5
    (GARCH-t5; the shape parameter is squeezed into [5-1e-6, 5+1e-6]), not a rescoring of the GARCH-t variance.
    Keys: var2 (T; variance forecast of y_{t+2} made at t, NaN before the first fit), nu (T; dof in force),
    n_fail (refits that failed and kept the previous parameters), n_nonconv (fits whose optimiser flag was not 0,
    counted whether or not the fit was then used), fits (list of dicts r, omega, alpha, beta, nu, flag, used).
    Variance recursion between refits: V1 = w + a y_t^2 + b H_t, V2 = w + (a+b) V1, H_{t+1} = V1.
    """
    from arch import arch_model

    y = np.asarray(y, float)
    T = len(y)
    var2 = np.full(T, np.nan)
    nu_t = np.full(T, np.nan)
    par = None
    H = np.nan
    n_fail = n_nonconv = 0
    fits = []
    for r in range(min_obs - 1, T, refit):
        used, flag = True, -1
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                am = arch_model(y[: r + 1], mean="Zero", vol="GARCH", p=1, q=1, dist="t", rescale=False)
                if nu_fixed is not None:
                    am.distribution = _fixed_nu_dist(nu_fixed)
                res = am.fit(disp="off", show_warning=False)
            flag = int(res.convergence_flag)
            n_nonconv += flag != 0
            p = res.params
            cand = (float(p["omega"]), float(p["alpha[1]"]), float(p["beta[1]"]), float(p["nu"]))
            if not np.all(np.isfinite(cand)) or cand[1] + cand[2] >= 1.0 or cand[3] <= 2.0:
                raise ValueError("unusable GARCH fit")
            par = cand
            H = float(res.conditional_volatility[-1] ** 2)
        except Exception:
            n_fail += 1
            used = False
            if par is None:
                raise
            # keep the old parameters; H already holds the recursion value for day r
        om, al, be, nu = par
        fits.append({"r": r, "omega": om, "alpha": al, "beta": be, "nu": nu, "flag": flag, "used": used})
        for t in range(r, min(r + refit, T)):
            v1 = om + al * y[t] ** 2 + be * H
            var2[t] = om + (al + be) * v1
            nu_t[t] = nu
            H = v1
    return {"var2": var2, "nu": nu_t, "n_fail": n_fail, "n_nonconv": int(n_nonconv), "fits": fits}
