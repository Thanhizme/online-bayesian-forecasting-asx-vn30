"""Time splits. The holdout is shared by all markets and sealed: evaluating it
needs an explicit unseal flag, and every unsealing is recorded in the trial log.

- warm-up     : market sample start .. dev_start   models learn, nothing is scored
- development : dev_start .. 2023-12-31             all comparisons and choices
- holdout     : 2024-01-01 .. end                   scored ONCE, after design is frozen

Each market sets its own warm-up end / dev start (e.g. australia/data.py).

Purging: a decision on day t is scored on the holding period open_{t+1} -> open_{t+2}.
A dev decision is kept only if that period ENDS before the holdout starts
(outcome_end < HOLDOUT_START), so no holdout price enters a dev score. The last
two decisions of 2023 therefore belong to neither split.
"""

from __future__ import annotations

import pandas as pd

DEV_END = pd.Timestamp("2023-12-31")
HOLDOUT_START = pd.Timestamp("2024-01-01")


class HoldoutSealedError(RuntimeError):
    pass


def select(
    df: pd.DataFrame, split: str, dev_start: pd.Timestamp, unseal: bool = False, date_col: str = "date"
) -> pd.DataFrame:
    d = pd.to_datetime(df[date_col])
    if split == "dev":
        end_ok = pd.to_datetime(df["outcome_end"]) < HOLDOUT_START if "outcome_end" in df else d <= DEV_END
        return df[(d >= pd.Timestamp(dev_start)) & (d <= DEV_END) & end_ok]
    if split == "holdout":
        if not unseal:
            raise HoldoutSealedError("Holdout is sealed. Pass unseal=True only once the design is frozen.")
        return df[d >= HOLDOUT_START]
    raise ValueError(f"unknown split {split!r}")
