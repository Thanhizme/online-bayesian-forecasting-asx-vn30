"""Statistical jump model (own implementation) with online inference and Sharpe cross-validation of lambda.

Objective for labels s_t and centroids mu_k:   sum_t 0.5 ||x_t - mu_{s_t}||^2 + lambda * #{t: s_t != s_{t-1}}.
Fit: 10 k-means++ starts (fixed seed), alternating exact DP (labels) and centroid means.
Online inference at day t: DP over the last <= 1000 feature days, label = argmin of the last value function.
Schedule (PLAN 8.4): burn-in 120 days of features; fit window = min(1000, available) >= 500; refit every 126
days, anchored once; mean/sd and centroids are those of the fit window and stay fixed until the next refit.
"""

from __future__ import annotations

import numpy as np
from numba import njit

BURN = 120
FIT_MAX, FIT_MIN, REFIT = 1000, 500, 126
LAMBDAS = (5.0, 15.0, 35.0, 70.0, 150.0)
LAM_FIX = 50.0
SEED = 2026
N_INIT = 10


def ewm(x: np.ndarray, hl: float) -> np.ndarray:
    """Causal EWM mean (pandas adjust=False): m_t = (1-a) m_{t-1} + a x_t, m_0 = x_0, a = 1 - 2^(-1/hl)."""
    a = 1.0 - 0.5 ** (1.0 / hl)
    out = np.empty(len(x))
    m = x[0]
    for t, v in enumerate(x):
        m = v if t == 0 else (1 - a) * m + a * v
        out[t] = m
    return out


def sortino_features(y: np.ndarray) -> np.ndarray:
    """Shu-Yu-Mulvey style features: EWM downside deviation (hl 10), EWM Sortino (hl 20, 60). T x 3."""
    y = np.asarray(y, float)
    neg2 = np.minimum(y, 0.0) ** 2
    dd10 = np.sqrt(ewm(neg2, 10))
    f = [dd10]
    for hl in (20, 60):
        dd = np.sqrt(ewm(neg2, hl))
        f.append(ewm(y, hl) / np.maximum(dd, 1e-8))
    return np.column_stack(f)


def vol_feature(y: np.ndarray) -> np.ndarray:
    """JM-vol feature: log EWM sqrt(y^2) with half-life 10. T x 1."""
    v = np.sqrt(ewm(np.asarray(y, float) ** 2, 10))
    return np.log(np.maximum(v, 1e-8))[:, None]


@njit(cache=True)
def dp_path(loss, lam):
    """Exact minimiser of sum loss[t, s_t] + lam * jumps; returns (path, value). Ties -> lowest state index."""
    T, K = loss.shape
    V = np.empty((T, K))
    back = np.zeros((T, K), dtype=np.int64)
    for k in range(K):
        V[0, k] = loss[0, k]
    for t in range(1, T):
        jb = 0
        for k in range(1, K):
            if V[t - 1, k] < V[t - 1, jb]:
                jb = k
        for k in range(K):
            stay = V[t - 1, k]
            jump = V[t - 1, jb] + lam
            if stay <= jump:
                V[t, k] = stay + loss[t, k]
                back[t, k] = k
            else:
                V[t, k] = jump + loss[t, k]
                back[t, k] = jb
    path = np.empty(T, dtype=np.int64)
    kb = 0
    for k in range(1, K):
        if V[T - 1, k] < V[T - 1, kb]:
            kb = k
    val = V[T - 1, kb]
    path[T - 1] = kb
    for t in range(T - 1, 0, -1):
        path[t - 1] = back[t, path[t]]
    return path, val


@njit(cache=True)
def _loss(X, cent):
    T, d = X.shape
    K = cent.shape[0]
    out = np.empty((T, K))
    for t in range(T):
        for k in range(K):
            s = 0.0
            for j in range(d):
                z = X[t, j] - cent[k, j]
                s += z * z
            out[t, k] = 0.5 * s
    return out


@njit(cache=True)
def _fit_from_init(X, lam, cent0, max_iter):
    T, d = X.shape
    K = cent0.shape[0]
    cent = cent0.copy()
    labels = np.full(T, -1, dtype=np.int64)
    for it in range(max_iter):
        path, _ = dp_path(_loss(X, cent), lam)
        same = True
        for t in range(T):
            if path[t] != labels[t]:
                same = False
        labels = path
        new = cent.copy()
        for k in range(K):
            cnt = 0
            acc = np.zeros(d)
            for t in range(T):
                if labels[t] == k:
                    cnt += 1
                    for j in range(d):
                        acc[j] += X[t, j]
            if cnt > 0:
                for j in range(d):
                    new[k, j] = acc[j] / cnt
        cent = new
        if same:
            break
    loss = _loss(X, cent)
    obj = 0.0
    for t in range(T):
        obj += loss[t, labels[t]]
        if t > 0 and labels[t] != labels[t - 1]:
            obj += lam
    return cent, labels, obj


def fit_from_init(X: np.ndarray, lam: float, cent0: np.ndarray, max_iter: int = 100):
    """Alternate DP labels / centroid means from given initial centroids. Returns (centroids, labels, objective)."""
    return _fit_from_init(np.ascontiguousarray(X, float), float(lam), np.ascontiguousarray(cent0, float), max_iter)


def kmeanspp(X: np.ndarray, K: int, rng: np.random.Generator) -> np.ndarray:
    """k-means++ seeding."""
    T = len(X)
    c = [X[rng.integers(T)]]
    for _ in range(1, K):
        d2 = np.min([((X - ck) ** 2).sum(axis=1) for ck in c], axis=0)
        if d2.sum() <= 0:
            c.append(X[rng.integers(T)])
        else:
            c.append(X[rng.choice(T, p=d2 / d2.sum())])
    return np.array(c)


def jm_fit(X: np.ndarray, lam: float, K: int = 2, n_init: int = N_INIT, seed: int = SEED):
    """Best of `n_init` k-means++ starts (same seed every call, so equal starts across lambdas)."""
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(n_init):
        cent, labels, obj = fit_from_init(X, lam, kmeanspp(X, K, rng))
        if best is None or obj < best[2] - 1e-12:
            best = (cent, labels, obj)
    return best


@njit(cache=True)
def _online_labels(Xs, cent, lam, W, lo, t_from, t_to):
    """Online label at each t in [t_from, t_to]: DP over rows max(lo, t-W+1)..t, argmin of the final value."""
    K = cent.shape[0]
    d = Xs.shape[1]
    out = np.empty(t_to - t_from + 1, dtype=np.int64)
    V = np.empty(K)
    Vn = np.empty(K)
    for t in range(t_from, t_to + 1):
        s0 = max(lo, t - W + 1)
        for u in range(s0, t + 1):
            jm = 0
            if u > s0:
                for k in range(1, K):
                    if V[k] < V[jm]:
                        jm = k
            for k in range(K):
                l = 0.0
                for j in range(d):
                    z = Xs[u, j] - cent[k, j]
                    l += z * z
                l *= 0.5
                if u == s0:
                    Vn[k] = l
                else:
                    Vn[k] = min(V[k], V[jm] + lam) + l
            for k in range(K):
                V[k] = Vn[k]
        kb = 0
        for k in range(1, K):
            if V[k] < V[kb]:
                kb = k
        out[t - t_from] = kb
    return out


def online_labels(Xs: np.ndarray, cent: np.ndarray, lam: float, t_from: int, t_to: int,
                  window: int = FIT_MAX, lo: int = 0) -> np.ndarray:
    return _online_labels(np.ascontiguousarray(Xs, float), np.ascontiguousarray(cent, float), float(lam),
                          window, lo, t_from, t_to)


def refit_days(T: int, first: int, step: int = REFIT) -> list[int]:
    """Anchored refit schedule: first, first+step, ... (< T)."""
    return list(range(first, T, step))


def bear_state(cent_std: np.ndarray, labels: np.ndarray, y_win: np.ndarray, rule: str) -> int:
    """Bear state of a fit; -1 if the fit uses a single state (then always long).
    rule 'mean': lower in-sample mean of y; 'feat0': larger centroid of feature 0 (downside deviation / log vol)."""
    used = np.unique(labels)
    if len(used) < 2:
        return -1
    if rule == "mean":
        m = [y_win[labels == k].mean() if (labels == k).any() else np.inf for k in range(cent_std.shape[0])]
        return int(np.argmin(m))
    return int(np.argmax(cent_std[:, 0]))


def cluster_diagnosis(y_win: np.ndarray, labels: np.ndarray, bear: int) -> dict:
    """Descriptive: what the 'bear' cluster of one refit looks like in its own fit window (percent units).
    share_bear = fraction of window days labelled bear; mean/sd of y in the bear and in the other cluster;
    sd_ratio = sd_bear / sd_other (NaN when a cluster has < 2 days or the fit uses one state)."""
    nan = float("nan")
    if bear < 0:
        return {"share_bear": 0.0, "mean_bear": nan, "mean_other": float(np.mean(y_win)), "sd_bear": nan,
                "sd_other": float(np.std(y_win, ddof=1)) if len(y_win) > 1 else nan, "sd_ratio": nan}
    b = labels == bear
    sd = lambda v: float(np.std(v, ddof=1)) if len(v) > 1 else nan
    mb, mo = (float(y_win[b].mean()) if b.any() else nan), (float(y_win[~b].mean()) if (~b).any() else nan)
    sb, so = sd(y_win[b]), sd(y_win[~b])
    return {"share_bear": float(b.mean()), "mean_bear": mb, "mean_other": mo, "sd_bear": sb, "sd_other": so,
            "sd_ratio": sb / so if np.isfinite(sb) and np.isfinite(so) and so > 0 else nan}


def jm_path(y: np.ndarray, X: np.ndarray, lam: float, rule: str = "mean", valid0: int = BURN,
            step: int = REFIT, n_init: int = N_INIT, seed: int = SEED, fit_min: int = FIT_MIN,
            fit_max: int = FIT_MAX) -> dict:
    """Long(1)/cash(0) weight decided at each day t (NaN before the first refit), using only rows <= t.

    X: raw features (T x d), valid from row `valid0`. Returns w, plus per-refit info in `fits`.
    """
    T = len(y)
    w = np.full(T, np.nan)
    first = valid0 + fit_min - 1
    days = refit_days(T, first, step)
    fits = []
    for i, r in enumerate(days):
        a = max(valid0, r - fit_max + 1)
        Xw = X[a : r + 1]
        mu, sd = Xw.mean(axis=0), Xw.std(axis=0)
        sd = np.where(sd > 0, sd, 1.0)
        cent, labels, obj = jm_fit((Xw - mu) / sd, lam, n_init=n_init, seed=seed)
        bear = bear_state(cent, labels, np.asarray(y)[a : r + 1], rule)
        nxt = days[i + 1] if i + 1 < len(days) else T
        Xs = (X - mu) / sd
        lab = online_labels(Xs, cent, lam, r, nxt - 1, window=fit_max, lo=valid0)
        w[r:nxt] = np.where(lab == bear, 0.0, 1.0) if bear >= 0 else 1.0
        fits.append({"r": r, "a": a, "bear": bear, "n_states": int(len(np.unique(labels))), "obj": obj,
                     "mu": mu, "sd": sd, "cent": cent,
                     **cluster_diagnosis(np.asarray(y)[a : r + 1], labels, bear)})
    return {"w": w, "fits": fits}


def net_sharpe(w: np.ndarray, y_next_pct: np.ndarray, cost_side_bps: float) -> float:
    """Annualised Sharpe of net returns for decided weights w (cash before the first element; cost on entry)."""
    trade = np.abs(np.diff(np.r_[0.0, w]))
    ret = w * np.expm1(y_next_pct / 100.0) - trade * cost_side_bps / 1e4
    sd = ret.std(ddof=1) if len(ret) > 1 else np.nan
    if not np.isfinite(sd) or sd <= 0:
        return -np.inf
    s = ret.mean() / sd * np.sqrt(252)
    return s if np.isfinite(s) else -np.inf


def cv_select(paths: dict[float, np.ndarray], y: np.ndarray, t: int, n_val: int = 500,
              cost_side_bps: float = 27.5) -> float:
    """Lambda chosen at decision day t: best net Sharpe over the last <= n_val decisions s <= t-2 (y_{s+2} known),
    each lambda's path evaluated starting from cash; ties -> larger lambda; all -inf -> 50."""
    s_hi = t - 2
    s_lo = max(0, s_hi - n_val + 1)
    best_lam, best = None, -np.inf
    for lam in sorted(paths):
        w = paths[lam][s_lo : s_hi + 1]
        ok = ~np.isnan(w)
        if ok.sum() < 2:
            continue
        s0 = np.argmax(ok)
        sh = net_sharpe(w[s0:], y[s_lo + 2 + s0 : s_hi + 3], cost_side_bps)
        if sh >= best and np.isfinite(sh):
            best, best_lam = sh, lam
    return LAM_FIX if best_lam is None else best_lam


def jm_cv(paths: dict[float, np.ndarray], y: np.ndarray, month_starts: list[int], t_end: int,
          n_val: int = 500, cost_side_bps: float = 27.5,
          fallback: np.ndarray | None = None) -> tuple[np.ndarray, dict[int, float]]:
    """JM-CV weights for decision days month_starts[0] .. t_end-1: lambda chosen on the first decision day of
    each month (PLAN 8.4) and used until the next month start. Returns (w with NaN before the first month, chosen).
    `fallback` is the lambda = LAM_FIX (50) path; it is NOT a CV candidate but is used when every candidate has
    Sharpe -inf (PLAN 8.4: all -inf -> lambda 50). Raises if that happens and no fallback was given."""
    T = len(y)
    w = np.full(T, np.nan)
    chosen = {}
    for i, t0 in enumerate(month_starts):
        lam = cv_select(paths, y, t0, n_val, cost_side_bps)
        chosen[t0] = lam
        t1 = month_starts[i + 1] if i + 1 < len(month_starts) else t_end
        if lam in paths:
            src = paths[lam]
        elif lam == LAM_FIX and fallback is not None:
            src = fallback
        else:
            raise KeyError(f"no weight path for the chosen lambda {lam} (pass fallback= for lambda {LAM_FIX})")
        w[t0:t1] = src[t0:t1]
    return w, chosen
