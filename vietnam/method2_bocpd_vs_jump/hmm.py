"""Two-state zero-mean Gaussian HMM (own EM, numba) with expanding-window refits.

PLAN section 8.12: mean 0; at least 500 days; refit every 21 days (schedule anchored at the
500th day); 10 random starts (fixed seed) plus the previous solution, keep the highest
log-likelihood; sigma^2 >= 1e-3 * sample variance; <= 500 EM iterations, tol 1e-6 on the
log-likelihood. State 1 is the high-variance state. The initial state law is the stationary
law of the transition matrix (fixed rule; it is not re-estimated). Percent units.
"""

from __future__ import annotations

import numpy as np
from numba import njit

LOG2PI = np.log(2 * np.pi)


@njit(cache=True)
def _stationary(A):
    a01, a10 = A[0, 1], A[1, 0]
    s = a01 + a10
    if s <= 0.0:
        return np.array([0.5, 0.5])
    return np.array([a10 / s, a01 / s])


@njit(cache=True)
def _emission(y, s2):
    """Scaled emission b~[t, k] = exp(lb - mx_t), and the shifts mx_t."""
    T = y.shape[0]
    K = s2.shape[0]
    b = np.empty((T, K))
    mx = np.empty(T)
    for t in range(T):
        m = -1e300
        for k in range(K):
            lb = -0.5 * (LOG2PI + np.log(s2[k]) + y[t] * y[t] / s2[k])
            b[t, k] = lb
            if lb > m:
                m = lb
        mx[t] = m
        for k in range(K):
            b[t, k] = np.exp(b[t, k] - m)
    return b, mx


@njit(cache=True)
def _forward(y, A, s2, pi0):
    """Scaled forward pass: filtered probabilities alpha[t, k] = P(state_t = k | y_{0..t}), log-likelihood, scales."""
    T = y.shape[0]
    K = s2.shape[0]
    b, mx = _emission(y, s2)
    alpha = np.empty((T, K))
    c = np.empty(T)
    ll = 0.0
    for t in range(T):
        tot = 0.0
        for k in range(K):
            if t == 0:
                pred = pi0[k]
            else:
                pred = 0.0
                for j in range(K):
                    pred += alpha[t - 1, j] * A[j, k]
            alpha[t, k] = pred * b[t, k]
            tot += alpha[t, k]
        c[t] = tot
        for k in range(K):
            alpha[t, k] /= tot
        ll += np.log(tot) + mx[t]
    return alpha, ll, c, b


@njit(cache=True)
def _em(y, A0, s20, floor, max_iter, tol):
    """EM; returns the BEST iterate (highest log-likelihood among all parameter sets evaluated). The initial-state law
    is fixed to the stationary law of A and the variance floor is a constraint, so EM is not guaranteed monotone;
    keeping the best iterate avoids returning a worse final one."""
    K = s20.shape[0]
    T = y.shape[0]
    A = A0.copy()
    s2 = s20.copy()
    prev_ll = -1e300
    best_ll = -1e300
    bestA = A0.copy()
    bests2 = s20.copy()
    for it in range(max_iter):
        pi0 = _stationary(A)
        alpha, ll, c, b = _forward(y, A, s2, pi0)
        if ll > best_ll:
            best_ll = ll
            bestA = A.copy()
            bests2 = s2.copy()
        beta = np.ones((T, K))
        for t in range(T - 2, -1, -1):
            for i in range(K):
                acc = 0.0
                for j in range(K):
                    acc += A[i, j] * b[t + 1, j] * beta[t + 1, j]
                beta[t, i] = acc / c[t + 1]
        xi = np.zeros((K, K))
        gsum = np.zeros(K)
        gy2 = np.zeros(K)
        for t in range(T):
            for k in range(K):
                g = alpha[t, k] * beta[t, k]
                gsum[k] += g
                gy2[k] += g * y[t] * y[t]
            if t < T - 1:
                for i in range(K):
                    for j in range(K):
                        xi[i, j] += alpha[t, i] * A[i, j] * b[t + 1, j] * beta[t + 1, j] / c[t + 1]
        for i in range(K):
            row = 0.0
            for j in range(K):
                row += xi[i, j]
            for j in range(K):
                A[i, j] = xi[i, j] / row if row > 0 else 1.0 / K
            s2[i] = max(gy2[i] / max(gsum[i], 1e-12), floor)
        if ll - prev_ll < tol and it > 0:
            break
        prev_ll = ll
    pi0 = _stationary(A)
    alpha, ll, c, b = _forward(y, A, s2, pi0)
    if ll > best_ll:
        best_ll = ll
        bestA = A.copy()
        bests2 = s2.copy()
    return bestA, bests2, best_ll


def _sort_states(A: np.ndarray, s2: np.ndarray):
    if s2[0] <= s2[1]:
        return A, s2
    return A[::-1, ::-1].copy(), s2[::-1].copy()


def fit_hmm(y: np.ndarray, prev: tuple | None = None, n_init: int = 10, seed: int = 12345,
            max_iter: int = 500, tol: float = 1e-6) -> tuple[np.ndarray, np.ndarray, float]:
    """EM from `n_init` random starts (+ previous solution); returns (A, s2, loglik), state 1 = high variance."""
    y = np.ascontiguousarray(y, dtype=float)
    v = float(y.var())
    floor = 1e-3 * v
    rng = np.random.default_rng(seed)
    starts = []
    for _ in range(n_init):
        p00, p11 = rng.uniform(0.9, 0.995, 2)
        starts.append((np.array([[p00, 1 - p00], [1 - p11, p11]]), np.array([v * rng.uniform(0.2, 0.7), v * rng.uniform(1.5, 4.0)])))
    if prev is not None:
        starts.append((np.array(prev[0], float), np.array(prev[1], float)))
    best = None
    for A0, s20 in starts:
        A, s2, ll = _em(y, A0, s20, floor, max_iter, tol)
        if np.isfinite(ll) and (best is None or ll > best[2]):
            best = (A, s2, ll)
    A, s2 = _sort_states(best[0], best[1])
    return A, s2, best[2]


def filter_probs(y: np.ndarray, A: np.ndarray, s2: np.ndarray) -> tuple[np.ndarray, float]:
    """Filtered state probabilities (T x 2) and log-likelihood for fixed parameters."""
    alpha, ll, _, _ = _forward(np.ascontiguousarray(y, float), np.asarray(A, float), np.asarray(s2, float), _stationary(np.asarray(A, float)))
    return alpha, float(ll)


def hmm_run(y: np.ndarray, min_obs: int = 500, refit: int = 21, n_init: int = 10, seed: int = 12345) -> dict:
    """Rolling HMM forecasts of y_{t+2}. Parameters at day t are fitted on y_{0..r} with r <= t (r anchored at
    min_obs-1, then every `refit` days); the filtered probabilities at t use y_{0..t} only.

    Keys: p_high (T, NaN before the first fit), w2 (T x 2 state weights for t+2), var2 (T), s2 (T x 2 variances in force).
    Density of y_{t+2}: sum_k w2[t, k] N(0, s2[t, k]).
    """
    y = np.asarray(y, float)
    T = len(y)
    p_high = np.full(T, np.nan)
    w2 = np.full((T, 2), np.nan)
    s2_t = np.full((T, 2), np.nan)
    prev = None
    fits = []
    r = min_obs - 1
    while r < T:
        A, s2, ll = fit_hmm(y[: r + 1], prev, n_init, seed)
        prev = (A, s2)
        fits.append((r, A.copy(), s2.copy(), ll))
        b = min(r + refit, T) - 1
        alpha, _ = filter_probs(y[: b + 1], A, s2)
        A2 = A @ A
        for t in range(r, b + 1):
            p_high[t] = alpha[t, 1]
            w2[t] = alpha[t] @ A2
            s2_t[t] = s2
        r += refit
    var2 = np.where(np.isnan(p_high), np.nan, (w2 * s2_t).sum(axis=1))
    return {"p_high": p_high, "w2": w2, "var2": var2, "s2": s2_t, "fits": fits}


def hmm_logscore2(res: dict, y: np.ndarray) -> np.ndarray:
    """log density (percent units) of y_{t+2} under the t-step forecast at t; length T-2."""
    y2 = np.asarray(y, float)[2:]
    w, s2 = res["w2"][:-2], res["s2"][:-2]
    lb = np.log(w) - 0.5 * (LOG2PI + np.log(s2) + y2[:, None] ** 2 / s2)
    m = lb.max(axis=1)
    return m + np.log(np.exp(lb - m[:, None]).sum(axis=1))
