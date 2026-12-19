"""Shared research code used by every market and method.

core/features.py     returns, variance proxy, HAR regressors (timing rules)
core/models/         forecasters: EWMA, HAR-OLS, GARCH-t, BayesHAR (+ InfoSet)
core/walkforward.py  one-step-ahead loop that only shows models known data
core/evaluate.py     log score, QLIKE, coverage
core/backtest.py     volatility targeting with transaction costs
core/splits.py       dev / sealed holdout
core/trials.py       append-only trial log
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
