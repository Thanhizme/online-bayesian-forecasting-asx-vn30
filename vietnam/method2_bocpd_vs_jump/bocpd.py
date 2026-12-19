"""Bayesian online changepoint detection (BOCPD) on a grid of the scale parameter.

Model: y_t | s_t ~ N(0, s_t^2) ("N") or Student-t_nu(0, s_t^2) ("t"); at each step the
regime is kept with probability 1-H and redrawn from the prior with probability H
(constant hazard). The filter on a grid of log s is

    pi_t  proportional to  [(1-H) pi_{t-1} + H * prior] * lik(y_t | s),   pi_0 = prior,

which is exact for constant H (PLAN section 8.6). The full run-length recursion
(`run_length_filter`) is only used in tests and for description. All returns are in
PERCENT units here; the caller converts scores to log-return units.
"""

from __future__ import annotations

import numpy as np
from numba import njit
from scipy.special import gammaln

NU = 5.0  # Student-t degrees of freedom (fixed by hand, PLAN section 3)
T_SCALE_CORR = np.log(1.077)  # 1.4826 * median|t_5| = 1.077 (PLAN 8.7)
N_SHIFT = 0.5 * np.log(5.0 / 3.0)  # sd of t_5 with scale 1 is sqrt(5/3)
PRIOR_SD = 0.6
LO, HI = 0.15, 8.0  # grid range for s (percent per day)


def make_grid(kind: str, G: int = 300, lo: float = LO, hi: float = HI) -> np.ndarray:
    """Uniform grid of log s (kind 't') or log sigma (kind 'N', shifted by 1/2 log(5/3))."""
    x = np.linspace(np.log(lo), np.log(hi), G)
    return x + (N_SHIFT if kind == "N" else 0.0)


def prior_centre(y_first: np.ndarray, kind: str) -> float:
    """m0 = log(1.4826 * median|y|) over the first 250 days, then the kind-specific shift (PLAN 8.7)."""
    m0 = np.log(1.4826 * np.median(np.abs(y_first)))
    return m0 - T_SCALE_CORR + (N_SHIFT if kind == "N" else 0.0)


def prior_weights(x: np.ndarray, centre: float, sd: float = PRIOR_SD) -> np.ndarray:
    """Discretised Normal(centre, sd^2) prior on the log-scale grid (normalised weights)."""
    w = np.exp(-0.5 * ((x - centre) / sd) ** 2)
    return w / w.sum()


def loglik_matrix(y: np.ndarray, x: np.ndarray, kind: str, nu: float = NU) -> np.ndarray:
    """L[t, g] = log density of y_t given log-scale x_g (percent units)."""
    y = np.asarray(y, float)[:, None]
    s = np.exp(x)[None, :]
    z = y / s
    if kind == "N":
        return -0.5 * np.log(2 * np.pi) - np.log(s) - 0.5 * z**2
    c = gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * np.log(nu * np.pi)
    return c - np.log(s) - 0.5 * (nu + 1) * np.log1p(z**2 / nu)


def component_variance(x: np.ndarray, kind: str, nu: float = NU) -> np.ndarray:
    """Variance (percent^2) of each grid component."""
    v = np.exp(2 * x)
    return v if kind == "N" else v * nu / (nu - 2)


@njit(cache=True)
def _filter(L, prior, H):
    T, G = L.shape
    pi = np.empty((T, G))
    logp = np.empty(T)
    prev = prior.copy()
    for t in range(T):
        m = L[t, 0]
        for g in range(1, G):
            if L[t, g] > m:
                m = L[t, g]
        tot = 0.0
        for g in range(G):
            v = ((1.0 - H) * prev[g] + H * prior[g]) * np.exp(L[t, g] - m)
            pi[t, g] = v
            tot += v
        for g in range(G):
            pi[t, g] /= tot
            prev[g] = pi[t, g]
        logp[t] = np.log(tot) + m
    return pi, logp


def filter_grid(L: np.ndarray, prior: np.ndarray, H: float):
    """Return (pi, logp): pi[t] = p(s_t | y_{0..t}); logp[t] = log p(y_t | y_{0..t-1})."""
    return _filter(np.ascontiguousarray(L), np.ascontiguousarray(prior), float(H))


def two_step_weights(pi: np.ndarray, prior: np.ndarray, H: float) -> np.ndarray:
    """p(s_{t+2} | y_{0..t}) = (1-H)^2 pi_t + [1-(1-H)^2] prior (PLAN 8.5)."""
    c = (1.0 - H) ** 2
    return c * pi + (1.0 - c) * prior[None, :]


def two_step_logscore(W2: np.ndarray, L: np.ndarray) -> np.ndarray:
    """score[t] = log sum_g W2[t, g] * exp(L[t+2, g]) = log p(y_{t+2} | y_{0..t}); length T-2."""
    Lt = L[2:]
    m = Lt.max(axis=1, keepdims=True)
    return np.log((W2[:-2] * np.exp(Lt - m)).sum(axis=1)) + m[:, 0]


@njit(cache=True)
def _median_prob(W, ref, x0, dx):
    T, G = W.shape
    med = np.empty(T)
    pab = np.empty(T)
    e0 = x0 - 0.5 * dx
    for t in range(T):
        c = 0.0
        found = False
        for g in range(G):
            cn = c + W[t, g]
            if (not found) and cn >= 0.5:
                med[t] = e0 + dx * g + dx * (0.5 - c) / W[t, g]
                found = True
            c = cn
        if not found:
            med[t] = e0 + dx * G
        u = ref[t]
        if np.isnan(u):
            pab[t] = np.nan
        elif u <= e0:
            pab[t] = 1.0
        elif u >= e0 + dx * G:
            pab[t] = 0.0
        else:
            k = int((u - e0) / dx)
            if k >= G:
                k = G - 1
            cum = 0.0
            for g in range(k):
                cum += W[t, g]
            cdf = cum + W[t, k] * ((u - e0) / dx - k)
            pab[t] = 1.0 - cdf
    return med, pab


def median_and_prob_above(W: np.ndarray, x: np.ndarray, ref: np.ndarray | None = None):
    """Median of log s and P(log s > ref[t]) for each row of weights W (uniform grid x);
    the CDF is linear inside each grid cell (PLAN 8.1)."""
    ref = np.full(W.shape[0], np.nan) if ref is None else np.asarray(ref, float)
    return _median_prob(np.ascontiguousarray(W), ref, float(x[0]), float(x[1] - x[0]))


def expanding_ref(med: np.ndarray, start: int) -> np.ndarray:
    """ref[t] = median of med[start..t] (NaN before `start`); uses data up to t only."""
    ref = np.full(len(med), np.nan)
    for t in range(start, len(med)):
        ref[t] = np.median(med[start : t + 1])
    return ref


def hysteresis(p: np.ndarray, hi: float = 0.7, lo: float = 0.3) -> np.ndarray:
    """Long/cash weights: cash above `hi`, long below `lo`, otherwise keep; starts long."""
    w = np.ones(len(p))
    cur = 1.0
    for t, v in enumerate(p):
        if v > hi:
            cur = 0.0
        elif v < lo:
            cur = 1.0
        w[t] = cur
    return w


def run_length_filter(L: np.ndarray, prior: np.ndarray, H: float):
    """Full Adams-MacKay recursion on (run length, grid); tests and description only.
    Returns (rl_post [T, T], pi [T, G], logp [T]); rl_post[t, r] = P(run length r | y_{0..t})."""
    T, G = L.shape
    rl = np.zeros((T, T))
    pi = np.empty((T, G))
    logp = np.empty(T)
    alpha = None
    for t in range(T):
        lik = np.exp(L[t])
        if alpha is None:
            new = (prior * lik)[None, :]
        else:
            new = np.vstack([H * alpha.sum() * prior * lik, (1.0 - H) * alpha * lik[None, :]])
        z = new.sum()
        logp[t] = np.log(z)
        alpha = new / z
        rl[t, : alpha.shape[0]] = alpha.sum(axis=1)
        pi[t] = alpha.sum(axis=0)
    return rl, pi, logp


def enumerate_segmentations(L: np.ndarray, prior: np.ndarray, H: float) -> float:
    """log p(y_{0..T-1}) by summing over all 2^(T-1) changepoint patterns (tests only, T <= ~12)."""
    T, G = L.shape
    lik = np.exp(L)
    total = 0.0
    for mask in range(2 ** (T - 1)):
        cps = [(mask >> k) & 1 for k in range(T - 1)]  # changepoint before observation k+1
        w = H ** sum(cps) * (1 - H) ** (T - 1 - sum(cps))
        bounds = [0] + [k + 1 for k, c in enumerate(cps) if c] + [T]
        seg = 1.0
        for a, b in zip(bounds[:-1], bounds[1:]):
            seg *= float((prior * lik[a:b].prod(axis=0)).sum())
        total += w * seg
    return float(np.log(total))


def bocpd_run(y: np.ndarray, kind: str, H: float, G: int = 300, nu: float = NU, n_prior: int = 250) -> dict:
    """Density forecasts of y_{t+2} given y_{0..t} for t = 0..T-3, plus arrays for signals.

    Keys: x (grid), prior, pi, W2, logscore2 (percent units, length T-2), var2 (percent^2, length T-2),
    med (median log s of pi_t), centre. H = 0 gives the STATIC model with the same prior/likelihood.
    """
    y = np.asarray(y, float)
    x = make_grid(kind, G)
    centre = prior_centre(y[:n_prior], kind)
    prior = prior_weights(x, centre)
    L = loglik_matrix(y, x, kind, nu)
    pi, _ = filter_grid(L, prior, H)
    W2 = two_step_weights(pi, prior, H)
    score = two_step_logscore(W2, L)
    var2 = W2[:-2] @ component_variance(x, kind, nu)
    med, _ = median_and_prob_above(pi, x)
    return {"x": x, "prior": prior, "pi": pi, "W2": W2, "logscore2": score, "var2": var2, "med": med, "centre": centre}


def bocpd_signal(res: dict, ref_start: int, hi: float = 0.7, lo: float = 0.3) -> dict:
    """Cash/long signals from a `bocpd_run` result. Position at decision t uses only y_{0..t}.

    p[t] = P(s_{t+2} > s_ref(t) | y_{0..t}); s_ref(t) = median of the posterior medians over [ref_start, t].
    Returns p, w_hyst (hysteresis hi/lo, main), w_half (cash when p > 0.5, descriptive), ref (log s).
    """
    ref = expanding_ref(res["med"], ref_start)
    _, p = median_and_prob_above(res["W2"], res["x"], ref)
    w_h = hysteresis(np.where(np.isnan(p), 0.5, p), hi, lo)
    w_h[:ref_start] = 1.0
    w_half = np.where(np.nan_to_num(p, nan=0.0) > 0.5, 0.0, 1.0)
    return {"p": p, "w_hyst": w_h, "w_half": w_half, "ref": ref}
