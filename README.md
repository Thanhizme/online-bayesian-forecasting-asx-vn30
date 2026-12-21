# Online Bayesian forecasting with forgetting: Australia and Vietnam

Research project (Nov 2026 – Jan 2027). Does online Bayesian inference with forgetting
improve daily forecasts (volatility densities, regime signals, stock betas) over standard
methods, and does it matter after transaction costs? Markets: Australia (ASX) and Vietnam
(HOSE). Every method has a pre-registered plan, a sealed holdout and a trial log.

## About this repository

This is a curated public snapshot of the project. The full working repository, with
its complete commit history, the annotated freeze tags (`pre-holdout-au-a`,
`pre-holdout-vn-a`, `pre-holdout-vn-c`) and the internal review notes referred to in
some documents (e.g. `lit-review/review/`), is kept private and can be shared on request
for verification of the pre-registration timeline. For this snapshot the wording of some documents
was edited (see "Use of AI tools" below) and the VN-C lock tests were set to a fixed clock; the private
repository keeps the original logs and the code exactly as tagged.

## Status

| Code | Folder | Question | Status |
|---|---|---|---|
| AU-A | `australia/method1_bayes_forgetting/` | Forgetting in a Bayesian HAR model for STW volatility | Done; holdout opened 2026-11-21 |
| AU-B | `australia/method2_overnight_beta/` | Overnight US → ASX beta | Not started |
| AU-C | `australia/method3_asx20_panel/` | Hierarchical online beta for 20 large ASX stocks | Plan v2 (draft); waiting for LSEG data |
| VN-A | `vietnam/method1_bayes_forgetting/` | Pre-registered replication of AU-A on VN30 | Dev done; holdout locked (tag `pre-holdout-vn-a`) |
| VN-C | `vietnam/method2_bocpd_vs_jump/` | BOCPD vs jump model regime signals on VN30 | Dev done; holdout locked (tag `pre-holdout-vn-c`, freeze 2026-11-30) |
| VN-B | `vietnam/method3_price_limit_sv/` | Stochastic volatility with price limits | Not started (needs stock-level data) |
| VN-AC | `vietnam/method4_combined_a_c/` | Combining VN-A and VN-C | Dropped; folded into the VN-C holdout as a descriptive table |

Holdouts are opened once, only on request, not before 2026-12-20. As of 2026-12-21 the VN-A and VN-C
holdouts have not been opened. Order: VN-A step 1, then VN-C (`vnc_forecast`, `vnc_statistics`), then the
remaining VN-A steps.

## Layout

```
core/                 shared code: features, models, walk-forward, evaluation, backtest, trial log
australia/            Australian data loaders (data.py, rates.py, au_vix.py, us_signal.py) and methods
vietnam/              Vietnamese data loader (data.py) and methods
  method*/            each method: README (walkthrough, results), PLAN or trials.md (pre-registration,
                      every run), run scripts, results/ (summary tables; daily files are not committed)
tests/                unit tests, incl. no-look-ahead tests and the holdout-lock tests
tools/                one-off data tools for licensed LSEG exports (run locally; print counts only)
lit-review/           literature review, proposals, reading list, data checklists (Vietnamese)
data/                 NOT committed (licences); see "Data" below
```

## Data (`data/`, not committed)

| Path | Content | Used by |
|---|---|---|
| `raw/STW_datanalysis_daily_unadjusted.csv`, `raw/STW_AX.csv`, `raw/STW_nav.xlsx` | STW prices (DatAnalysis, Yahoo, issuer NAV) | AU-A |
| `raw/AXVI.csv`, `raw/RBA_F1.csv`, `raw/GSPC.csv` | A-VIX, RBA cash rate, S&P 500 | AU-A, VN-A |
| `raw/vietnam/` | VN30 / VN-Index from CafeF, VCI, DNSE | VN-A, VN-C (paths pinned by the holdout locks) |
| `frozen_vn_a/`, `vn_c_dev/` | Hash-pinned copies used by the VN-A / VN-C locks | VN-A, VN-C |
| `raw/LSEG/` | LSEG Workspace exports (UEH), `clean/` tidy CSV, `clean/sealed/` VN 2024+ rows (do not open) | data checks; VN-C ETF line |
| `raw/asx20/` | ASX top-20 universe (`mcap_20150630.csv`), dividends (DatAnalysis), `yahoo/` prices | AU-C |
| `_unused/` | Test exports not used by any analysis | none |

Do not move or edit files under `raw/vietnam/`, `frozen_vn_a/`, `vn_c_dev/` or
`raw/LSEG/E1VFVN30.HM.xlsx`: the holdout locks check their paths and hashes.

## Use of AI tools

I used AI coding assistants (Claude, Anthropic) under my direction to write and refactor code and documents.
Every review round mentioned in the trial logs ("independent review", "reviewer") was a fresh, read-only AI
session that re-derived the numbers with its own code. The research questions, the pre-registered designs,
the decisions recorded in the trial logs and the conclusions are my own, and I take responsibility for them.

## Run

```
pip install -e ".[dev]"
python -m pytest -q
```

Without the licensed data folder, 503 tests pass on synthetic data and 34 tests that check the
real data files, their pinned hashes or the holdout locks are skipped (see `tests/conftest.py`).

Each method's README lists its own commands. Backtests and paper trading only; no live trading.
