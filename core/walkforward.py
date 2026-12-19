"""One-step-ahead walk-forward: at every decision row, each model sees only its InfoSet."""

from __future__ import annotations

import numpy as np
import pandas as pd

from core.features import IV_REGRESSORS, REGRESSORS, US_REGRESSORS
from core.models.base import make_infoset


def run(
    models: list, f: pd.DataFrame, start: str | pd.Timestamp, end: str | pd.Timestamp | None = None
) -> pd.DataFrame:
    """Run every model from the first row on/after `start` to the last row on/before
    `end` (default: last row whose outcome y_{t+1} is known). Returns a long table with one row per (date, model):
    var (forecast variance of y_{t+1}), logscore, pit, y_next, proxy_next, and
    outcome_end (date of the open at which the scored holding period ends).

    Outcomes (y_next, proxy_next) are used only for scoring after the forecast
    is made; they are never passed to a model.
    """
    cols = [c for c in REGRESSORS if c in f.columns] + [c for c in US_REGRESSORS + IV_REGRESSORS if c in f.columns]
    Z = f[cols].to_numpy(float)  # models use the first k columns (5 base, 7 +US, 8 +US+IV; 4 base without g)
    x_next = f["x_next"].to_numpy(float)
    proxy = f["proxy"].to_numpy(float)
    y = f["y"].to_numpy(float)
    y_next = f["y_next"].to_numpy(float)
    proxy_next = f["proxy_next"].to_numpy(float)

    # the outcome of row i (y_{t+1}) ends at the open of row i+2: used to purge split boundaries
    outcome_end = pd.Series(f.index, index=f.index).shift(-2).to_numpy()

    i0 = int(np.searchsorted(f.index.values, np.datetime64(pd.Timestamp(start))))
    last = int(np.where(np.isfinite(y_next))[0].max())
    if end is not None:
        last = min(last, int(np.searchsorted(f.index.values, np.datetime64(pd.Timestamp(end)), side="right")) - 1)
    rows = []
    for i in range(i0, last + 1):
        info = make_infoset(i, Z, x_next, proxy, y)
        for m in models:
            fc = m.forecast(info)
            rows.append(
                (f.index[i], outcome_end[i], m.name, fc.var, fc.logpdf(y_next[i]), fc.cdf(y_next[i]), y_next[i], proxy_next[i])
            )
    cols = ["date", "outcome_end", "model", "var", "logscore", "pit", "y_next", "proxy_next"]
    return pd.DataFrame(rows, columns=cols)
