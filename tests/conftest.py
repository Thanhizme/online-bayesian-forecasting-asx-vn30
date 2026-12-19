from pathlib import Path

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


# ---------------------------------------------------------------- tests that need local data
# The public repository has no price data (licences) and no freeze tags. These tests check the
# real data files, their pinned hashes or the holdout locks, so they are skipped when the
# local data folder is absent. With the data in place (private repository) they all run.
NEEDS_LOCAL_DATA = {
    "tests/test_vn_c_data.py::test_pinned_hashes_match_the_real_files_and_the_vn_a_lock",
    "tests/test_vn_c_holdout_e2e.py::test_continuity_no_nan_and_counts",
    "tests/test_vn_c_holdout_e2e.py::test_events_happen_in_the_planned_order",
    "tests/test_vn_c_holdout_e2e.py::test_forecast_step_prints_only_counts_and_hashes",
    "tests/test_vn_c_holdout_e2e.py::test_holdout_outputs_use_no_future_data",
    "tests/test_vn_c_holdout_e2e.py::test_one_continuous_run_since_2012_is_used_for_everything",
    "tests/test_vn_c_holdout_e2e.py::test_statistics_outputs",
    "tests/test_vn_c_holdout_e2e.py::test_the_etf_line_runs_on_a_fake_xlsx_inside_the_statistics_step",
    "tests/test_vn_c_holdout_e2e.py::test_the_real_repository_was_not_touched",
    "tests/test_vn_c_holdout_e2e.py::test_vt_a_r3_is_recomputed_from_the_first_holdout_decision",
    "tests/test_vn_c_holdout_guard.py::test_dev_logs_and_results_are_not_traces",
    "tests/test_vn_c_holdout_pieces.py::test_after_a_freeze_altering_the_live_results_does_not_change_the_preflight_inputs",
    "tests/test_vn_c_holdout_pieces.py::test_etf_build_cuts_the_file_at_the_plan_holdout_end_and_ignores_junk_after_it",
    "tests/test_vn_c_holdout_pieces.py::test_etf_line_is_dropped_with_a_reason_and_never_raises",
    "tests/test_vn_c_holdout_pieces.py::test_etf_reader_on_a_real_xlsx_with_unparseable_cells_after_the_cut",
    "tests/test_vn_c_holdout_pieces.py::test_forecast_step_guards",
    "tests/test_vn_c_holdout_pieces.py::test_forecast_step_stops_before_assembling_if_the_dev_prices_differ",
    "tests/test_vn_c_holdout_pieces.py::test_inside_the_sandbox_the_resolved_frozen_inputs_are_used_not_the_live_files",
    "tests/test_vn_c_holdout_pieces.py::test_preflight_etf_prints_counts_only_on_a_fake_file",
    "tests/test_vn_c_holdout_pieces.py::test_preflight_etf_report_has_bad_date_rows_and_the_reader_version",
    "tests/test_vn_c_holdout_pieces.py::test_read_dev_results_reads_the_frozen_copies",
    "tests/test_vn_c_holdout_pieces.py::test_text_cut_reader_reproduces_the_dev_file_exactly_without_parsing_2024",
    "tests/test_vn_c_holdout_pieces.py::test_the_synthetic_preflight_resolves_the_dev_inputs_before_entering_the_sandbox",
    "tests/test_vn_c_pipeline.py::test_real_plan_matches_its_hash_file",
}
LOCAL_DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "vn_c_dev" / "vn30_to_2023.csv"


def pytest_collection_modifyitems(config, items):
    if LOCAL_DATA_FILE.exists():
        return
    skip = pytest.mark.skip(reason="needs the licensed local data (not in the public repository)")
    for item in items:
        if item.nodeid.split("[")[0] in NEEDS_LOCAL_DATA:
            item.add_marker(skip)
