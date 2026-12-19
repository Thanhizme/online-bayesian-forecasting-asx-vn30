"""Long/cash signals (1 = long, 0 = cash). The weight at index t is decided with information up to day t only
and earns y_{t+2}. Shared by the real-data run and the simulation."""

from __future__ import annotations

import numpy as np
import pandas as pd

from core import backtest
from vietnam.method2_bocpd_vs_jump import baselines, bocpd, hmm, jump


def hmm_signal(p_high: np.ndarray, window: int = 10) -> np.ndarray:
    """Cash when the causal `window`-day mean of the filtered high-variance probability exceeds 0.5 (PLAN 8.12).
    NaN before the first HMM fit -> long."""
    p = pd.Series(p_high).rolling(window, min_periods=1).mean().to_numpy()
    return np.where(np.nan_to_num(p, nan=0.0) > 0.5, 0.0, 1.0)


def lag_weights(w: np.ndarray, k: int) -> np.ndarray:
    """Execute k days later: w'[t] = w[t-k]; cash for the first k days."""
    if k == 0:
        return np.asarray(w, float).copy()
    return np.r_[np.zeros(k), np.asarray(w, float)[:-k]]


def switches_per_year(w: np.ndarray, days_per_year: float = 252.0) -> float:
    """Number of position changes per year, counting the entry from cash (the first day's weight vs 0)."""
    w = np.asarray(w, float)
    return float((np.abs(np.diff(np.r_[0.0, w])) > 1e-12).sum() / (len(w) / days_per_year))


def vol_target_weights(ewma_var_pct2: np.ndarray, sigma_star: float, band: float = 0.05) -> np.ndarray:
    """w = min(1, sigma*/sigma_hat) with an EWMA forecast and a 5% no-trade band (core.backtest.positions).
    The first days without forecast (NaN) are held in cash."""
    v = np.asarray(ewma_var_pct2, float) / 1e4
    ok = ~np.isnan(v)
    w = np.zeros(len(v))
    cfg = backtest.BacktestConfig(sigma_star=sigma_star, band=band)
    w[ok] = backtest.positions(v[ok], cfg)
    return w


def month_start_days(dates: pd.DatetimeIndex, first: int) -> list[int]:
    """First index of each calendar month among indices >= first (first itself counts as a month start)."""
    ym = dates.year * 12 + dates.month
    out = [first]
    for t in range(first + 1, len(dates)):
        if ym[t] != ym[t - 1]:
            out.append(t)
    return out


def jm_all(y: np.ndarray, month_starts: list[int], t_end: int, with_cv: bool = True) -> dict:
    """JM signals on the real data: JM-fix (lambda 50), JM-vol (lambda 50) and, optionally, JM-CV."""
    X3 = jump.sortino_features(y)
    out = {}
    fix = jump.jm_path(y, X3, jump.LAM_FIX, "mean")
    out["JM-fix"] = fix["w"]
    vol = jump.jm_path(y, jump.vol_feature(y), jump.LAM_FIX, "feat0")
    out["JM-vol"] = vol["w"]
    out["_fits_fix"] = fix["fits"]
    out["_fits_vol"] = vol["fits"]
    if with_cv:
        full = {lam: jump.jm_path(y, X3, lam, "mean") for lam in jump.LAMBDAS}
        paths = {lam: f["w"] for lam, f in full.items()}
        out["_fits_lam"] = {lam: f["fits"] for lam, f in full.items()}
        w, chosen = jump.jm_cv(paths, y, month_starts, t_end, fallback=fix["w"])
        out["JM-CV"] = w
        out["_chosen"] = chosen
        out["_paths"] = paths
    return out
