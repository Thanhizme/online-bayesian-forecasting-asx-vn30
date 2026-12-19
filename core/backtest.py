"""Volatility-targeting backtest with transaction costs (descriptive economic layer).

Rule, decided on the evening of day t from the forecast variance h of y_{t+1}:

    w_target = min(w_max, sigma_star / sqrt(h))

The trade happens at open_{t+1}; the position is held until open_{t+2} and earns
exp(y_{t+1}) - 1. The rest of the capital (1 - w) earns the cash return of the
same period (RBA cash rate total return index; 0 if not supplied). Sharpe is
computed on returns in excess of cash.
A no-trade band skips rebalances smaller than `band`. Each trade costs
|w_new - w_old| * cost_bps_side / 1e4 of capital (half the round-trip cost).

Turnover controls (trial 5, all causal):
- smooth_alpha: the variance used for the target is an EWMA of the forecasts,
  s_t = a * h_t + (1 - a) * s_{t-1} (None = no smoothing);
- rebalance_every: only rebalance on every n-th decision (1 = daily, 5 = ~weekly).

Pre-registered rules (RULES): R0 daily/band 5% (original), R1 smoothing a=0.2,
R2 band 10%, R3 rebalance every 5 decisions.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

TRADING_DAYS = 252


@dataclass
class BacktestConfig:
    sigma_star: float  # daily target vol (fixed from the warm-up period)
    cost_bps_side: float = 20.0  # 20 bps per side = 40 bps round trip (central case)
    band: float = 0.05
    w_max: float = 1.0
    smooth_alpha: float | None = None
    rebalance_every: int = 1


RULES = {
    "R0": {},
    "R1": {"smooth_alpha": 0.2},
    "R2": {"band": 0.10},
    "R3": {"rebalance_every": 5},
}


def smooth(var: np.ndarray, alpha: float) -> np.ndarray:
    """Causal EWMA of the variance forecasts (first value = first forecast)."""
    v = np.asarray(var, float)
    out = np.empty_like(v)
    s = v[0]
    for k, h in enumerate(v):
        s = alpha * h + (1.0 - alpha) * s if k else h
        out[k] = s
    return out


def positions(var: np.ndarray, cfg: BacktestConfig) -> np.ndarray:
    v = np.asarray(var, float)
    if cfg.smooth_alpha is not None:
        v = smooth(v, cfg.smooth_alpha)
    target = np.minimum(cfg.w_max, cfg.sigma_star / np.sqrt(v))
    w = np.empty_like(target)
    cur = 0.0  # start in cash
    for k, tw in enumerate(target):
        if k % cfg.rebalance_every == 0 and abs(tw - cur) > cfg.band:
            cur = tw
        w[k] = cur
    return w


def run(
    var: np.ndarray | None,
    y_next: np.ndarray,
    cfg: BacktestConfig,
    w: np.ndarray | None = None,
    cash_next: np.ndarray | None = None,
) -> pd.DataFrame:
    """Daily P&L. Pass `w` to backtest fixed weights (e.g. buy-and-hold = ones).
    `cash_next`: cash return of each holding period (default 0)."""
    if w is None:
        w = positions(var, cfg)
    w = np.asarray(w, float)
    cash = np.zeros_like(w) if cash_next is None else np.asarray(cash_next, float)
    trade = np.abs(np.diff(np.r_[0.0, w]))
    cost = trade * cfg.cost_bps_side / 1e4
    ret = w * np.expm1(np.asarray(y_next, float)) + (1.0 - w) * cash - cost
    return pd.DataFrame({"w": w, "turnover": trade, "cost": cost, "cash": cash, "ret": ret})


def metrics(pnl: pd.DataFrame) -> dict:
    r = pnl["ret"].to_numpy()
    ex = r - (pnl["cash"].to_numpy() if "cash" in pnl else 0.0)  # excess over cash
    wealth = np.cumprod(1.0 + r)
    years = len(r) / TRADING_DAYS
    dd = wealth / np.maximum.accumulate(wealth) - 1.0
    sd = r.std(ddof=1)
    sd_ex = ex.std(ddof=1)
    return {
        "ann_return": wealth[-1] ** (1.0 / years) - 1.0,
        "ann_vol": sd * np.sqrt(TRADING_DAYS),
        "sharpe": ex.mean() / sd_ex * np.sqrt(TRADING_DAYS) if sd_ex > 0 else np.nan,
        "max_drawdown": dd.min(),
        "avg_weight": pnl["w"].mean(),
        "turnover_ann": pnl["turnover"].sum() / years,
        "cost_ann": pnl["cost"].sum() / years,
    }
