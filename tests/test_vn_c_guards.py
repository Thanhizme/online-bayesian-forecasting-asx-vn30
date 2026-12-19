"""VN-C round 3: the guards of the scripts that read results/ (economic.main, significance.load_forecasts / main), the
boundary rules of run.py (build_forecasts / build_signals / main diagnostics) and the strictness of the results reader.
Synthetic data in temporary folders only: the real results/ folder and trials.jsonl are never touched."""

import json

import numpy as np
import pandas as pd
import pytest

from test_vn_c_assemble import M_RET, _fake_slow_models, make_prices
from vietnam.method2_bocpd_vs_jump import bocpd, data_vnc, economic, provenance, run, significance

MSG = "after 2023-12-31"


@pytest.fixture
def no_log(monkeypatch):
    """provenance.start/end replaced: nothing is written to trials.jsonl, and `end` must never be reached by a guarded run."""
    calls = []
    monkeypatch.setattr(provenance, "start", lambda *a, **k: calls.append("start") or {})

    def end(*a, **k):
        raise AssertionError("end reached: guard missed")

    monkeypatch.setattr(provenance, "end", end)
    return calls


def _write_signals(folder, last_outcome="2023-12-29", n=60):
    d = pd.bdate_range("2023-09-01", periods=n)
    out = [x.strftime("%Y-%m-%d") for x in d + pd.offsets.BDay(2)]
    out[-1] = last_outcome
    pd.DataFrame({"date": d.strftime("%Y-%m-%d"), "outcome_end": out, "y_next": 0.001}).to_csv(folder / "signals_daily.csv", index=False)
    pd.DataFrame({"decision_idx": [1, 2], "lambda": [5.0, 15.0], "date": ["2023-09-04", "2023-10-02"]}).to_csv(folder / "jm_cv_lambda.csv", index=False)
    pd.DataFrame({"model": ["JM-fix", "JM-fix"], "lambda": [50.0, 50.0], "date": ["2023-09-04", "2023-10-02"], "r": [1, 2]}).to_csv(
        folder / "jm_refit_diagnosis.csv", index=False)


def _patch_dirs(monkeypatch, folder):
    for mod in (data_vnc, economic, significance):
        monkeypatch.setattr(mod, "RESULTS", folder)


def _stub_work(monkeypatch, mod, *names):
    def boom(*a, **k):
        raise AssertionError("work reached: guard missed")

    for n in names:
        monkeypatch.setattr(mod, n, boom)


# ------------------------------------------------------------------------------------------------ economic.main
def test_economic_main_rejects_an_outcome_end_after_2023(tmp_path, monkeypatch, no_log):
    _write_signals(tmp_path, last_outcome="2024-01-02")
    _patch_dirs(monkeypatch, tmp_path)
    _stub_work(monkeypatch, economic, "run_all", "posthoc")
    with pytest.raises(ValueError, match=MSG):
        economic.main("test")
    assert no_log == ["start"]  # the guard fires after the start record (as in the real run), before any work


def test_economic_main_reaches_the_work_when_the_files_are_valid(tmp_path, monkeypatch, no_log):
    """Power check of the test above: with outcome_end 2023-12-29 the guard lets the run through to `run_all`."""
    _write_signals(tmp_path, last_outcome="2023-12-29")
    _patch_dirs(monkeypatch, tmp_path)
    _stub_work(monkeypatch, economic, "run_all", "posthoc")
    with pytest.raises(AssertionError, match="work reached"):
        economic.main("test")


@pytest.mark.parametrize("name,bad", [("jm_cv_lambda.csv", "2024-01-02"), ("jm_refit_diagnosis.csv", "2024-02-01")])
def test_economic_main_rejects_late_dates_in_the_other_inputs(tmp_path, monkeypatch, no_log, name, bad):
    _write_signals(tmp_path)
    f = pd.read_csv(tmp_path / name)
    f.loc[len(f) - 1, "date"] = bad
    f.to_csv(tmp_path / name, index=False)
    _patch_dirs(monkeypatch, tmp_path)
    _stub_work(monkeypatch, economic, "run_all", "posthoc")
    with pytest.raises(ValueError, match=MSG):
        economic.main("test")


# ------------------------------------------------------------------------------------------------ significance
def _write_forecasts(folder, last_outcome="2023-12-29"):
    d = pd.bdate_range("2023-12-20", periods=6)
    rows = []
    for m in ("BOCPD-t", "STATIC-t"):
        for x in d:
            rows.append({"date": x.strftime("%Y-%m-%d"), "outcome_end": (x + pd.offsets.BDay(2)).strftime("%Y-%m-%d"), "model": m,
                         "var": 1e-4, "logscore": 3.0, "y_next": 0.001, "proxy_next": 1e-4})
    df = pd.DataFrame(rows)
    df.loc[df.index[-1], "outcome_end"] = last_outcome
    df.to_csv(folder / "forecasts_daily.csv", index=False)


def test_significance_load_forecasts_rejects_an_outcome_end_after_2023(tmp_path, monkeypatch):
    _write_forecasts(tmp_path, last_outcome="2024-01-02")
    _patch_dirs(monkeypatch, tmp_path)
    with pytest.raises(ValueError, match=MSG):
        significance.load_forecasts()
    with pytest.raises(ValueError, match=MSG):
        significance.load_scores()


def test_significance_load_forecasts_accepts_valid_and_checks_uniqueness(tmp_path, monkeypatch):
    _write_forecasts(tmp_path)
    _patch_dirs(monkeypatch, tmp_path)
    assert len(significance.load_forecasts()) == 12
    f = pd.read_csv(tmp_path / "forecasts_daily.csv")
    pd.concat([f, f.iloc[[0]]]).to_csv(tmp_path / "forecasts_daily.csv", index=False)
    with pytest.raises(ValueError, match="duplicate"):
        significance.load_forecasts()


def test_significance_main_rejects_an_outcome_end_after_2023(tmp_path, monkeypatch, no_log):
    _write_forecasts(tmp_path, last_outcome="2024-01-02")
    _patch_dirs(monkeypatch, tmp_path)
    _stub_work(monkeypatch, significance, "d_table", "extra_tables", "m1_table")
    with pytest.raises(ValueError, match=MSG):
        significance.main("test")
    assert no_log == ["start"]


def test_significance_main_reaches_the_work_when_the_file_is_valid(tmp_path, monkeypatch, no_log):
    _write_forecasts(tmp_path)
    _patch_dirs(monkeypatch, tmp_path)
    _stub_work(monkeypatch, significance, "d_table", "extra_tables", "m1_table")
    with pytest.raises(AssertionError, match="work reached"):
        significance.main("test")


# ------------------------------------------------------------------------------------------------ run.py boundaries
M = 60
Y = 0.1 * np.arange(M)
C = 100.0 + np.arange(M + 1)
HI, LO = C + 1.0, C - 1.0


def _fc(dates, first_dec):
    return run.build_forecasts(dates, Y, C, HI, LO, {"A": np.zeros(M - 2)}, {"A": np.ones(M - 2)}, first_dec)


def test_build_forecasts_outcome_boundary_is_exactly_2024_01_01():
    last_ok = pd.date_range(end="2023-12-31", periods=M)  # last outcome_end exactly 2023-12-31: accepted
    assert _fc(last_ok, 0).outcome_end.max() == pd.Timestamp("2023-12-31")
    on = pd.date_range(end="2024-01-01", periods=M)  # last outcome_end exactly 2024-01-01: refused
    assert on[-1] == pd.Timestamp("2024-01-01")
    with pytest.raises(ValueError, match="dev window"):
        _fc(on, 0)


def test_build_forecasts_decision_boundary_is_2015_01_01():
    d = pd.date_range("2014-12-31", periods=M)
    assert _fc(d, 1).date.min() == pd.Timestamp("2015-01-01")  # a decision exactly on 2015-01-01 is allowed (>=)
    with pytest.raises(ValueError, match="dev window"):
        _fc(d, 0)  # first decision 2014-12-31
    with pytest.raises(ValueError, match="dev window"):
        _fc(pd.bdate_range("2014-03-03", periods=M), 5)  # a decision well inside 2014


def test_build_signals_outcome_boundary_is_exactly_2024_01_01():
    econ, end = 30, M - 2
    w = {"A": np.ones(M)}
    ok = pd.date_range(end="2023-12-31", periods=M)
    assert run.build_signals(ok, Y, econ, end, w).outcome_end.max() == pd.Timestamp("2023-12-31")
    with pytest.raises(ValueError, match="2024"):
        run.build_signals(pd.date_range(end="2024-01-01", periods=M), Y, econ, end, w)


@pytest.mark.parametrize("pos,fails", [(30, True), (29, False), (M - 3, True), (M - 2, False), (45, True)])
def test_build_signals_nan_rule_at_the_exact_edges(pos, fails):
    """econ = 30, end = M-2: a NaN at index 30 (exactly econ) and at M-3 (the last decision) is an error; a NaN at 29
    (the last cash day before the economics start) and at M-2 (outside the slice) is not."""
    econ, end = 30, M - 2
    w = np.ones(M)
    w[pos] = np.nan
    d = pd.bdate_range("2015-01-02", periods=M)
    if fails:
        with pytest.raises(ValueError, match="NaN weight"):
            run.build_signals(d, Y, econ, end, {"A": w})
    else:
        s = run.build_signals(d, Y, econ, end, {"A": w})
        assert not s["A"].isna().any()
        if pos == 29:
            assert s["A"].iloc[29 - (econ - 20)] == 0.0  # cash


def test_main_grid600_diagnostic_uses_the_600_grid(tmp_path, monkeypatch):
    """diagnostics.json['grid600_vs_300_signal_agreement'] must compare the BOCPD-t signal (grid 300) with the one from
    the run on grid 600. Through a spy, the 600-grid hysteresis signal is the 300-grid one flipped on every 4th index, so
    the expected agreement is known exactly; a diagnostic computed from any other run gives 1.0."""
    _fake_slow_models(monkeypatch, M_RET)
    df = make_prices()
    grids = []
    orig_run, orig_sig = bocpd.bocpd_run, bocpd.bocpd_signal
    last_main = {}

    def spy_run(y, kind, H, G):
        grids.append(G)
        return {**orig_run(y, kind, H, G), "_G": G}

    def spy_sig(res, ref_start, *a, **k):
        s = orig_sig(res, ref_start, *a, **k)
        if res["_G"] == run.GRID_MAIN:
            last_main["w"] = s["w_hyst"].copy()  # the BOCPD-t main signal is computed just before the 600-grid one
        elif res["_G"] == run.GRID_ALT:
            w = last_main["w"].copy()
            w[::4] = 1.0 - w[::4]
            s = {**s, "w_hyst": w}
        return s

    class _Ex:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def submit(self, fn, *args):
            return run._Now(fn(*args))

    monkeypatch.setattr(bocpd, "bocpd_run", spy_run)
    monkeypatch.setattr(bocpd, "bocpd_signal", spy_sig)
    monkeypatch.setattr(run, "ProcessPoolExecutor", lambda max_workers=None: _Ex())
    monkeypatch.setattr(run.data_vnc, "load_vn30", lambda: df)
    monkeypatch.setattr(run.provenance, "start", lambda *a, **k: {})
    monkeypatch.setattr(run.provenance, "end", lambda *a, **k: {})
    monkeypatch.setattr(run, "RESULTS", tmp_path)
    run.main("test")
    assert grids.count(run.GRID_ALT) == 1 and grids.count(run.GRID_MAIN) == 5
    diag = json.loads((tmp_path / "diagnostics.json").read_text(encoding="utf-8"))
    idx = np.arange(diag["econ_idx"], len(df) - 1 - 2)  # econ .. end-1
    expected = 1.0 - float(np.mean(idx % 4 == 0))
    assert diag["grid600_vs_300_signal_agreement"] == pytest.approx(expected, abs=1e-12)
    assert expected < 0.8
    for f in ("forecasts_daily.csv", "signals_daily.csv", "density_summary.csv", "jm_cv_lambda.csv", "jm_refit_diagnosis.csv"):
        assert (tmp_path / f).exists()


# ------------------------------------------------------------------------------------------------ _read_results strictness
def test_read_results_equal_dates_under_different_keys_allowed_equal_within_a_key_rejected(tmp_path):
    p = tmp_path / "f.csv"
    p.write_text("date,model,x\n2020-01-02,a,1\n2020-01-02,b,2\n2020-01-03,a,3\n2020-01-03,b,4\n", encoding="utf-8")
    assert len(data_vnc._read_results(p, ("date",), ("date", "model"))) == 4  # same date, different model: fine
    # the same date twice under ONE key (different r, so not a duplicate row): must fail the strict increase
    p.write_text("date,model,r\n2020-01-02,a,1\n2020-01-02,a,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="strictly increasing"):
        data_vnc._read_results(p, ("date",), ("model", "r"), sorted_within=("model",))
    # equal dates under different keys are fine
    p.write_text("date,model,r\n2020-01-02,a,1\n2020-01-02,b,2\n", encoding="utf-8")
    assert len(data_vnc._read_results(p, ("date",), ("model", "r"), sorted_within=("model",))) == 2
