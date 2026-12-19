import numpy as np
import pandas as pd
import pytest


def synthetic_prices(n: int = 900, seed: int = 0) -> pd.DataFrame:
    """Fake daily OHLC with GARCH-like volatility clustering and two dividends."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2013-07-01", periods=n)
    h, close_prev = 1e-4, 50.0
    rows = []
    for k in range(n):
        h = 2e-6 + 0.08 * rng.standard_normal() ** 2 * h + 0.9 * h
        s = np.sqrt(h)
        o = close_prev * np.exp(0.3 * s * rng.standard_normal())
        c = o * np.exp(0.9 * s * rng.standard_normal())
        hi = max(o, c) * np.exp(abs(0.5 * s * rng.standard_normal()))
        lo = min(o, c) * np.exp(-abs(0.5 * s * rng.standard_normal()))
        rows.append((o, hi, lo, c, 1e5, 0.0))
        close_prev = c
    df = pd.DataFrame(rows, index=idx, columns=["open", "high", "low", "close", "volume", "dividend"])
    df.index.name = "date"
    df.iloc[300, df.columns.get_loc("dividend")] = 1.0
    df.iloc[600, df.columns.get_loc("dividend")] = 1.0
    return df


@pytest.fixture
def prices():
    return synthetic_prices()
