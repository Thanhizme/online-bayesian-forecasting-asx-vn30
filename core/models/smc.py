"""Online Bayesian HAR by Sequential Monte Carlo (IBIS / resample-move) with
stabilized forgetting, for Normal or Student-t errors (trial 6, tier (c) of AU-A).

Model for the log variance proxy x with regressors z:

    x = z' beta + sigma * eps,    eps ~ N(0, 1)          (dist="normal")
                                   eps ~ t_nu            (dist="t")

Prior (identical to BayesHAR for the Normal case, so the two must agree):
    sigma^2 ~ InvGamma(2, 1),  beta | sigma^2 ~ N(0, 100 sigma^2 I),
    nu - 2 ~ Gamma(shape 2, scale 10)                    (t only)

Target after n observations (power posterior, prior NOT discounted):
    pi_n(theta)  propto  prior(theta) * exp( S_n(theta) ),
    S_n(theta) = sum_{i<=n} lam^(n-i) log p(x_i | theta)   (discounted log-likelihood)

How the algorithm works ("1000 experts"):
 1. Start with N particles theta_j drawn from the prior, equal weights.
 2. New observation x_n: each particle's log-weight increases by
        log p(x_n | theta_j) + (lam - 1) * S_{n-1}(theta_j)
    (the second term "forgets": it shrinks the influence of old data), then
    S_n = lam * S_{n-1} + log p(x_n | theta_j). For lam = 1 this is plain IBIS
    (Chopin 2002). It is the corrected weight of Menictas, Oates & Wand (2025):
    the FULL log density, including the -x^2 / (2 sigma^2) term.
 3. If the effective sample size ESS = 1 / sum(w^2) drops below N/2:
    resample (systematic), then move every particle with a few random-walk
    Metropolis steps that leave pi_n invariant (this needs S_n for the proposed
    theta, i.e. one pass over all stored data).
 4. Forecast: the predictive of the next x is the weighted mixture of the
    particles' Normal / t densities; it is turned into a return density exactly
    like the other models (scale mixture of normals on a quantile grid).

Parameters are moved in unconstrained coordinates u = (beta, log sigma^2, log(nu - 2)).
"""

from __future__ import annotations

import time

import numpy as np
from scipy import special, stats

from core.models.base import GRID_U, Forecast, InfoSet, NormalMixtureForecast

LOG2PI = np.log(2.0 * np.pi)


class SMCHAR:
    def __init__(
        self,
        lam: float = 1.0,
        dist: str = "normal",
        us: bool = True,
        iv: bool = True,
        n_particles: int = 1000,
        ess_frac: float = 0.5,
        n_moves: int = 5,
        prior_var: float = 100.0,
        a0: float = 2.0,
        b0: float = 1.0,
        min_obs: int = 250,
        seed: int = 12345,
        typo_logweight: bool = False,
        base_k: int = 5,
    ):
        if dist not in ("normal", "t"):
            raise ValueError("dist must be 'normal' or 't'")
        if typo_logweight and dist != "normal":
            raise ValueError("the log-weight typo diagnostic is defined for the Normal model")
        self.lam, self.dist, self.N = lam, dist, n_particles
        self.k = base_k + 2 * us + iv
        self.ess_frac, self.n_moves = ess_frac, n_moves
        self.prior_var, self.a0, self.b0 = prior_var, a0, b0
        self.min_obs = min_obs
        self.typo = typo_logweight
        self.rng = np.random.default_rng(seed)
        suffix = ("+US" if us else "") + ("+IV" if iv else "")
        self.name = f"SMC-{'t' if dist == 't' else 'N'}(lam={lam}){suffix}" + ("[typo]" if typo_logweight else "")

        # particles in unconstrained coordinates: [beta (k), log s2, (log(nu-2))]
        d = self.k + 1 + (dist == "t")
        self.d = d
        self.u = self._sample_prior(n_particles)
        self.logw = np.zeros(n_particles)
        self.S = np.zeros(n_particles)  # discounted log-likelihood S_n(theta_j)
        self.X: list[np.ndarray] = []
        self.Y: list[float] = []
        self._seen = 0
        # diagnostics
        self.ess_path: list[float] = []
        self.n_resample = 0
        self.accept_rates: list[float] = []
        self.seconds = 0.0

    # ----- parameter transforms and densities --------------------------------
    def _split(self, u):
        beta = u[:, : self.k]
        s2 = np.exp(u[:, self.k])
        nu = 2.0 + np.exp(u[:, self.k + 1]) if self.dist == "t" else None
        return beta, s2, nu

    def _sample_prior(self, n):
        s2 = 1.0 / self.rng.gamma(self.a0, 1.0 / self.b0, size=n)  # InvGamma(a0, b0)
        beta = self.rng.standard_normal((n, self.k)) * np.sqrt(self.prior_var * s2)[:, None]
        cols = [beta, np.log(s2)[:, None]]
        if self.dist == "t":
            cols.append(np.log(self.rng.gamma(2.0, 10.0, size=n))[:, None])
        return np.hstack(cols)

    def _log_prior(self, u):
        """Log prior density of u (unconstrained), including Jacobians."""
        beta, s2, _ = self._split(u)
        ls2 = u[:, self.k]
        # sigma^2 ~ IG(a0, b0) on log scale: -a0*log s2 - b0/s2 (+ const)
        lp = -self.a0 * ls2 - self.b0 / s2
        lp += -0.5 * self.k * np.log(self.prior_var * s2) - (beta**2).sum(axis=1) / (2.0 * self.prior_var * s2)
        if self.dist == "t":
            v = u[:, self.k + 1]  # log(nu - 2); nu - 2 ~ Gamma(2, scale 10): 2v - exp(v)/10
            lp += 2.0 * v - np.exp(v) / 10.0
        return lp

    def _loglik(self, u, X, y):
        """log p(y_i | theta_j) for all particles j and observations i -> shape (N, n)."""
        beta, s2, nu = self._split(u)
        r = y[None, :] - beta @ X.T  # (N, n)
        if self.dist == "normal":
            return -0.5 * (LOG2PI + np.log(s2)[:, None]) - r**2 / (2.0 * s2[:, None])
        sd = np.sqrt(s2)[:, None]
        nu_ = nu[:, None]
        z = r / sd
        return (
            special.gammaln((nu_ + 1) / 2) - special.gammaln(nu_ / 2) - 0.5 * np.log(nu_ * np.pi) - np.log(sd)
            - (nu_ + 1) / 2 * np.log1p(z**2 / nu_)
        )

    def _discounted_loglik(self, u):
        X, y = np.asarray(self.X), np.asarray(self.Y)
        w = self.lam ** np.arange(len(y) - 1, -1, -1)
        return self._loglik(u, X, y) @ w

    # ----- SMC steps ----------------------------------------------------------
    def _ess(self):
        w = np.exp(self.logw - self.logw.max())
        w /= w.sum()
        return 1.0 / np.sum(w**2), w

    def update(self, z: np.ndarray, x: float) -> None:
        t0 = time.perf_counter()
        ll = self._loglik(self.u, z[None, :], np.array([x]))[:, 0]
        inc = ll + (self.lam - 1.0) * self.S
        if self.typo:  # Menictas-Oates-Wand printed weight: drops -x^2 / (2 sigma^2)
            inc = inc + x**2 / (2.0 * np.exp(self.u[:, self.k]))
        self.logw += inc
        self.S = self.lam * self.S + ll
        self.X.append(np.asarray(z, float))
        self.Y.append(float(x))
        ess, w = self._ess()
        self.ess_path.append(ess)
        if ess < self.ess_frac * self.N:
            self._resample_move(w)
        self.seconds += time.perf_counter() - t0

    def _resample_move(self, w):
        # proposal scale from the weighted particle cloud (before resampling)
        mean = w @ self.u
        cov = (self.u - mean).T @ ((self.u - mean) * w[:, None]) + 1e-10 * np.eye(self.d)
        L = np.linalg.cholesky(cov * (2.38**2 / self.d))
        # systematic resampling
        pos = (self.rng.random() + np.arange(self.N)) / self.N
        idx = np.minimum(np.searchsorted(np.cumsum(w), pos), self.N - 1)
        self.u, self.S = self.u[idx], self.S[idx]
        self.logw = np.zeros(self.N)
        self.n_resample += 1
        # Metropolis moves targeting pi_n  (prior + discounted log-likelihood)
        cur = self._log_prior(self.u) + self.S
        acc = 0
        for _ in range(self.n_moves):
            prop = self.u + self.rng.standard_normal((self.N, self.d)) @ L.T
            S_prop = self._discounted_loglik(prop)
            tgt = self._log_prior(prop) + S_prop
            ok = np.log(self.rng.random(self.N)) < tgt - cur
            self.u[ok], self.S[ok], cur[ok] = prop[ok], S_prop[ok], tgt[ok]
            acc += ok.sum()
        self.accept_rates.append(acc / (self.n_moves * self.N))

    # ----- forecasting ----------------------------------------------------------
    def predictive_quantiles(self, z: np.ndarray, u_grid: np.ndarray = GRID_U) -> np.ndarray:
        """Quantiles of the particle-mixture predictive of the next x."""
        _, w = self._ess()
        beta, s2, nu = self._split(self.u)
        loc, sd = beta @ z, np.sqrt(s2)
        if self.dist == "normal":
            lo_q, hi_q = stats.norm.ppf(u_grid[0] / 4), stats.norm.ppf(1 - (1 - u_grid[-1]) / 4)
            lo, hi = np.min(loc + lo_q * sd), np.max(loc + hi_q * sd)
        else:
            lo = np.min(loc + stats.t.ppf(u_grid[0] / 4, nu) * sd)
            hi = np.max(loc + stats.t.ppf(1 - (1 - u_grid[-1]) / 4, nu) * sd)
        g = np.linspace(lo, hi, 1500)
        zz = (g[None, :] - loc[:, None]) / sd[:, None]
        cdf_j = special.ndtr(zz) if self.dist == "normal" else special.stdtr(nu[:, None], zz)
        cdf = w @ cdf_j
        return np.interp(u_grid, cdf, g)

    def forecast(self, info: InfoSet) -> Forecast:
        tgt, Z, k = info.target, info.Z, self.k
        for j in range(self._seen, len(tgt)):
            if np.isfinite(tgt[j]) and np.isfinite(Z[j, :k]).all():
                self.update(Z[j, :k], tgt[j])
        self._seen = len(tgt)
        if len(self.Y) < self.min_obs:
            raise ValueError(f"{self.name}: only {len(self.Y)} training pairs")
        q = self.predictive_quantiles(Z[info.i, :k])
        return NormalMixtureForecast(np.exp(q))

    def diagnostics(self) -> dict:
        ess = np.asarray(self.ess_path)
        return {
            "model": self.name,
            "n_updates": len(ess),
            "n_resample_move": self.n_resample,
            "mean_ess_frac": float(ess.mean() / self.N) if len(ess) else np.nan,
            "min_ess": float(ess.min()) if len(ess) else np.nan,
            "mean_accept": float(np.mean(self.accept_rates)) if self.accept_rates else np.nan,
            "seconds": round(self.seconds, 1),
        }
