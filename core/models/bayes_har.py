"""Bayesian HAR with a conjugate Normal-Inverse-Gamma prior and stabilized forgetting.

Model for the log variance proxy (x = target, z = regressors of core.features):

    x = z' beta + eps,   eps ~ N(0, sigma^2)
    prior: beta | sigma^2 ~ N(m0, sigma^2 V0),   sigma^2 ~ InvGamma(a0, b0)

Stabilized (exponential) forgetting, with the prior NOT discounted:

    post_n(beta, sigma^2)  propto  prior(beta, sigma^2) * prod_{i<=n} p(x_i | z_i, beta, sigma^2) ^ (lam^(n-i))

Because the likelihood is Gaussian, raising it to a power only rescales its
sufficient statistics, so the posterior stays Normal-Inverse-Gamma with

    S_zz <- lam*S_zz + z z'      S_zx <- lam*S_zx + z x
    S_xx <- lam*S_xx + x^2       S_n  <- lam*S_n  + 1

    Lambda_n = V0^{-1} + S_zz                    (posterior precision, up to sigma^2)
    m_n      = Lambda_n^{-1} (V0^{-1} m0 + S_zx)
    a_n      = a0 + S_n / 2
    b_n      = b0 + (S_xx + m0' V0^{-1} m0 - m_n' Lambda_n m_n) / 2

lam = 1 is ordinary Bayesian regression on all data; lam < 1 keeps an effective
memory of about 1/(1-lam) days. The prior is added once, never discounted, so
the posterior always stays proper (PROPOSALS AU-A; Kulhavy & Zarrop 1993).

Posterior predictive for a new x with regressors z (Student-t):

    x | data ~ t_{2 a_n}( z' m_n,  (b_n / a_n) (1 + z' Lambda_n^{-1} z) )

Reading: MIT 18.05 class 15 (conjugate priors) for the 1-D version; BDA3 ch. 14
or Murphy (2007) "Conjugate Bayesian analysis of the Gaussian distribution" §9
for the regression version used here.
"""

from __future__ import annotations

import numpy as np

from core.models.base import Forecast, InfoSet, mixture_from_logvar


class BayesHAR:
    def __init__(
        self,
        lam: float = 1.0,
        us: bool = False,
        iv: bool = False,
        k: int | None = None,
        prior_var: float = 100.0,
        a0: float = 2.0,
        b0: float = 1.0,
        min_obs: int = 250,
        base_k: int = 5,
    ):
        if not 0.0 < lam <= 1.0:
            raise ValueError("lam must be in (0, 1]")
        self.lam, self.min_obs = lam, min_obs
        if iv and not us:
            raise ValueError("iv=True requires us=True (column order: base, US, IV)")
        if k is None:
            k = base_k + 2 * us + iv  # first k columns of InfoSet.Z (base, + zabs, zneg, + iv)
        self.k = k
        self.name = f"BayesHAR(lam={lam})" + ("+US" if us else "") + ("+IV" if iv else "")
        self.m0 = np.zeros(k)
        self.P0 = np.eye(k) / prior_var  # V0^{-1}
        self.a0, self.b0 = a0, b0
        # discounted sufficient statistics of the data (prior kept separately)
        self.Szz = np.zeros((k, k))
        self.Szx = np.zeros(k)
        self.Sxx = 0.0
        self.Sn = 0.0
        self.n_obs = 0  # undiscounted count, only for the min_obs check
        self._seen = 0  # number of InfoSet.target rows already absorbed

    # ----- learning ---------------------------------------------------------
    def update(self, z: np.ndarray, x: float) -> None:
        """Absorb one (regressors, target) pair: discount old statistics, add new."""
        lam = self.lam
        self.Szz = lam * self.Szz + np.outer(z, z)
        self.Szx = lam * self.Szx + z * x
        self.Sxx = lam * self.Sxx + x * x
        self.Sn = lam * self.Sn + 1.0
        self.n_obs += 1

    def posterior(self) -> tuple[np.ndarray, np.ndarray, float, float]:
        """(m_n, Lambda_n, a_n, b_n) of the current NIG posterior."""
        Lam = self.P0 + self.Szz
        rhs = self.P0 @ self.m0 + self.Szx
        m = np.linalg.solve(Lam, rhs)
        a = self.a0 + 0.5 * self.Sn
        b = self.b0 + 0.5 * (self.Sxx + self.m0 @ self.P0 @ self.m0 - m @ Lam @ m)
        return m, Lam, a, max(b, 1e-12)

    def predictive(self, z: np.ndarray) -> tuple[float, float, float]:
        """(loc, scale, df) of the Student-t predictive for x given regressors z."""
        m, Lam, a, b = self.posterior()
        loc = float(z @ m)
        scale = float(np.sqrt(b / a * (1.0 + z @ np.linalg.solve(Lam, z))))
        return loc, scale, 2.0 * a

    # ----- walk-forward interface ------------------------------------------
    def forecast(self, info: InfoSet) -> Forecast:
        tgt, Z = info.target, info.Z
        k = self.k
        for j in range(self._seen, len(tgt)):
            if np.isfinite(tgt[j]) and np.isfinite(Z[j, :k]).all():
                self.update(Z[j, :k], tgt[j])
        self._seen = len(tgt)
        if self.n_obs < self.min_obs:
            raise ValueError(f"{self.name}: only {self.n_obs} training pairs")
        loc, scale, df = self.predictive(info.Z[info.i, :k])
        return mixture_from_logvar(loc, scale, df)
