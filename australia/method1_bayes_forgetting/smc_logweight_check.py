"""Reproduction check of the log-weight in Menictas, Oates & Wand (2025),
Algorithm 4/6 (printed version drops the particle-dependent term -x^2/(2 sigma^2)).

Runs the Normal-error SMC (lam = 1, +US+IV regressors) on the WARM-UP data only
(2013-07 .. 2015-06, no evaluation data) twice: with the correct incremental
log-weight and with the printed one. Compares both with the exact closed-form
posterior (BayesHAR). Output: results/smc_logweight_check.csv and a printout.

    python australia/method1_bayes_forgetting/smc_logweight_check.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from australia import au_vix, data, us_signal  # noqa: E402
from core import features  # noqa: E402
from core.models.bayes_har import BayesHAR  # noqa: E402
from core.models.smc import SMCHAR  # noqa: E402


def main() -> None:
    raw, _ = data.load_prices("datanalysis")
    p, _ = data.clean(raw, last_day=data.last_complete_day())
    z = us_signal.overnight_signal(p.index, us_signal.load_us_close())
    iv = au_vix.implied_log_variance(p.index, au_vix.load_axvi())[0]
    f = features.build(p, overnight=z, implied=iv)
    cols = features.REGRESSORS + features.US_REGRESSORS + features.IV_REGRESSORS
    # only pairs whose target is realised inside the warm-up
    nd2 = pd.Series(f.index, index=f.index).shift(-2)
    w = f.loc[nd2 <= data.WARMUP_END, cols + ["x_next"]].dropna()
    Z, x = w[cols].to_numpy(), w["x_next"].to_numpy()
    print(f"Warm-up pairs: {len(x)}; mean x = {x.mean():.2f} (|x|/sigma is large, the regime where the typo matters)")

    exact = BayesHAR(1.0, k=len(cols))
    for zi, xi in zip(Z, x):
        exact.update(zi, xi)
    m, Lam, a, b = exact.posterior()
    rows = [{"method": "closed form (exact)", "intercept": m[0], "sigma": np.sqrt(b / (a - 1)),
             "min_ESS": np.nan, "resample_moves": np.nan, "sd_log_sigma2": np.nan}]
    for typo in (False, True):
        smc = SMCHAR(1.0, dist="normal", n_particles=4000, seed=12345, typo_logweight=typo)
        for zi, xi in zip(Z, x):
            smc.update(zi, xi)
        _, wts = smc._ess()
        beta, s2, _ = smc._split(smc.u)
        rows.append({
            "method": "SMC, printed log-weight (typo)" if typo else "SMC, corrected log-weight",
            "intercept": wts @ beta[:, 0], "sigma": wts @ np.sqrt(s2),
            "min_ESS": min(smc.ess_path), "resample_moves": smc.n_resample,
            "sd_log_sigma2": float(np.sqrt(wts @ (np.log(s2) - wts @ np.log(s2)) ** 2)),
        })
    out = pd.DataFrame(rows)
    pd.set_option("display.width", 200, "display.float_format", "{:.4f}".format)
    print(out.to_string(index=False))
    out.to_csv(HERE / "results" / "smc_logweight_check.csv", index=False)


if __name__ == "__main__":
    main()
