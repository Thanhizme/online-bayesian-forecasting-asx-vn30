"""VN-C holdout end to end on SYNTHETIC prices appended to the real dev file, with a fake VN-A and a lock in a temporary
repository (preflight part (c)). The synthetic run is shared by the tests of this module (about 30 s)."""

import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from core import trials
from vietnam.method2_bocpd_vs_jump import run
from vietnam.method2_bocpd_vs_jump.holdout import guard as g
from vietnam.method2_bocpd_vs_jump.holdout import run_holdout as rh


# ---- isolation: no holdout test may touch the real trials.jsonl, results/, mirrors or .git state (incident of 2026-11-26, see trials.md)
import hashlib as _hl

_REAL = {"trials": g.TRIALS, "results": g.RESULTS, "mirror": g.MIRROR, "freeze": g.FREEZE_MIRROR,
         "state": g.ROOT / ".git" / "vn_c_holdout", "vn_a": g.ROOT / ".git" / "vn_a_holdout",
         "dev_results": g.ROOT / "vietnam" / "method2_bocpd_vs_jump" / "results", "plan_md": g.PLAN_PATH.parent / "HOLDOUT_PLAN.md",
         "plan_json": g.PLAN_PATH}


def _tree(p):
    """SHA-256 of the CONTENTS of a file, or of every file below a directory (relative name -> hash); None if absent."""
    if not p.exists():
        return None
    if p.is_file():
        return _hl.sha256(p.read_bytes()).hexdigest()
    return {x.relative_to(p).as_posix(): _hl.sha256(x.read_bytes()).hexdigest() for x in sorted(p.rglob("*")) if x.is_file()}


def _real_snapshot():
    return {k: _tree(v) for k, v in _REAL.items()}


@pytest.fixture(scope="module", autouse=True)
def _real_files_unchanged_by_this_module():
    before = _real_snapshot()
    yield
    assert _real_snapshot() == before, "a holdout test changed the real trials.jsonl, results/, mirrors or .git state"


@pytest.fixture(autouse=True)
def _redirect_real_outputs(tmp_path_factory):
    """Every test writes its trials, results and mirrors into a temporary directory, whatever it monkeypatches.
    Own MonkeyPatch (not the `monkeypatch` fixture): that one is undone after the sandbox of a test has exited and would put back stale values."""
    d = tmp_path_factory.mktemp("redirected")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(g, "TRIALS", d / "trials.jsonl")
        mp.setattr(g, "RESULTS", d / "results")
        mp.setattr(g, "MIRROR", d / "holdout_openings.jsonl")
        mp.setattr(g, "FREEZE_MIRROR", d / "freeze.json")
        yield


def _real_state():
    d = Path(subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=g.ROOT, capture_output=True, text=True, check=True).stdout.strip())
    d = d if d.is_absolute() else g.ROOT / d
    return {name: sorted((p.name, p.stat().st_size) for p in (d / name).iterdir()) if (d / name).exists() else None
            for name in ("vn_c_holdout", "vn_a_holdout")}


@pytest.fixture(scope="module")
def syn(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("vnc_e2e")
    before = _real_state()
    events, mp = [], pytest.MonkeyPatch()

    def spy(obj, name, label):
        real = getattr(obj, name)

        def wrapped(*a, **k):
            events.append(label(*a, **k))
            return real(*a, **k)

        mp.setattr(obj, name, wrapped)

    spy(g, "begin", lambda step, *a, **k: ("begin", step))
    spy(g, "finish", lambda step, *a, **k: ("finish", step))
    spy(trials, "log_trial", lambda log_path, name, *a, **k: ("log", name))
    spy(run, "assemble", lambda df, ex=None: ("assemble", str(df.index[0].date()), str(df.index[-1].date())))
    spy(rh, "_print_forecast", lambda *a: ("print", "forecast"))
    spy(rh, "_print_statistics", lambda *a: ("print", "statistics"))
    try:
        res = rh.synthetic_end_to_end(tmp, on_load=lambda: events.append(("load",)))
    finally:
        mp.undo()
    return {"res": res, "events": events, "tmp": tmp, "before": before}


def test_events_happen_in_the_planned_order(syn):
    ev = syn["events"]
    end = syn["res"]["end"]
    assert ev == [
        ("begin", "vnc_forecast"), ("log", "vnc_holdout_forecast:start"), ("load",), ("assemble", "2012-02-06", end),
        ("log", "vnc_holdout_forecast:end"), ("finish", "vnc_forecast"), ("print", "forecast"),
        ("begin", "vnc_statistics"), ("log", "vnc_holdout_statistics:start"), ("log", "vnc_holdout_statistics:end"),
        ("finish", "vnc_statistics"), ("print", "statistics")]


def test_one_continuous_run_since_2012_is_used_for_everything(syn):
    """State carried over 2024 (§6.4): a single assemble call on the whole path, no restart; the CV of lambda spans dev and holdout."""
    assert [e for e in syn["events"] if e[0] == "assemble"] == [("assemble", "2012-02-06", syn["res"]["end"])]
    lam = pd.read_csv(syn["res"]["results_dir"] / "vnc_jm_cv_lambda_holdout_daily.csv", parse_dates=["date"])
    assert lam["date"].min() < pd.Timestamp("2017-02-01") and lam["date"].max() > pd.Timestamp("2026-01-01")
    assert (lam["date"] >= "2024-01-01").sum() >= 20 and (lam["date"] < "2024-01-01").sum() >= 80


def test_continuity_no_nan_and_counts(syn):
    r = syn["res"]
    assert all(v <= 1e-12 for k, v in r["continuity"].items() if not k.startswith("n_"))
    assert r["continuity"]["n_signal_rows"] == 1766 and r["continuity"]["n_forecast_rows"] == 22450  # the whole dev tables
    fc, sg = r["forecasts"], r["signals"]
    hold = fc[fc["date"] >= "2024-01-01"]
    assert r["n_days"] == 3695 and r["n_holdout_decisions"] == 718
    assert hold.groupby("model").size().nunique() == 1 and hold.groupby("model").size().iloc[0] == 718
    assert not hold.isna().any().any() and not sg[sg["date"] >= "2024-01-01"].isna().any().any()
    assert fc["outcome_end"].max() == sg["outcome_end"].max() == pd.Timestamp(r["end"])
    dev_rows = fc[fc["date"] <= "2023-12-27"]
    assert dev_rows["outcome_end"].max() <= pd.Timestamp("2023-12-29")


def test_forecast_step_prints_only_counts_and_hashes(syn):
    text = (syn["tmp"] / "steps.log").read_text(encoding="utf-8")
    part = text.split("Kỳ vọng ghi trước")[0].strip().splitlines()
    assert part[0] == "vnc_forecast done (counts and hashes only)"
    assert all(re.fullmatch(r"  (n_\w+: \d+|sha256 \S+: [0-9a-f]{64})", x) for x in part[1:]), part
    assert not re.search(r"sharpe|logscore|ann_return", "\n".join(part))
    forecast_log = [json.loads(x) for x in (syn["tmp"] / "repo" / "pkg" / "trials.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [r["trial"] for r in forecast_log] == ["vnc_holdout_forecast:start", "vnc_holdout_forecast:end",
                                                  "vnc_holdout_statistics:start", "vnc_holdout_statistics:end"]
    assert {r["split"] for r in forecast_log} == {"holdout"}
    assert set(forecast_log[1]["results"]) == {"n_forecast_rows", "n_holdout_forecast_rows", "n_signal_rows", "n_holdout_decisions",
                                               "n_models", "sha256", "continuity_max_abs_diff"}
    assert forecast_log[0]["config"]["reassignments"] == rh.REASSIGNMENTS and "py_sha256" in forecast_log[0]["config"]


def test_statistics_outputs(syn):
    r, tabs = syn["res"], syn["res"]["tables"]
    assert {"dm_main", "dm_yearly", "dm_qlike", "dm_all_models", "economic_table", "economic_lag", "economic_boot", "economic_breakeven",
            "economic_posthoc_vs_constant", "economic_posthoc_yearly", "economic_posthoc_lambda", "combo_table", "combo_contrast",
            "combo_vs_constant", "combo_return_corr", "etf_info", "etf_table", "etf_contrast", "etf_table_anomaly_sensitivity",
            "etf_contrast_anomaly_sensitivity"} == set(tabs)
    assert tabs["dm_main"]["T"].tolist() == [718] * 4 and tabs["dm_main"]["test"].tolist() == ["D1", "D2", "D3", "D4"]
    assert not tabs["dm_main"].isna().any().any()
    sg = r["signals"]
    hold = sg[sg["date"] >= "2024-01-01"]
    assert hold["BOCPD-hyst"].nunique() == 2 and hold["JM-CV"].nunique() == 2  # the synthetic regimes make the signals switch
    t = tabs["economic_table"]
    for name in ("BOCPD-hyst", "JM-CV", "HMM2", "VolTarget"):  # average weight over the holdout = mean of the signal that was carried over
        got = t[(t["strategy"] == name) & (t["cost_bps_side"] == 27.5)]["avg_weight"].iloc[0]
        assert np.isclose(got, hold[name].mean()), name
    assert t[(t["strategy"] == "B&H") & (t["cost_bps_side"] == 27.5)]["avg_weight"].iloc[0] == 1.0
    ct = tabs["combo_table"]
    assert set(ct["row"]) == {"SW-C", "VT-A(R3)", "VT-A(R0) [chọn theo dev]", "C-main", "Mua-giữ"} and len(ct) == 15
    assert np.isclose(ct[(ct["row"] == "SW-C") & (ct["cost_bps_side"] == 27.5)]["avg_weight"].iloc[0], hold["BOCPD-hyst"].mean())
    assert np.isclose(ct[(ct["row"] == "Mua-giữ") & (ct["cost_bps_side"] == 27.5)]["cash_share"].iloc[0], 0.0)
    cm = tabs["combo_contrast"]
    assert cm["rho_holdout"].notna().all() and cm["T"].tolist() == [718] * 3 and cm["mde_plan"].iloc[0] == 1.0 and np.isclose(cm["mde_holdout"].iloc[0], rh.mde(cm["rho_holdout"].iloc[0], 718))
    # the saved files are the tables
    for name, tab in tabs.items():
        assert len(pd.read_csv(r["results_dir"] / f"vnc_{name}_holdout.csv")) == len(tab)


def test_vt_a_r3_is_recomputed_from_the_first_holdout_decision(syn):
    r = syn["res"]
    va = r["fake_vn_a"]
    h = va[(va["model"] == rh.MODEL_A) & (va["date"] >= "2024-01-01")].sort_values("date")["var"].to_numpy()
    y = r["signals"].query("date >= '2024-01-01'")["y_next"].to_numpy()
    from core import backtest

    w = backtest.positions(h, backtest.BacktestConfig(rh.SIGMA_STAR_A, **backtest.RULES["R3"]))
    want = backtest.metrics(backtest.run(None, y, backtest.BacktestConfig(rh.SIGMA_STAR_A, cost_bps_side=27.5), w=w))["sharpe"]
    ct = r["tables"]["combo_table"]
    assert np.isclose(ct[(ct["row"] == "VT-A(R3)") & (ct["cost_bps_side"] == 27.5)]["sharpe"].iloc[0], want)


def test_holdout_outputs_use_no_future_data(syn):
    """Prices after day p change nothing at decisions up to day p: forecasts, variances and every signal."""
    r = syn["res"]
    df = r["prices"].copy()
    p = len(df) - 150
    m = len(df) - p - 1
    mult = np.exp(np.cumsum(0.05 * np.random.default_rng(3).standard_normal(m)))
    df.iloc[p + 1:] = df.iloc[p + 1:].to_numpy() * mult[:, None]
    out = rh.assemble(df, df.index[-1])
    cut = df.index[p]
    a, b = r["forecasts"], out.forecasts
    a, b = a[a["date"] <= cut].reset_index(drop=True), b[b["date"] <= cut].reset_index(drop=True)
    assert len(a) > 20000 and a[["date", "model"]].equals(b[["date", "model"]])
    assert np.array_equal(a["var"].to_numpy(), b["var"].to_numpy())
    sa, sb = r["signals"], out.signals
    sa, sb = sa[sa["date"] <= cut].reset_index(drop=True), sb[sb["date"] <= cut].reset_index(drop=True)
    cols = [c for c in sa.columns if c not in ("outcome_end", "y_next")]
    assert len(sa) > 1800 and sa[cols].equals(sb[cols])
    assert not out.forecasts["var"].equals(r["forecasts"]["var"])  # the perturbation did something


def test_the_real_repository_was_not_touched(syn):
    assert _real_state() == syn["before"]


def test_the_etf_line_runs_on_a_fake_xlsx_inside_the_statistics_step(syn):
    tabs = syn["res"]["tables"]
    info = tabs["etf_info"].iloc[0]
    assert info["status"] == "ok" and info["T"] == 718 and info["n_anomaly_days_holdout"] >= 0 and info["anomaly_threshold_abs_logret"] == 0.07
    assert set(tabs["etf_table"]["row"]) == {"BOCPD-hyst", "JM-CV", "VT-A(R3)", "Mua-giữ ETF"} and len(tabs["etf_table"]) == 12
    assert tabs["etf_contrast"]["block"].tolist() == [21, 10, 63] and not tabs["etf_table"].isna().any().any()
    for name in ("etf_info", "etf_table", "etf_contrast"):  # saved next to the other tables, and part of the outputs of the step
        assert (syn["res"]["results_dir"] / f"vnc_{name}_holdout.csv").exists()
    assert not any("etf" in str(e).lower() for e in syn["events"] if e[0] == "log" and "forecast" in e[1])  # not in vnc_forecast
