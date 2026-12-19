"""Forecast evaluation: log score (primary), QLIKE against the proxy, PIT coverage."""

from __future__ import annotations

import numpy as np
import pandas as pd


def qlike(proxy: np.ndarray, var: np.ndarray) -> np.ndarray:
    """Patton (2011) QLIKE loss, robust to noise in the proxy: p/h - log(p/h) - 1.
    Lower is better; zero iff h == p. Days with proxy <= 0 are skipped (NaN)."""
    p = np.asarray(proxy, float)
    h = np.asarray(var, float)
    ratio = np.where(p > 0, p / h, np.nan)
    return ratio - np.log(ratio) - 1.0


def summarize(fc: pd.DataFrame) -> pd.DataFrame:
    """One row per model. logscore: mean daily log predictive density of y_{t+1}
    (higher is better). cover90: share of days with PIT in (0.05, 0.95), ideal 0.90."""
    out = []
    for name, g in fc.groupby("model", sort=False):
        out.append(
            {
                "model": name,
                "n": len(g),
                "logscore": g["logscore"].mean(),
                "qlike": np.nanmean(qlike(g["proxy_next"], g["var"])),
                "cover90": ((g["pit"] > 0.05) & (g["pit"] < 0.95)).mean(),
                "mean_vol_ann": np.sqrt(g["var"] * 252).mean(),
            }
        )
    return pd.DataFrame(out).set_index("model")
