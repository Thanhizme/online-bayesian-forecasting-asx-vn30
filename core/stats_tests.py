"""Forecast comparison tests: Diebold-Mariano (with HAC variance and the
Harvey-Leybourne-Newbold small-sample correction) and Holm's multiple-testing
adjustment.

DM test (Diebold & Mariano 1995): for a loss (or score) differential d_t between
two forecasts, test H0: E[d_t] = 0 with
    DM = mean(d) / sqrt( LRV(d) / T ),
where LRV is the Newey-West long-run variance with Bartlett weights. HLN (1997)
multiply DM by sqrt((T + 1 - 2h + h(h-1)/T) / T) and use a t(T-1) reference;
here the horizon is h = 1 (one holding period per forecast).
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def newey_west_lag(T: int) -> int:
    """Rule of thumb floor(4 (T/100)^(2/9))."""
    return int(np.floor(4 * (T / 100.0) ** (2.0 / 9.0)))


def long_run_variance(d: np.ndarray, lag: int) -> float:
    d = np.asarray(d, float) - np.mean(d)
    T = len(d)
    lrv = d @ d / T
    for k in range(1, lag + 1):
        w = 1.0 - k / (lag + 1.0)
        lrv += 2.0 * w * (d[k:] @ d[:-k]) / T
    return float(lrv)


def dm_test(d: np.ndarray, lag: int | None = None, h: int = 1) -> dict:
    """Two-sided DM test of mean(d) = 0. Positive mean(d) favours the first model
    when d = score_A - score_B (score: higher is better)."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    T = len(d)
    lag = newey_west_lag(T) if lag is None else lag
    se = np.sqrt(long_run_variance(d, lag) / T)
    dm = d.mean() / se
    hln = np.sqrt((T + 1 - 2 * h + h * (h - 1) / T) / T)
    stat = dm * hln
    p = 2 * stats.t.sf(abs(stat), df=T - 1)
    return {"T": T, "lag": lag, "mean_diff": float(d.mean()), "se": float(se), "stat": float(stat), "p": float(p)}


def holm(pvalues: list[float] | np.ndarray) -> np.ndarray:
    """Holm-Bonferroni adjusted p-values (family-wise error control)."""
    p = np.asarray(pvalues, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adj[idx] = min(1.0, running)
    return adj
