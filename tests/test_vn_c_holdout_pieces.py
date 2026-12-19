"""VN-C holdout: the pieces of run_holdout.py on small synthetic data (no real price, no lock)."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from core import backtest
from vietnam import data
from vietnam.method2_bocpd_vs_jump import economic, run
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

S_A = rh.SIGMA_STAR_A
START = pd.Timestamp("2024-01-01")
TOL = 1e-12


def decisions(n=60, start="2024-01-02", seed=0):
    d = pd.bdate_range(start, periods=n + 2)
    rng = np.random.default_rng(seed)
    sig = pd.DataFrame({"outcome_end": d[2:], "y_next": 0.01 * rng.standard_normal(n),
                        "BOCPD-hyst": (rng.random(n) > 0.4).astype(float)}, index=pd.DatetimeIndex(d[:n], name="date"))
    h = S_A**2 * np.exp(0.7 * rng.standard_normal(n))
    return sig, h


def plan_stub():
    return {"sigma_star_A": S_A, "holdout_start": "2024-01-01", "seeds": {"bootstrap": economic.BOOT_SEED}, "rho": {"SW-C_vs_VT-A(R3)": 0.5}, "mde": {"SW-C_vs_VT-A(R3)": 1.0}}


# ------------------------------------------------------------------ combined table definitions
def test_c_main_equals_vt_a_r0_when_the_switch_is_always_on():
    sig, h = decisions()
    W = rh.combo_weights(np.ones(len(h)), h)
    assert np.array_equal(W["C-main"], W["VT-A(R0) [chọn theo dev]"])
    assert np.array_equal(W["VT-A(R3)"], backtest.positions(h, backtest.BacktestConfig(S_A, rebalance_every=5)))
    assert np.array_equal(W["VT-A(R0) [chọn theo dev]"], backtest.positions(h, backtest.BacktestConfig(S_A)))


def test_c_main_equals_the_switch_when_the_forecast_equals_sigma_star_squared():
    s = (np.random.default_rng(1).random(50) > 0.5).astype(float)
    W = rh.combo_weights(s, np.full(50, S_A**2))  # target = 1 on day one: |1 - 0| > 0.05, so the virtual position is 1 from the start
    assert np.array_equal(W["C-main"], s) and np.array_equal(W["SW-C"], s)
    assert (W["VT-A(R3)"] == 1).all() and (W["VT-A(R0) [chọn theo dev]"] == 1).all() and (W["Mua-giữ"] == 1).all()


def test_c_main_uses_a_virtual_position_that_moves_while_the_switch_is_off():
    h = np.r_[np.full(5, S_A**2), np.full(5, 16 * S_A**2)]  # forecast vol 4x sigma*: target 0.25
    s = np.r_[np.ones(5), np.zeros(3), np.ones(2)]
    w = rh.combo_weights(s, h)["C-main"]
    assert np.allclose(w, [1, 1, 1, 1, 1, 0, 0, 0, 0.25, 0.25])  # u falls to 0.25 on day 6 while s = 0 and is already there on return


def test_r3_changes_only_every_fifth_decision_and_starts_from_cash_at_the_first_holdout_decision():
    _, h = decisions(80, seed=3)
    w = rh.combo_weights(np.ones(80), h)["VT-A(R3)"]
    assert all(k % 5 == 0 for k in np.flatnonzero(np.abs(np.diff(np.r_[0.0, w])) > 0))


def test_combo_weights_have_no_look_ahead():
    sig, h = decisions(80, seed=4)
    s = sig["BOCPD-hyst"].to_numpy()
    a = rh.combo_weights(s, h)
    h2, s2 = h.copy(), s.copy()
    h2[50:] *= 7.0
    s2[50:] = 1 - s2[50:]
    b = rh.combo_weights(s2, h2)
    for k in a:
        assert np.array_equal(a[k][:50], b[k][:50]), k


# ------------------------------------------------------------------ matching with VN-A
def va_frame(sig, h, model=rh.MODEL_A):
    return pd.DataFrame({"date": sig.index, "outcome_end": sig["outcome_end"].to_numpy(), "model": model, "var": h,
                         "y_next": sig["y_next"].to_numpy()})


def test_match_vn_a_returns_h_and_ignores_dev_rows_and_other_models():
    sig, h = decisions()
    old = va_frame(sig, h).iloc[:3].assign(date=pd.to_datetime(["2023-12-20", "2023-12-21", "2023-12-22"]))
    other = va_frame(sig, h * 2, "EWMA(0.94)")
    va = pd.concat([old, other, va_frame(sig, h)]).sample(frac=1, random_state=0)  # unordered
    assert np.array_equal(rh.match_vn_a(sig, va, START), h)


@pytest.mark.parametrize("bad", ["missing", "extra", "outcome", "y", "dup", "nan", "zero"])
def test_match_vn_a_stops(bad):
    sig, h = decisions()
    va = va_frame(sig, h)
    if bad == "missing":
        va = va.iloc[1:]
    elif bad == "extra":
        va = pd.concat([va, va.iloc[[-1]].assign(date=va["date"].iloc[-1] + pd.Timedelta(days=3))])
    elif bad == "outcome":
        va.loc[5, "outcome_end"] += pd.Timedelta(days=1)
    elif bad == "y":
        va.loc[5, "y_next"] += 2e-10
    elif bad == "dup":
        va = pd.concat([va, va.iloc[[3]]])
    elif bad == "nan":
        va.loc[5, "var"] = np.nan
    else:
        va.loc[5, "var"] = 0.0
    with pytest.raises(ValueError):
        rh.match_vn_a(sig, va, START)
    va2 = va_frame(sig, h)
    va2.loc[5, "y_next"] += 5e-11  # within tolerance
    rh.match_vn_a(sig, va2, START)


def test_vn_a_r3_check():
    sig, h = decisions(80, seed=5)
    y = sig["y_next"].to_numpy()
    w = rh.combo_weights(np.ones(80), h)["VT-A(R3)"]
    stored = []
    for rule in ("R0", "R3"):
        pnl = backtest.run(h, y, backtest.BacktestConfig(S_A, cost_bps_side=27.5, **backtest.RULES[rule]))
        stored.append({"model": rh.MODEL_A, "rule": rule, "cost_bps_rt": 55.0, **backtest.metrics(pnl)})
    stored = pd.DataFrame(stored)
    assert max(rh.check_vn_a_r3(w, y, stored).values()) < 1e-12
    bad = stored.copy()
    bad.loc[bad["rule"] == "R3", "sharpe"] += 1e-9
    with pytest.raises(ValueError, match="differs"):
        rh.check_vn_a_r3(w, y, bad)
    with pytest.raises(ValueError, match="0 rows"):
        rh.check_vn_a_r3(w, y, stored[stored["rule"] != "R3"])


def test_combo_tables_by_hand():
    sig, h = decisions(120, seed=6)
    y = sig["y_next"].to_numpy()
    t = rh.combo_tables(sig, h, plan_stub(), None, B=100)
    tab = t["combo_table"].set_index(["row", "cost_bps_side"])
    for name, w in rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h).items():
        for c in (15.0, 27.5, 55.0):
            r = w * np.expm1(y) - np.abs(np.diff(np.r_[0.0, w])) * c / 1e4
            assert np.isclose(tab.loc[(name, c), "sharpe"], r.mean() / r.std(ddof=1) * np.sqrt(252))
            assert np.isclose(tab.loc[(name, c), "avg_weight"], w.mean())
    con = t["combo_contrast"]
    assert con["block"].tolist() == [21, 10, 63]
    assert set(con["pair"]) == {"SW-C - VT-A(R3)"} and np.isclose(con["mde_holdout"].iloc[0], rh.mde(con["rho_holdout"].iloc[0], 120))
    vs = t["combo_vs_constant"]
    row = vs[(vs["row"] == "SW-C") & (vs["block"] == 21)].iloc[0]
    wbar = rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h)["SW-C"].mean()
    assert np.isclose(row["avg_exposure"], wbar)
    rc = np.full(120, wbar) * np.expm1(y) - np.r_[wbar, np.zeros(119)] * 27.5 / 1e4  # enters from cash, pays w-bar x cost once, never rebalances
    assert np.isclose(economic.net_returns(np.full(120, wbar), y, 27.5)["ret"].to_numpy(), rc).all()


def test_the_pair_bootstrap_uses_one_index_matrix_and_the_combo_seed():
    sig, h = decisions(150, seed=7)
    t = rh.combo_tables(sig, h, plan_stub(), None, B=300)["combo_contrast"]
    y = sig["y_next"].to_numpy()
    W = rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h)
    ra, rb = (economic.net_returns(W[k], y, 27.5)["ret"].to_numpy() for k in ("SW-C", "VT-A(R3)"))
    want = economic.sharpe_diff_bootstrap(ra, rb, 21, 300, economic.BOOT_SEED)
    got = t[t["block"] == 21].iloc[0]
    assert got["diff"] == want["diff"] and got["lo"] == want["lo"] and got["hi"] == want["hi"]
    # identical series: the paired difference is exactly 0 in every sample
    z = economic.sharpe_diff_bootstrap(ra, ra, 21, 200, 1)
    assert z["lo"] == z["hi"] == 0.0


# ------------------------------------------------------------------ MDE, rho, T
def test_mde_formula():
    assert np.isclose(rh.mde(0.0, 252), 2.8 * np.sqrt(2))
    assert np.isclose(rh.mde(0.5, 716), 2.8 * np.sqrt(252) * np.sqrt(1 / 716))
    assert rh.mde(0.9, 716) < rh.mde(0.1, 716)


def test_dev_rho_by_hand_and_window():
    rng = np.random.default_rng(0)
    d = pd.bdate_range("2016-11-01", "2024-01-31")
    n = len(d)
    sig = pd.DataFrame({"date": d[:-2], "outcome_end": d[2:], "y_next": 0.01 * rng.standard_normal(n - 2),
                        "BOCPD-hyst": (rng.random(n - 2) > 0.5).astype(float), "JM-CV": (rng.random(n - 2) > 0.5).astype(float)})
    h = S_A**2 * np.exp(0.5 * rng.standard_normal(n - 2))
    va = pd.DataFrame({"date": sig["date"], "outcome_end": sig["outcome_end"], "model": rh.MODEL_A, "var": h, "y_next": sig["y_next"]})
    out = rh.dev_rho(sig, va)
    win = (sig["date"] >= "2017-01-01") & (sig["date"] <= "2023-12-27")
    assert out["first"] >= "2017-01-01" and out["last"] <= "2023-12-27" and out["n_common_days"] == int(win.sum())
    s, y, hh = sig[win], sig.loc[win, "y_next"].to_numpy(), h[win.to_numpy()]
    net = lambda w: np.asarray(w) * np.expm1(y) - np.abs(np.diff(np.r_[0.0, w])) * 27.5 / 1e4  # noqa: E731
    r3 = backtest.positions(hh, backtest.BacktestConfig(S_A, rebalance_every=5))
    assert np.isclose(out["SW-C_vs_VT-A(R3)"], np.corrcoef(net(s["BOCPD-hyst"]), net(r3))[0, 1])
    assert np.isclose(out["BOCPD-hyst_vs_JM-CV"], np.corrcoef(net(s["BOCPD-hyst"]), net(s["JM-CV"]))[0, 1])
    with pytest.raises(ValueError, match="y_next"):
        rh.dev_rho(sig, va.assign(y_next=va["y_next"] + 1e-6))


def test_holdout_T_counts_decisions_from_the_source_calendar(monkeypatch):
    days = pd.bdate_range("2023-12-20", "2024-02-02")
    only_one = pd.DatetimeIndex([pd.Timestamp("2024-01-13")])  # a Saturday present in a single source only: not a trading day
    srcs = {"cafef": days, "vci": days.append(only_one), "dnse": days[10:], "vni": days}
    monkeypatch.setattr(rh.data, "source_dates", lambda n: srcs[n])
    end = pd.Timestamp("2024-01-31")
    cal = days[days <= end]
    assert rh.holdout_T(end) == int((cal >= "2024-01-01").sum() - 2)
    assert rh.holdout_T(pd.Timestamp("2024-02-02")) == int((days >= "2024-01-01").sum() - 2)


def test_real_plan_is_consistent():
    plan = json.loads((Path(g.__file__).parent / "holdout_plan.json").read_text(encoding="utf-8"))
    vn_a = json.loads((g.ROOT / rh.VN_A_PLAN).read_text(encoding="utf-8"))
    assert plan["frozen_tag"] == "pre-holdout-vn-c" and plan["not_before"] == "2026-12-20" and plan["holdout_end"] == "2026-11-20"
    assert {k: plan["data_sha256"][k] for k in rh.RAW_KEYS} == {k: vn_a["data_sha256"][k] for k in rh.RAW_KEYS}
    assert plan["sigma_star_A"] == vn_a["sigma_star"] == rh.SIGMA_STAR_A
    assert {k: plan["environment"][k] for k in vn_a["environment"]} == vn_a["environment"] and plan["environment"]["numba"] == "0.64.0"
    assert plan["data_sha256"]["data/vn_c_dev/vn30_to_2023.csv"].startswith("69c631")
    assert plan["data_sha256"]["vietnam/method2_bocpd_vs_jump/results/forecasts_daily.csv"].startswith("f789468e")
    assert plan["data_sha256"]["vietnam/method2_bocpd_vs_jump/results/signals_daily.csv"].startswith("f9618d9d")
    for k, r in plan["rho"].items():
        assert -1 < r < 1 and np.isclose(plan["mde"][k], rh.mde(r, plan["T_holdout"]))
    assert 700 < plan["T_holdout"] < 730 and plan["reassignments"] == rh.REASSIGNMENTS


# ------------------------------------------------------------------ reassigned constants are restored
def test_reassigned_constants_are_restored():
    a, b = run.LAST_OUTCOME, economic.ECON_START
    with rh._assemble_env(pd.Timestamp("2026-11-20")):
        assert run.LAST_OUTCOME == pd.Timestamp("2026-11-21")
    with pytest.raises(RuntimeError):
        with rh._economic_env(START):
            assert economic.ECON_START == pd.Timestamp("2024-01-01")
            raise RuntimeError
    assert (run.LAST_OUTCOME, economic.ECON_START) == (a, b)
    assert set(rh.REASSIGNMENTS) == {"run.LAST_OUTCOME", "economic.ECON_START"}


# ------------------------------------------------------------------ economics: state carried over 2024
def signal_frame():
    d = pd.bdate_range("2023-11-01", "2024-03-29")
    n = len(d)
    rng = np.random.default_rng(1)
    sig = pd.DataFrame({"date": d, "outcome_end": d + pd.Timedelta(days=2), "y_next": 0.01 * rng.standard_normal(n)})
    sig["BOCPD-hyst"] = np.where(d < "2023-12-10", 0.0, 1.0)  # long since December: already long on the first holdout day
    sig["BOCPD-half"] = 0.5
    for c in ("JM-CV", "JM-fix", "JM-vol", "HMM2"):
        sig[c] = (rng.random(n) > 0.5).astype(float)
    sig["VolTarget"] = rng.random(n)
    for lam in (5, 15):
        sig[f"JM-lam{lam}"] = (rng.random(n) > 0.5).astype(float)
    lam = pd.DataFrame({"decision_idx": [1, 2, 3], "lambda": [5.0, 15.0, 5.0], "date": pd.to_datetime(["2023-11-01", "2024-01-02", "2024-02-01"])})
    return sig, lam


def test_state_is_carried_over_the_2024_boundary():
    sig, lam = signal_frame()
    s = sig.set_index("date")
    start = int(np.searchsorted(s.index.to_numpy(), np.datetime64("2024-01-01")))
    with rh._economic_env(START):
        w0, w4 = economic.build_weights(s, 0), economic.build_weights(s, 4)
    n = len(s) - start
    assert len(w0["BOCPD-hyst"]) == n == len(w4["BOCPD-hyst"])
    assert w0["BOCPD-hyst"][0] == 1.0  # NOT reset to cash at 2024: the position before the first decision is 0 only for the entry fee
    assert np.array_equal(w0["JM-CV"], s["JM-CV"].to_numpy()[start:])
    assert (w4["BOCPD-hyst"][:4] == 0).all() and np.array_equal(w4["BOCPD-hyst"][4:], w0["BOCPD-hyst"][:-4])  # cut at 2024 first, then k days of cash
    assert np.array_equal(w4["JM-CV"][4:], s["JM-CV"].to_numpy()[start:-4])
    tabs = rh.economic_tables(sig, lam, START)
    t = tabs["economic_table"]
    assert (t["cash_share"][t["strategy"] == "BOCPD-hyst"] == 0).all()
    pnl = economic.net_returns(w0["BOCPD-hyst"], s["y_next"].to_numpy()[start:], 27.5)
    assert np.isclose(pnl["cost"].iloc[0], 27.5 / 1e4) and pnl["turnover"].iloc[0] == 1.0  # the entry fee is paid on the first holdout day
    assert np.isclose(t[(t["strategy"] == "BOCPD-hyst") & (t["cost_bps_side"] == 27.5)]["avg_weight"].iloc[0], 1.0)
    assert economic.ECON_START == pd.Timestamp("2017-01-01")  # restored


def test_economic_tables_contents():
    sig, lam = signal_frame()
    tabs = rh.economic_tables(sig, lam, START)
    assert {"economic_table", "economic_lag", "economic_boot", "economic_breakeven", "economic_posthoc_vs_constant",
            "economic_posthoc_yearly", "economic_posthoc_lambda"} == set(tabs)
    assert sorted(tabs["economic_lag"]["lag"].unique()) == [0, 1, 4, 9]
    assert set(tabs["economic_boot"]["block"]) == {21.0, 10.0, 63.0} and set(tabs["economic_table"]["cost_bps_side"]) == {15.0, 27.5, 55.0}
    ph = tabs["economic_posthoc_lambda"]  # chosen-lambda counts only: no ex-post fixed-lambda Sharpe (§6.6)
    assert (ph["kind"] == "CV chosen (months)").all() and ph["n_months"].sum() == 2 and ph["sharpe"].isna().all()
    assert set(tabs["economic_posthoc_yearly"]["year"]) == {2024}
    assert not any("JM-lam" in str(x) for t in tabs.values() for x in t.columns)


# ------------------------------------------------------------------ densities
def fc_frame(n=400, seed=0):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range("2023-01-02", periods=n + 2)
    rows = []
    for i, m in enumerate(("BOCPD-t", "STATIC-t", "BOCPD-N", "EWMA-t", "GARCH-t")):
        rows.append(pd.DataFrame({"date": d[:n], "outcome_end": d[2:], "model": m, "var": 1e-4 * (1 + i),
                                  "logscore": 3.0 + 0.1 * rng.standard_normal(n) + 0.02 * (i == 0), "y_next": 0.01 * rng.standard_normal(n),
                                  "proxy_next": 1e-4 * np.exp(rng.standard_normal(n))}))
    return pd.concat(rows, ignore_index=True)


def test_density_tables_use_holdout_decisions_only():
    fc = fc_frame()
    end = pd.Timestamp("2024-06-28")
    t = rh.density_tables(fc, end, START)
    sel = fc[(fc["model"] == "BOCPD-t") & (fc["date"] >= "2024-01-01") & (fc["outcome_end"] <= end)]
    dm = t["dm_main"]
    assert dm["T"].tolist() == [len(sel)] * 4 and dm["test"].tolist() == ["D1", "D2", "D3", "D4"] and dm["vs"].tolist() == ["STATIC-t", "BOCPD-N", "EWMA-t", "GARCH-t"]
    a = fc[fc["model"] == "BOCPD-t"].set_index("date")["logscore"]
    b = fc[fc["model"] == "STATIC-t"].set_index("date")["logscore"]
    d = (a - b).loc[sel["date"]].to_numpy()
    assert np.isclose(dm["mean_diff"].iloc[0], d.mean())
    assert np.isclose(dm["p_holm"].max(), min(1.0, dm["p_holm"].max())) and (dm["p_holm"] >= dm["p"]).all()
    assert set(t["dm_yearly"]["year"]) == {2024}
    # rows dated before 2024 or ending after `end` do not change the result
    other = fc.copy()
    other.loc[(other["date"] < "2024-01-01") | (other["outcome_end"] > end), "logscore"] += 5.0
    assert rh.density_tables(other, end, START)["dm_main"]["mean_diff"].equals(dm["mean_diff"])
    with pytest.raises(ValueError, match="NaN"):
        rh.density_tables(fc.assign(logscore=np.where(fc["date"] == pd.Timestamp("2024-02-01"), np.nan, fc["logscore"])), end, START)


# ------------------------------------------------------------------ continuity with the dev tables
def dev_tables():
    d = pd.bdate_range("2017-01-02", periods=30)
    fc = pd.DataFrame({"date": np.tile(d[:28], 2), "outcome_end": np.tile(d[2:], 2), "model": np.repeat(["a", "b"], 28),
                       "var": 1e-4, "logscore": 3.1, "y_next": 0.001, "proxy_next": 2e-4})
    sg = pd.DataFrame({"date": d[:28], "outcome_end": d[2:], "y_next": 0.001, "JM-CV": 1.0, "BOCPD-hyst": np.tile([0.0, 1.0], 14),
                       "VolTarget": 0.7})
    return fc, sg


def test_compare_with_dev(monkeypatch):
    monkeypatch.setattr(rh, "DEV_LAST_DECISION", pd.Timestamp("2017-02-08"))
    fc, sg = dev_tables()
    longer_fc = pd.concat([fc, fc.assign(date=fc["date"] + pd.Timedelta(days=100), outcome_end=fc["outcome_end"] + pd.Timedelta(days=100))])
    longer_sg = pd.concat([sg, sg.assign(date=sg["date"] + pd.Timedelta(days=100), outcome_end=sg["outcome_end"] + pd.Timedelta(days=100))])
    out = rh.compare_with_dev(longer_fc, longer_sg, fc, sg, TOL)
    assert out["n_forecast_rows"] == 56 and out["n_signal_rows"] == 28
    rh.compare_with_dev(fc.assign(var=fc["var"] + 5e-13), sg.assign(VolTarget=0.7 + 5e-13), fc, sg, TOL)  # within 1e-12
    with pytest.raises(ValueError, match="above"):
        rh.compare_with_dev(fc.assign(logscore=fc["logscore"] + 1e-9), sg, fc, sg, TOL)
    with pytest.raises(ValueError, match="not identical"):
        rh.compare_with_dev(fc, sg.assign(**{"BOCPD-hyst": 1.0 - sg["BOCPD-hyst"]}), fc, sg, TOL)
    with pytest.raises(ValueError, match="rows differ"):
        rh.compare_with_dev(fc.iloc[1:], sg, fc, sg, TOL)
    with pytest.raises(ValueError, match="rows differ"):
        rh.compare_with_dev(fc, sg.iloc[:-1], fc, sg, TOL)
    with pytest.raises(ValueError, match="outcome_end"):
        rh.compare_with_dev(fc.assign(outcome_end=fc["outcome_end"] + pd.Timedelta(days=1)), sg, fc, sg, TOL)
    with pytest.raises(ValueError, match="NaN"):
        rh.compare_with_dev(fc.assign(proxy_next=np.nan), sg, fc, sg, TOL)


def test_synthetic_prices_extend_the_dev_prices_unchanged():
    dev = pd.DataFrame({"close": np.linspace(900, 1100, 300), "low": np.linspace(890, 1090, 300), "high": np.linspace(910, 1110, 300)},
                       index=pd.bdate_range("2022-06-01", "2023-12-29")[-300:])
    dev.index.name = "date"
    px = rh.synthetic_prices(dev, 40)
    assert px.iloc[:300].equals(dev) and len(px) == 340 and px.index[300] == pd.Timestamp("2024-01-01")
    new = px.iloc[300:]
    prev = px["close"].shift(1).iloc[300:]
    assert (new["low"] <= np.minimum(new["close"], prev)).all() and (new["high"] >= np.maximum(new["close"], prev)).all() and new.notna().all().all()
    assert px.equals(rh.synthetic_prices(dev, 40))  # fixed seed


# ====================================================================== review round 4
import inspect
import io
from types import SimpleNamespace

# ------------------------------------------------------------------ design constants come from the plan
def test_design_constants_are_in_the_real_plan_and_the_seed_is_the_economics_seed():
    from vietnam.method2_bocpd_vs_jump import significance

    plan = json.loads((Path(g.__file__).parent / "holdout_plan.json").read_text(encoding="utf-8"))
    assert plan["holdout_start"] == rh.PLAN_DEFAULTS["holdout_start"] == "2024-01-01"
    assert plan["tol"] == rh.PLAN_DEFAULTS["tol"] == 1e-12
    assert plan["seeds"] == rh.PLAN_DEFAULTS["seeds"] == {"bootstrap": economic.BOOT_SEED}  # one seed for the whole holdout
    assert economic.BOOT_SEED == significance.BOOT_SEED == 20261125
    for name in ("HOLDOUT_START", "COMBO_SEED", "TOL"):
        assert not hasattr(rh, name), name  # no copy of a design constant in the code
    assert "20261126" not in inspect.getsource(rh.combo_tables)


def test_the_seed_and_the_start_are_read_from_the_plan():
    sig, h = decisions(150, seed=7)
    plan = {**plan_stub(), "seeds": {"bootstrap": 123}}
    t = rh.combo_tables(sig, h, plan, None, B=200)["combo_contrast"]
    y = sig["y_next"].to_numpy()
    W = rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h)
    ra, rb = (economic.net_returns(W[k], y, 27.5)["ret"].to_numpy() for k in ("SW-C", "VT-A(R3)"))
    want = economic.sharpe_diff_bootstrap(ra, rb, 21, 200, 123)
    assert t[t["block"] == 21].iloc[0]["lo"] == want["lo"] and want["lo"] != economic.sharpe_diff_bootstrap(ra, rb, 21, 200, economic.BOOT_SEED)["lo"]
    vs = rh.combo_tables(sig, h, plan, None, B=200)["combo_vs_constant"]
    rc = economic.net_returns(np.full(150, W["SW-C"].mean()), y, 27.5)["ret"].to_numpy()
    w2 = economic.mean_diff_bootstrap(economic.net_returns(W["SW-C"], y, 27.5)["ret"].to_numpy(), rc, 21, 200, 123)
    assert vs[(vs["row"] == "SW-C") & (vs["block"] == 21)].iloc[0]["lo"] == w2["lo"]
    assert rh.holdout_start({"holdout_start": "2025-03-03"}) == pd.Timestamp("2025-03-03")
    fc = fc_frame()
    end = pd.Timestamp("2024-06-28")
    assert rh.holdout_rows(fc, end, pd.Timestamp("2024-03-01"))["date"].min() >= pd.Timestamp("2024-03-01")
    assert rh.holdout_rows(fc, end, START)["date"].min() < pd.Timestamp("2024-03-01")


def test_tol_is_an_argument_of_compare_with_dev(monkeypatch):
    monkeypatch.setattr(rh, "DEV_LAST_DECISION", pd.Timestamp("2017-02-08"))
    fc, sg = dev_tables()
    rh.compare_with_dev(fc.assign(var=fc["var"] + 5e-13), sg, fc, sg, 1e-12)
    with pytest.raises(ValueError, match="above"):
        rh.compare_with_dev(fc.assign(var=fc["var"] + 5e-13), sg, fc, sg, 1e-13)


def test_combo_vs_constant_values_by_hand():
    sig, h = decisions(120, seed=8)
    y = sig["y_next"].to_numpy()
    t = rh.combo_tables(sig, h, plan_stub(), None, B=100)["combo_vs_constant"]
    W = rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h)
    assert set(t["row"]) == {"SW-C", "VT-A(R3)", "VT-A(R0) [chọn theo dev]", "C-main"} and len(t) == 12
    for name in ("SW-C", "VT-A(R3)", "VT-A(R0) [chọn theo dev]", "C-main"):
        wbar = W[name].mean()
        r = W[name] * np.expm1(y) - np.abs(np.diff(np.r_[0.0, W[name]])) * 27.5 / 1e4
        rc = np.full(120, wbar) * np.expm1(y) - np.r_[wbar, np.zeros(119)] * 27.5 / 1e4  # w-bar from cash, one entry fee, no rebalancing
        row = t[(t["row"] == name) & (t["block"] == 21)].iloc[0]
        assert np.isclose(row["avg_exposure"], wbar) and np.isclose(row["diff_ann"], (r - rc).mean() * 252)
        assert row["vs"] == "constant weight w-bar"


@pytest.mark.parametrize("which", ["sigma", "close", "close_nan", "end", "dev_close", "dev_low", "dev_rows", "nan_fc", "nan_sig", "last_outcome", "ok"])
def test_forecast_step_guards(monkeypatch, tmp_path, which):
    """Every RuntimeError of forecast_step, with stubs for everything slow (no lock, no log file, no real run)."""
    dev = rh.read_dev_prices()[["close", "low", "high"]]
    end = pd.Timestamp("2024-01-03")
    new = pd.DataFrame({"close": [1000.0, 1001.0], "low": [990.0, 991.0], "high": [1010.0, 1011.0]}, index=pd.DatetimeIndex(["2024-01-02", "2024-01-03"], name="date"))
    df = pd.concat([dev, new])
    fc = pd.DataFrame({"date": pd.to_datetime(["2023-12-27", "2024-01-02"]), "outcome_end": pd.to_datetime(["2023-12-29", "2024-01-03"]), "model": "m",
                       "var": 1e-4, "logscore": 3.0, "y_next": 0.001, "proxy_next": 1e-4})
    sg = pd.DataFrame({"date": fc["date"], "outcome_end": fc["outcome_end"], "y_next": 0.001, "JM-CV": 1.0})
    sigma = 0.0115
    msg = None
    if which == "sigma":
        sigma += 1e-13
        msg = "sigma"
    elif which == "close":
        df.iloc[-1, 0] = -1.0
        msg = "positive closes"
    elif which == "close_nan":
        df.iloc[-1, 0] = np.nan
        msg = "positive closes"
    elif which == "end":
        df = df.iloc[:-1]
        msg = "must end on"
    elif which == "dev_close":
        df.iloc[5, 0] += 1e-9
        msg = "differ from data/vn_c_dev"
    elif which == "dev_low":
        df.iloc[7, 1] += 1e-9
        msg = "differ from data/vn_c_dev"
    elif which == "dev_rows":
        df = df.drop(df.index[10])
        msg = "differ from data/vn_c_dev|must end"
    elif which == "nan_fc":
        fc.loc[1, "var"] = np.nan
        msg = "NaN in the holdout"
    elif which == "nan_sig":
        sg.loc[1, "JM-CV"] = np.nan
        msg = "NaN in the holdout"
    elif which == "last_outcome":
        fc["outcome_end"] = pd.to_datetime(["2023-12-29", "2024-01-02"])
        msg = "last outcome"
    finished = []
    plan = {"holdout_end": "2024-01-03", "holdout_start": "2024-01-01", "tol": 1e-12, "sigma_star_vnc": 0.0115}
    out = SimpleNamespace(ctx={"sigma_star": sigma}, forecasts=fc, signals=sg)
    monkeypatch.setattr(rh, "load_prices", lambda last: df)
    monkeypatch.setattr(rh, "_log", lambda *a, **k: None)
    monkeypatch.setattr(rh, "_code_hashes", lambda: {})
    monkeypatch.setattr(rh.provenance, "verify_plan", lambda: "h")
    monkeypatch.setattr(rh.trials, "code_state", lambda: {})
    monkeypatch.setattr(rh, "assemble", lambda d, e, workers=None: out)
    monkeypatch.setattr(rh, "read_dev_results", lambda: (None, None))
    monkeypatch.setattr(rh, "compare_with_dev", lambda *a, **k: {"x": 0.0})
    monkeypatch.setattr(rh, "lambda_table", lambda ctx: pd.DataFrame({"lambda": [5.0]}))
    monkeypatch.setattr(g, "RESULTS", tmp_path / "res")
    monkeypatch.setattr(g, "finish", lambda step, files: finished.append((step, [Path(f).name for f in files])))
    if msg:
        with pytest.raises(RuntimeError, match=msg):
            rh.forecast_step(plan)
        assert finished == []
    else:
        s = rh.forecast_step(plan)
        assert finished == [("vnc_forecast", ["vnc_forecasts_holdout_daily.csv", "vnc_signals_holdout_daily.csv", "vnc_jm_cv_lambda_holdout_daily.csv"])]
        assert s["n_holdout_decisions"] == 1 and s["n_holdout_forecast_rows"] == 1


def test_forecast_step_stops_before_assembling_if_the_dev_prices_differ(monkeypatch, tmp_path):
    dev = rh.read_dev_prices()[["close", "low", "high"]]
    df = pd.concat([dev, pd.DataFrame({"close": [1.0], "low": [1.0], "high": [1.0]}, index=pd.DatetimeIndex(["2024-01-02"], name="date"))])
    df.iloc[3, 2] += 1e-9
    called = []
    monkeypatch.setattr(rh, "load_prices", lambda last: df)
    monkeypatch.setattr(rh, "_log", lambda *a, **k: None)
    monkeypatch.setattr(rh, "_code_hashes", lambda: {})
    monkeypatch.setattr(rh.provenance, "verify_plan", lambda: "h")
    monkeypatch.setattr(rh.trials, "code_state", lambda: {})
    monkeypatch.setattr(rh, "assemble", lambda *a, **k: called.append(1))
    with pytest.raises(RuntimeError, match="differ from data/vn_c_dev"):
        rh.forecast_step({"holdout_end": "2024-01-02", "holdout_start": "2024-01-01", "tol": 1e-12, "sigma_star_vnc": 0.01})
    assert called == []


def _stats_env(monkeypatch, tmp_path, outputs):
    (tmp_path / rh.VN_A_BACKTEST).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / rh.VN_A_BACKTEST).write_text("a\n1\n")
    done_calls, finished, seen = [], [], {}
    monkeypatch.setattr(g, "ROOT", tmp_path)
    monkeypatch.setattr(g, "RESULTS", tmp_path / "res")
    (tmp_path / "res").mkdir()
    monkeypatch.setattr(rh, "_log", lambda *a, **k: None)
    monkeypatch.setattr(rh, "_code_hashes", lambda: {})
    monkeypatch.setattr(rh.provenance, "verify_plan", lambda: "h")
    monkeypatch.setattr(rh.trials, "code_state", lambda: {})
    monkeypatch.setattr(rh, "read_csv_exact", lambda *a, **k: pd.DataFrame())
    monkeypatch.setattr(g, "vn_a_done", lambda *a: (done_calls.append(1), {"outputs_sha256": outputs})[1])
    monkeypatch.setattr(rh, "statistics_tables", lambda fc, sig, lam, va, bt, plan, B: (seen.update(bt=bt), {"t": pd.DataFrame({"a": [1]})})[1])
    monkeypatch.setattr(g, "finish", lambda step, files: finished.append((step, [Path(f).name for f in files])))
    return done_calls, finished, seen


def test_statistics_step_needs_vn_a_done_and_its_backtest_file(monkeypatch, tmp_path):
    done_calls, finished, seen = _stats_env(monkeypatch, tmp_path, {g.VN_A_FORECASTS: "x", rh.VN_A_BACKTEST: "y"})
    plan = {"holdout_end": "2024-01-03", "seeds": {"bootstrap": 1}}
    rh.statistics_step(plan)
    assert done_calls == [1] and finished == [("vnc_statistics", ["vnc_t_holdout.csv"])] and list(seen["bt"].columns) == ["a"]
    # VN-A not done: its error is not swallowed and nothing is written or finished
    monkeypatch.setattr(g, "vn_a_done", lambda *a: (_ for _ in ()).throw(g.HoldoutLockError("not done")))
    finished.clear()
    (tmp_path / "res" / "vnc_t_holdout.csv").unlink()
    with pytest.raises(g.HoldoutLockError, match="not done"):
        rh.statistics_step(plan)
    assert finished == [] and not (tmp_path / "res" / "vnc_t_holdout.csv").exists()


def test_statistics_step_refuses_a_vn_a_record_without_the_backtest_file(monkeypatch, tmp_path):
    _, finished, _ = _stats_env(monkeypatch, tmp_path, {g.VN_A_FORECASTS: "x"})
    with pytest.raises(RuntimeError, match="lacks .*vn_a_backtest_holdout"):
        rh.statistics_step({"holdout_end": "2024-01-03", "seeds": {"bootstrap": 1}})
    assert finished == []


@pytest.mark.parametrize("exc", [RuntimeError, KeyboardInterrupt])
def test_run_step_releases_the_lock_when_the_step_crashes(monkeypatch, exc):
    log = []
    monkeypatch.setattr(g, "check", lambda *a, **k: {"p": 1, "seeds": {"bootstrap": 20261125}})
    monkeypatch.setattr(rh, "preflight", lambda plan: log.append("preflight"))
    monkeypatch.setattr(g, "begin", lambda *a, **k: (log.append("begin"), setattr(g, "_lock_handle", io.StringIO()), {"p": 1})[2])

    def boom(*a, **k):
        assert g._lock_handle is not None  # held while the step runs
        raise exc("boom")

    monkeypatch.setattr(rh, "forecast_step", boom)
    monkeypatch.setattr(rh, "statistics_step", boom)
    for step in ("vnc_forecast", "vnc_statistics"):
        log.clear()
        with pytest.raises(exc):
            rh.run_step(step)
        assert g._lock_handle is None and log == ["preflight", "begin"]  # the begin record stays, the lock does not


def test_run_step_without_preflight_skips_it(monkeypatch):
    log = []
    monkeypatch.setattr(g, "check", lambda *a, **k: {"p": 1, "seeds": {"bootstrap": 20261125}})
    monkeypatch.setattr(rh, "preflight", lambda plan: log.append("preflight"))
    monkeypatch.setattr(g, "begin", lambda *a, **k: (log.append("begin"), {"p": 1})[1])
    monkeypatch.setattr(rh, "forecast_step", lambda *a: {})
    monkeypatch.setattr(rh, "_print_forecast", lambda s: None)
    rh.run_step("vnc_forecast", preflight_on=False)
    assert log == ["begin"]


def test_match_vn_a_duplicate_and_order_and_reindex():
    sig, h = decisions()
    va = va_frame(sig, h)
    with pytest.raises(ValueError, match="duplicate decision dates"):
        rh.match_vn_a(sig, pd.concat([va, va.iloc[[3]]]), START)
    shuffled = sig.sample(frac=1, random_state=3)  # the order of sig_h is the order of the result
    got = rh.match_vn_a(shuffled, va.sample(frac=1, random_state=4), START)
    assert np.array_equal(got, pd.Series(h, index=sig.index).loc[shuffled.index].to_numpy())
    with pytest.raises(ValueError, match="decision sets differ"):
        rh.match_vn_a(sig, va.iloc[1:], START)
    with pytest.raises(ValueError, match="outcome_end"):
        rh.match_vn_a(sig, va.assign(outcome_end=va["outcome_end"] + pd.Timedelta(days=1)), START)
    with pytest.raises(ValueError, match="y_next"):
        rh.match_vn_a(sig, va.assign(y_next=va["y_next"] + 1e-8), START)
    with pytest.raises(ValueError, match="positive and finite"):
        rh.match_vn_a(sig, va.assign(var=np.where(va["date"] == sig.index[4], np.nan, va["var"])), START)
    # rows before the start date and other models are ignored
    assert len(rh.match_vn_a(sig.iloc[10:], va, pd.Timestamp(sig.index[10]))) == len(sig) - 10


# ------------------------------------------------------------------ the text-cut reader (HOLDOUT_PLAN §6.14)
def _raw_dir(root, poison):
    """Four small raw files, dates 2023-12-22 .. 2024-01-12 (business days), unsorted lines; after 2024-01-05 the numbers are
    either fine (poison=False) or not parseable (poison=True)."""
    root.mkdir(parents=True, exist_ok=True)
    days = pd.bdate_range("2023-12-22", "2024-01-12")
    rng = np.random.default_rng(0)
    base = 1000 + np.cumsum(rng.standard_normal(len(days)))
    for k, (name, (fname, _)) in enumerate(data.SOURCES.items()):
        rows = []
        for i, d in enumerate(days):
            c = base[i] * (1 + 0.00001 * k)
            late = d > pd.Timestamp("2024-01-05")
            f = (lambda x: "POISON" if (poison and late) else f"{x:.2f}")
            rows.append(f"{d.date()},{f(c)},{f(c * 1.01)},{f(c * 0.99)},{f(c)},{1000 + i}")
        order = np.random.default_rng(k).permutation(len(rows))
        (root / fname).write_text("date,open,high,low,close,volume\r\n" + "\r\n".join(rows[j] for j in order) + "\r\n", encoding="utf-8")


def _spy_read_csv(monkeypatch, cut):
    seen = []
    real = pd.read_csv

    def spy(arg, *a, **k):
        assert isinstance(arg, io.StringIO), f"a raw file was handed to pandas directly: {arg!r}"
        text = arg.getvalue()
        dates = [x.split(",")[0] for x in text.splitlines()[1:]]
        assert dates and max(dates) <= cut, (cut, max(dates))
        assert "POISON" not in text
        seen.append(len(dates))
        return real(io.StringIO(text), *a, **k)

    monkeypatch.setattr(pd, "read_csv", spy)
    return seen


def test_text_cut_reader_never_parses_a_line_after_the_cut(monkeypatch, tmp_path):
    _raw_dir(tmp_path / "poison", poison=True)
    _raw_dir(tmp_path / "clean", poison=False)
    cut = pd.Timestamp("2024-01-05")
    monkeypatch.setattr(data, "RAW_DIR", tmp_path / "clean")
    want = data.load_vn30(last_day=cut)  # the reference behaviour (parses everything, then cuts)
    monkeypatch.setattr(data, "RAW_DIR", tmp_path / "poison")
    monkeypatch.setattr(data, "load_vn30", lambda *a, **k: pytest.fail("load_vn30 parses the whole raw file"))
    monkeypatch.setattr(data, "load_source", lambda *a, **k: pytest.fail("load_source parses the whole raw file"))
    seen = _spy_read_csv(monkeypatch, "2024-01-05")
    got = rh.load_vn30_text_cut(cut)
    assert len(seen) == 4 and all(n == 11 for n in seen)  # 2023-12-22 .. 2024-01-05 = 11 business days in every source
    pd.testing.assert_frame_equal(got, want)  # same index, dtypes, values (exact) as data.load_vn30
    assert got.index.max() == cut and got.index.is_monotonic_increasing


def test_text_cut_reader_edges(monkeypatch, tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("date,close\n2024-01-05,1\n2024-01-06,2\n\n2023-01-01,3\n2024-01-05,4\n", encoding="utf-8")
    assert rh._cut_text(f, pd.Timestamp("2024-01-05")) == "date,close\n2024-01-05,1\n2023-01-01,3\n2024-01-05,4\n"  # boundary kept, order kept
    assert rh._cut_text(f, pd.Timestamp("2023-12-31")) == "date,close\n2023-01-01,3\n"
    f.write_text("date,close\n05/01/2024,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unreadable date"):
        rh._cut_text(f, pd.Timestamp("2024-01-05"))
    f.write_text("Date,close\n2024-01-05,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="first column"):
        rh._cut_text(f, pd.Timestamp("2024-01-05"))
    monkeypatch.setattr(data, "RAW_DIR", tmp_path / "nowhere")
    with pytest.raises(FileNotFoundError):
        rh.load_vn30_text_cut(pd.Timestamp("2024-01-05"))


def test_text_cut_reader_reproduces_the_dev_file_exactly_without_parsing_2024(monkeypatch):
    """The real raw files: cut 2023-12-29 gives close, low, high identical to data/vn_c_dev/vn30_to_2023.csv (hash pinned)."""
    seen = _spy_read_csv(monkeypatch, "2023-12-29")
    px = rh.load_vn30_text_cut(rh.DEV_LAST_PRICE_DAY)
    monkeypatch.undo()
    dev = rh.read_dev_prices()
    assert len(seen) == 4 and px.index.equals(dev.index) and px.index.max() == rh.DEV_LAST_PRICE_DAY
    assert (px[["close", "low", "high"]].to_numpy() == dev[["close", "low", "high"]].to_numpy()).all()


def test_no_step_uses_data_load_vn30_and_the_default_loader_is_the_text_cut(monkeypatch):
    import ast

    attrs = {n.attr for n in ast.walk(ast.parse(inspect.getsource(rh))) if isinstance(n, ast.Attribute)}
    assert not attrs & {"load_vn30", "load_source"}  # only the text-cut reader loads raw prices
    called = []
    monkeypatch.setattr(rh, "load_vn30_text_cut", lambda last: called.append(last) or "df")
    assert rh.load_prices(pd.Timestamp("2026-11-20")) == "df" and called == [pd.Timestamp("2026-11-20")]
    assert "load_vn30_text_cut(DEV_LAST_PRICE_DAY)" in inspect.getsource(rh.preflight)


def test_read_dev_results_reads_the_frozen_copies(monkeypatch, tmp_path):
    for name in rh.DEV_RESULT_SHA:
        (tmp_path / name).write_bytes((run.RESULTS / name).read_bytes())
    monkeypatch.setattr(run, "RESULTS", tmp_path / "nowhere")  # a dev rerun / removal of the repo files changes nothing
    monkeypatch.setattr(g, "dev_result_copy", lambda name: tmp_path / name)
    fc, sg = rh.read_dev_results()
    assert len(fc) > 1000 and len(sg) > 1000
    (tmp_path / "signals_daily.csv").write_text("tampered")
    with pytest.raises(RuntimeError, match="differs from the frozen hash"):
        rh.read_dev_results()


# ====================================================================== final fixes
def test_the_bootstrap_seeds_of_the_modules_must_equal_the_plan_seed(monkeypatch):
    from vietnam.method2_bocpd_vs_jump import significance

    plan = {"seeds": {"bootstrap": 20261125}}
    rh.check_seeds(plan)
    for mod in (significance, economic):
        monkeypatch.setattr(mod, "BOOT_SEED", 1)
        with pytest.raises(RuntimeError, match="bootstrap seeds differ"):
            rh.check_seeds(plan)
        monkeypatch.undo()
    with pytest.raises(RuntimeError, match="bootstrap seeds differ"):
        rh.check_seeds({"seeds": {"bootstrap": 20261126}})


def test_run_step_checks_the_seeds_before_begin(monkeypatch):
    from vietnam.method2_bocpd_vs_jump import significance

    calls = []
    monkeypatch.setattr(g, "check", lambda *a, **k: {"seeds": {"bootstrap": 20261125}})
    monkeypatch.setattr(g, "begin", lambda *a, **k: calls.append("begin"))
    monkeypatch.setattr(significance, "BOOT_SEED", 5)
    monkeypatch.setattr(rh, "forecast_step", lambda *a, **k: calls.append("forecast_step"))  # must never be reached
    with pytest.raises(RuntimeError, match="bootstrap seeds differ"):
        rh.run_step("vnc_forecast", preflight_on=False)
    assert calls == [] and not g.TRIALS.exists()
    monkeypatch.setattr(significance, "BOOT_SEED", 20261125)
    monkeypatch.setattr(economic, "BOOT_SEED", 7)  # the other module too
    with pytest.raises(RuntimeError, match="bootstrap seeds differ"):
        rh.run_step("vnc_forecast", preflight_on=False)
    assert calls == [] and not g.TRIALS.exists()


def test_the_synthetic_data_seed_is_named_as_test_data_only():
    assert rh.SYNTHETIC_DATA_SEED == 20261126 != economic.BOOT_SEED
    assert inspect.signature(rh.synthetic_prices).parameters["seed"].default == rh.SYNTHETIC_DATA_SEED


def _fake_frozen_world(monkeypatch, tmp_path):
    """A freeze exists: the frozen copies live in tmp_path/copies; the live run.RESULTS is replaced by tampered files."""
    cop, live = tmp_path / "copies", tmp_path / "live"
    cop.mkdir(parents=True), live.mkdir(parents=True)
    for name in rh.DEV_RESULT_SHA:
        (cop / name).write_bytes((run.RESULTS / name).read_bytes())
        (live / name).write_text("tampered by a dev rerun")
    monkeypatch.setattr(run, "RESULTS", live)
    monkeypatch.setattr(g, "dev_result_copy", lambda name: cop / name)
    return cop, live


def test_diagnostics_json_is_hash_pinned_and_a_freeze_copy():
    plan = json.loads((Path(g.__file__).parent / "holdout_plan.json").read_text(encoding="utf-8"))
    rel = "vietnam/method2_bocpd_vs_jump/results/diagnostics.json"
    assert rel in g.FREEZE_COPIES and plan["data_sha256"][rel] == rh.DEV_RESULT_SHA["diagnostics.json"] == g.sha256(g.ROOT / rel)


def test_after_a_freeze_altering_the_live_results_does_not_change_the_preflight_inputs(monkeypatch, tmp_path):
    want = rh.resolve_dev_inputs()
    cop, live = _fake_frozen_world(monkeypatch, tmp_path)
    fc, sg, diag = rh.resolve_dev_inputs()
    assert fc.equals(want[0]) and sg.equals(want[1]) and diag == want[2]
    assert rh.read_diagnostics()["sigma_star"] == want[2]["sigma_star"]
    (cop / "diagnostics.json").write_text("{}")  # the frozen copy itself is hash checked
    with pytest.raises(RuntimeError, match="differs from the frozen hash"):
        rh.resolve_dev_inputs()


def test_the_synthetic_preflight_resolves_the_dev_inputs_before_entering_the_sandbox(monkeypatch, tmp_path):
    order = []
    real = rh.resolve_dev_inputs

    def spy_resolve():
        order.append("resolve")
        return real()

    class Stop(Exception):
        pass

    def fake_sandbox(**kw):
        order.append("sandbox")
        raise Stop

    monkeypatch.setattr(rh, "resolve_dev_inputs", spy_resolve)
    monkeypatch.setattr(g, "sandbox", fake_sandbox)
    with pytest.raises(Stop):
        rh.synthetic_end_to_end(tmp_path, n=30)
    assert order == ["resolve", "sandbox"]
    rh._dev_override = None  # the sandbox was faked, so the finally block of the function did not run to completion


def test_inside_the_sandbox_the_resolved_frozen_inputs_are_used_not_the_live_files(monkeypatch, tmp_path):
    want = rh.resolve_dev_inputs()
    seen = []

    class Stop(Exception):
        pass

    def fake_sandbox(**kw):
        seen.append(rh.read_dev_results())
        seen.append(rh.read_diagnostics())
        raise Stop

    _fake_frozen_world(monkeypatch, tmp_path)  # live files are garbage, copies are right
    monkeypatch.setattr(g, "sandbox", fake_sandbox)
    with pytest.raises(Stop):
        rh.synthetic_end_to_end(tmp_path / "x", n=30)
    rh._dev_override = None
    assert seen[0][0].equals(want[0]) and seen[0][1].equals(want[1]) and seen[1] == want[2]


# ------------------------------------------------------------------ mutants not yet run
def test_match_vn_a_aligns_rows_in_a_different_order_to_the_order_of_sig():
    sig, h = decisions(40, seed=2)
    va = va_frame(sig, h).iloc[::-1].reset_index(drop=True)  # VN-A rows reversed
    assert np.array_equal(rh.match_vn_a(sig, va, START), h)
    rev = sig.iloc[::-1]
    assert np.array_equal(rh.match_vn_a(rev, va, START), h[::-1])


def test_root_python_files_are_in_the_real_code_paths():
    assert ":(glob)*.py" in g.CODE_PATHS and "core" in g.CODE_PATHS
    assert any(p.startswith(":(glob)vietnam/") for p in g.CODE_PATHS) and "vietnam/method2_bocpd_vs_jump" in g.CODE_PATHS


def test_the_combined_bootstrap_uses_exactly_the_plan_seed_not_a_neighbour():
    sig, h = decisions(150, seed=11)
    plan = plan_stub()
    t = rh.combo_tables(sig, h, plan, None, B=200)
    y = sig["y_next"].to_numpy()
    W = rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h)
    ra, rb = (economic.net_returns(W[k], y, 27.5)["ret"].to_numpy() for k in ("SW-C", "VT-A(R3)"))
    rc = economic.net_returns(np.full(150, W["SW-C"].mean()), y, 27.5)["ret"].to_numpy()
    seed = plan["seeds"]["bootstrap"]
    for block in economic.BLOCKS:
        want = economic.sharpe_diff_bootstrap(ra, rb, block, 200, seed)
        got = t["combo_contrast"].query("block == @block").iloc[0]
        assert (got["lo"], got["hi"]) == (want["lo"], want["hi"])
        other = economic.sharpe_diff_bootstrap(ra, rb, block, 200, seed + 1)
        assert (other["lo"], other["hi"]) != (want["lo"], want["hi"])
        w2 = economic.mean_diff_bootstrap(ra, rc, block, 200, seed)
        v = t["combo_vs_constant"]
        assert v[(v["row"] == "SW-C") & (v["block"] == block)].iloc[0]["lo"] == w2["lo"]


# ------------------------------------------------------------------ ETF line (HOLDOUT_PLAN §6.16), synthetic files only
import hashlib  # noqa: E402

from vietnam.method2_bocpd_vs_jump.holdout import etf_line  # noqa: E402

CUT = pd.Timestamp("2023-12-29")


class Row(tuple):
    """A sheet row that fails the test if any cell other than the date is indexed."""

    def __getitem__(self, i):
        if i != 0:
            raise AssertionError(f"cell {i} of a row after the cut was touched")
        return super().__getitem__(i)


HEAD = [("title line",), ("Exchange Date", "Close", "Open")]


def test_etf_reader_decides_on_the_date_cell_before_touching_the_price_cell():
    rows = [*HEAD, (pd.Timestamp("2023-12-28"), 10.0, 1), (pd.Timestamp("2023-12-29"), 11.0, 1),
            Row((pd.Timestamp("2023-12-30"), "junk", "junk")), Row(("02-Jan-2024", "junk", "junk")), Row((pd.Timestamp("2026-11-20"), object(), None))]
    s, st = etf_line.scan_rows(rows, CUT)
    assert s.tolist() == [10.0, 11.0] and st["n_after_cut_skipped"] == 3 and st["n_close"] == 2 and st["n_rows"] == 7


def test_etf_reader_on_a_real_xlsx_with_unparseable_cells_after_the_cut(tmp_path):
    df = rh.synthetic_prices(rh.read_dev_prices(), 30)
    p = tmp_path / "e.xlsx"
    h = rh.write_fake_etf_xlsx(p, df, after_cut_junk=True)
    assert h == hashlib.sha256(p.read_bytes()).hexdigest()
    s, st = etf_line.read_etf_close(p, CUT)
    assert s.index.max() <= CUT and st["n_after_cut_skipped"] > 30 and st["n_no_close"] > 0 and (s > 0).all() and s.index.is_monotonic_increasing
    assert s.index.min() >= pd.Timestamp("2014-10-06")
    s2, st2 = etf_line.read_etf_close(p, df.index[-1])  # cut at the last synthetic day: the 3 junk rows (and a weekend line) after it are skipped
    assert st2["n_after_cut_skipped"] >= 3 and s2.index.max() <= df.index[-1]


def test_etf_reader_stops_on_a_bad_price_before_the_cut_and_on_a_missing_header():
    with pytest.raises(ValueError):
        etf_line.scan_rows([*HEAD, (pd.Timestamp("2023-12-28"), "junk", 1)], CUT)
    with pytest.raises(ValueError, match="positive"):
        etf_line.scan_rows([*HEAD, (pd.Timestamp("2023-12-28"), -1.0, 1)], CUT)
    with pytest.raises(ValueError, match="header"):
        etf_line.scan_rows([("a", "b")], CUT)
    with pytest.raises(ValueError, match="Close"):
        etf_line.scan_rows([("Exchange Date", "Open")], CUT)
    with pytest.raises(ValueError, match="duplicate"):
        etf_line.scan_rows([*HEAD, (pd.Timestamp("2023-12-28"), 1.0, 1), (pd.Timestamp("2023-12-28"), 2.0, 1)], CUT)


def _cal_sig(n=8):
    d = pd.bdate_range("2024-01-01", periods=n + 2)
    return pd.DataFrame({"date": d[:n], "outcome_end": d[2:]}), d


def test_etf_holding_period_return_is_forward_filled_onto_the_vn30_calendar():
    sig, d = _cal_sig()
    close = pd.Series({d[0]: 100.0, d[1]: 101.0, d[2]: 103.0, d[4]: 104.0, d[5]: 110.0, d[9]: 120.0})  # d[3], d[6..8] missing
    close.index.name = "date"
    r = etf_line.holding_returns(sig, close)
    cf = close.reindex(d).ffill()
    for k in range(len(sig)):
        assert np.isclose(r.iloc[k], np.log(cf.iloc[k + 2] / cf.iloc[k + 1]))
    assert r.index.equals(pd.DatetimeIndex(sig["date"]))
    late = pd.Series({d[3]: 100.0, d[4]: 101.0})  # no ETF close yet on d[1]: no return
    assert np.isnan(etf_line.holding_returns(sig, late).iloc[0])


def test_etf_holding_period_mapping_exact_values():
    sig, d = _cal_sig(4)  # decisions d0..d3, outcomes d2..d5
    close = pd.Series([100.0, 100.0, 110.0, 110.0, 121.0, 121.0], index=d[:6]).drop(d[3])  # d3 missing: filled with d2's 110
    r = etf_line.holding_returns(sig, close)
    assert r.tolist() == pytest.approx([np.log(110 / 100), np.log(110 / 110), np.log(121 / 110), np.log(121 / 121)])


def _etf_inputs(n=60, seed=3):
    sig, h = decisions(n, seed=seed)
    full = pd.DataFrame({"date": sig.index, "outcome_end": sig["outcome_end"].to_numpy()})
    cal = etf_line.calendar(full)
    rng = np.random.default_rng(seed)
    close = pd.Series(100 * np.exp(np.cumsum(0.004 * rng.standard_normal(len(cal)))), index=cal)
    close.iloc[20] *= 1.2  # an anomaly day
    sig = sig.assign(**{"JM-CV": (rng.random(n) > 0.5).astype(float)})
    return full, sig, h, close


def test_etf_tables_anomaly_count_sensitivity_and_tracking_difference():
    full, sig, h, close = _etf_inputs()
    w_r3 = rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h)["VT-A(R3)"]
    t = etf_line.etf_tables(full, sig, w_r3, close, {"anomaly_abs_logret": 0.07}, 123, B=100)
    info = t["etf_info"].iloc[0]
    r = etf_line.holding_returns(full, close).to_numpy()
    assert info["n_anomaly_days_holdout"] == int((np.abs(r) > 0.07).sum()) >= 2  # the jump enters one holding period and leaves the next
    assert set(t["etf_table"]["row"]) == set(etf_line.STRATEGIES) and len(t["etf_table"]) == 12
    ys = np.where(np.abs(r) > 0.07, sig["y_next"].to_numpy(), r)
    want = backtest.metrics(economic.net_returns(np.ones(len(r)), ys, 27.5))["sharpe"]
    s = t["etf_table_anomaly_sensitivity"]
    assert s[(s["row"] == "Mua-giữ ETF") & (s["cost_bps_side"] == 27.5)]["sharpe"].iloc[0] == pytest.approx(want)
    assert not t["etf_table"].equals(s)
    g0 = lambda y: backtest.metrics(economic.net_returns(np.ones(len(r)), y, 0.0))["ann_return"]  # noqa: E731
    assert info["tracking_diff_ann_gross"] == pytest.approx(g0(r) - g0(sig["y_next"].to_numpy()))


def test_etf_contrast_uses_the_plan_seed_and_the_three_blocks():
    full, sig, h, close = _etf_inputs()
    w_r3 = rh.combo_weights(sig["BOCPD-hyst"].to_numpy(), h)["VT-A(R3)"]
    t = etf_line.etf_tables(full, sig, w_r3, close, {"anomaly_abs_logret": 0.07}, 123, B=100)["etf_contrast"]
    r = etf_line.holding_returns(full, close).to_numpy()
    ra = economic.net_returns(sig["BOCPD-hyst"].to_numpy(float), r, 27.5)["ret"].to_numpy()
    rb = economic.net_returns(np.ones(len(r)), r, 27.5)["ret"].to_numpy()
    assert t["block"].tolist() == list(economic.BLOCKS)
    for blk in economic.BLOCKS:
        want = economic.sharpe_diff_bootstrap(ra, rb, blk, 100, 123)
        other = economic.sharpe_diff_bootstrap(ra, rb, blk, 100, 124)
        got = t[t["block"] == blk].iloc[0]
        assert (got["lo"], got["hi"]) == (want["lo"], want["hi"]) != (other["lo"], other["hi"])


def test_etf_line_is_dropped_with_a_reason_and_never_raises(tmp_path):
    full, sig, h, close = _etf_inputs()
    w_r3 = np.ones(len(sig))
    spec = {**rh.ETF_SPEC, "file": "etf.xlsx"}
    plan = {**plan_stub(), "holdout_end": "2024-12-31", "etf": spec}
    out = etf_line.build(tmp_path, plan, full, sig, w_r3, B=50)  # file missing
    assert list(out) == ["etf_info"] and out["etf_info"].iloc[0]["status"] == "dropped" and "not found" in out["etf_info"].iloc[0]["reason"]
    (tmp_path / "etf.xlsx").write_bytes(b"not the pinned file")
    out = etf_line.build(tmp_path, plan, full, sig, w_r3, B=50)  # hash differs
    assert out["etf_info"].iloc[0]["status"] == "dropped" and "differs" in out["etf_info"].iloc[0]["reason"]
    good = tmp_path / "good.xlsx"
    px = rh.synthetic_prices(rh.read_dev_prices(), 30)
    h = rh.write_fake_etf_xlsx(good, px, after_cut_junk=True)
    (tmp_path / "etf.xlsx").write_bytes(good.read_bytes())
    out = etf_line.build(tmp_path, {**plan, "etf": {**spec, "sha256": h}}, full, sig, w_r3, B=50)  # junk text BEFORE the cut: unreadable
    assert out["etf_info"].iloc[0]["status"] == "dropped" and "ValueError" in out["etf_info"].iloc[0]["reason"]
    h = rh.write_fake_etf_xlsx(good, px, after_cut_junk=False)
    (tmp_path / "etf.xlsx").write_bytes(good.read_bytes())
    late = pd.DateOffset(years=6)  # the holdout decisions lie after the last ETF close in the (fake) file
    full6 = full.assign(date=full["date"] + late, outcome_end=full["outcome_end"] + late)
    out = etf_line.build(tmp_path, {**plan, "etf": {**spec, "sha256": h}}, full6, sig.set_axis(sig.index + late), w_r3, B=50)
    assert out["etf_info"].iloc[0]["status"] == "ok"  # forward fill: flat price after the last close, zero returns, still a table
    early = pd.DateOffset(years=-20)  # decisions before the first ETF close
    full0 = full.assign(date=full["date"] + early, outcome_end=full["outcome_end"] + early)
    out = etf_line.build(tmp_path, {**plan, "etf": {**spec, "sha256": h}}, full0, sig.set_axis(sig.index + early), w_r3, B=50)
    assert out["etf_info"].iloc[0]["status"] == "dropped" and "ETF return" in out["etf_info"].iloc[0]["reason"]
    assert etf_line.build(tmp_path, {**plan, "etf": None}, full, sig, w_r3, B=50)["etf_info"].iloc[0]["status"] == "dropped"


def test_statistics_tables_survive_a_missing_etf_file(monkeypatch, tmp_path):
    monkeypatch.setattr(g, "ROOT", tmp_path)  # no E1VFVN30 file under this root
    monkeypatch.setattr(rh, "density_tables", lambda *a: {})
    monkeypatch.setattr(rh, "economic_tables", lambda *a: {})
    sig, h = decisions(40, seed=4)
    sig = sig.assign(**{"JM-CV": 1.0})
    out = rh.statistics_tables(None, sig.reset_index(), None, va_frame(sig, h), None, {**plan_stub(), "holdout_end": "2030-01-01", "etf": rh.ETF_SPEC}, B=50)
    assert {"combo_table", "etf_info"} <= set(out) and out["etf_info"].iloc[0]["status"] == "dropped"


def test_the_etf_pin_is_in_the_plan_and_the_real_file_hash_matches_it():
    plan = json.loads((Path(g.__file__).parent / "holdout_plan.json").read_text(encoding="utf-8"))
    assert plan["etf"] == rh.ETF_SPEC and plan["etf"]["sha256"] == "810eea2ffbe610dcb7eaf0059dd6b646b541e758c51db449876b14e3dff64bfa"
    assert plan["etf"]["anomaly_abs_logret"] == 0.07 and not any("E1VFVN30" in k for k in plan["data_sha256"])  # the lock never depends on it
    real = g.ROOT / plan["etf"]["file"]
    if real.exists():  # a SHA-256 of the bytes only; no cell is read
        assert hashlib.sha256(real.read_bytes()).hexdigest() == plan["etf"]["sha256"]


def test_etf_is_only_in_the_statistics_step_and_the_preflight_flag_is_separate():
    assert "etf" not in inspect.getsource(rh.forecast_step).lower() and "etf" not in inspect.getsource(rh.preflight).lower()
    assert "etf_line" in inspect.getsource(rh.statistics_tables) and "etf_line" in inspect.getsource(rh.preflight_etf)
    assert "--preflight-etf" in inspect.getsource(rh.main) and "preflight_etf" not in inspect.getsource(rh.run_step)


def test_preflight_etf_prints_counts_only_on_a_fake_file(monkeypatch, tmp_path):
    df = rh.synthetic_prices(rh.read_dev_prices(), 30)
    p = tmp_path / rh.ETF_SPEC["file"]
    h = rh.write_fake_etf_xlsx(p, df)
    dev_fc, dev_sig, _ = rh.resolve_dev_inputs()
    monkeypatch.setattr(g, "ROOT", tmp_path)
    monkeypatch.setattr(rh, "resolve_dev_inputs", lambda: (dev_fc, dev_sig, {}))
    rep = rh.preflight_etf({"etf": {**rh.ETF_SPEC, "sha256": h}})
    assert all(isinstance(v, (int, float, str, bool)) for v in rep.values())  # counts and dates, no price series
    assert rep["n_after_cut_skipped"] > 0 and rep["n_decisions_with_etf_return"] > 1000 and rep["n_anomaly_days"] >= 1
    assert rep["last_etf_date"] <= "2023-12-29" and rep["n_nonfinite"] == 0


def test_etf_info_net_tracking_difference_and_cash_share_definition():
    full, sig, h, close = _etf_inputs()
    w_r3 = np.where(np.arange(len(sig)) % 3 == 0, 0.0, 0.5)  # some zeros, some fractional weights (w < 1 but not 0)
    t = etf_line.etf_tables(full, sig, w_r3, close, {"anomaly_abs_logret": 0.07}, 123, B=50, st={"n_bad_date_rows": 4})
    info = t["etf_info"].iloc[0]
    r = etf_line.holding_returns(full, close).to_numpy()
    y = sig["y_next"].to_numpy()
    bh = lambda yy, c: backtest.metrics(economic.net_returns(np.ones(len(yy)), yy, c))["ann_return"]  # noqa: E731
    assert info["tracking_diff_ann_net_27_5"] == pytest.approx(bh(r, 27.5) - bh(y, 27.5))
    assert info["etf_bh_ann_return_net_27_5"] == pytest.approx(bh(r, 27.5)) and info["vn30_bh_ann_return_net_27_5"] == pytest.approx(bh(y, 27.5))
    assert bh(r, 27.5) < bh(r, 0.0)  # costs > 0: net differs from gross (the entry from cash is paid)
    assert info["tracking_diff_ann_net_27_5"] != pytest.approx(info["tracking_diff_ann_gross"], abs=1e-12)
    assert info["n_bad_date_rows"] == 4 and isinstance(info["openpyxl_version"], str) and info["openpyxl_version"]
    for name in ("etf_table", "etf_table_anomaly_sensitivity"):
        tab = t[name]
        w = {"BOCPD-hyst": sig["BOCPD-hyst"].to_numpy(float), "JM-CV": sig["JM-CV"].to_numpy(float), "VT-A(R3)": w_r3, "Mua-giữ ETF": np.ones(len(sig))}
        for row, ww in w.items():
            assert (tab[tab["row"] == row]["cash_share"] == float((ww == 0).mean())).all()
    vt = t["etf_table"]
    assert (vt[vt["row"] == "VT-A(R3)"]["cash_share"] == float((w_r3 == 0).mean())).all() and (w_r3 < 1).all()  # "w < 1" would give 1.0
    assert (vt[vt["row"] == "Mua-giữ ETF"]["cash_share"] == 0.0).all()


def test_etf_build_cuts_the_file_at_the_plan_holdout_end_and_ignores_junk_after_it(tmp_path):
    full, sig, h, close = _etf_inputs()
    px = rh.synthetic_prices(rh.read_dev_prices(), 30)
    f = tmp_path / "etf.xlsx"
    sha = rh.write_fake_etf_xlsx(f, px, after_cut_junk=True)  # three rows with unparseable prices after px.index[-1]
    plan = {**plan_stub(), "holdout_end": str(px.index[-1].date()), "etf": {**rh.ETF_SPEC, "file": "etf.xlsx", "sha256": sha}}
    out = etf_line.build(tmp_path, plan, full, sig, np.ones(len(sig)), B=50)
    info = out["etf_info"].iloc[0]
    assert info["status"] == "ok", info.get("reason")
    assert info["last_etf_close_used"] <= plan["holdout_end"] and info["n_bad_date_rows"] == 0
    assert isinstance(info["openpyxl_version"], str) and "etf_table" in out
    # one day earlier: the cut really is the plan's holdout_end (the last real day is then skipped too)
    early = {**plan, "holdout_end": str((px.index[-1] - pd.Timedelta(days=7)).date())}
    info2 = etf_line.build(tmp_path, early, full, sig, np.ones(len(sig)), B=50)["etf_info"].iloc[0]
    assert info2["status"] == "ok" and info2["last_etf_close_used"] <= early["holdout_end"] < info["last_etf_close_used"]


def test_preflight_etf_report_has_bad_date_rows_and_the_reader_version(monkeypatch, tmp_path):
    df = rh.synthetic_prices(rh.read_dev_prices(), 30)
    p = tmp_path / rh.ETF_SPEC["file"]
    h = rh.write_fake_etf_xlsx(p, df)
    dev_fc, dev_sig, _ = rh.resolve_dev_inputs()
    monkeypatch.setattr(g, "ROOT", tmp_path)
    monkeypatch.setattr(rh, "resolve_dev_inputs", lambda: (dev_fc, dev_sig, {}))
    rep = rh.preflight_etf({"etf": {**rh.ETF_SPEC, "sha256": h}})
    import openpyxl
    assert isinstance(rep["n_bad_date_rows"], int) and rep["openpyxl_version"] == openpyxl.__version__


# ------------------------------------------------------------------ README
def test_readme_lists_the_three_test_files_explicitly_and_the_headings_are_in_order():
    txt = (Path(g.__file__).parent / "README.md").read_text(encoding="utf-8")
    assert "test_vn_c_holdout_*" not in txt  # no glob
    for name in ("test_vn_c_holdout_guard.py", "test_vn_c_holdout_pieces.py", "test_vn_c_holdout_e2e.py"):
        assert f"tests/{name}" in txt and (Path(__file__).parent / name).exists()
    heads = [x for x in txt.splitlines() if x.startswith("## ")]
    want = ["Kiểm tra trước 2026-12-20", "Thứ tự các bước", "Điều kiện khóa từ chối", "Nếu một bước sập", "Dòng ETF", "Giới hạn cần nhớ"]
    assert [next(i for i, h in enumerate(heads) if w in h) for w in want] == list(range(len(want)))
    assert "--preflight-etf" in txt and "Thanh tự chạy" in txt


# ------------------------------------------------------------------ isolation
def test_every_holdout_test_runs_with_the_real_outputs_redirected():
    assert g.TRIALS != _REAL["trials"] and g.RESULTS != _REAL["results"] and g.MIRROR != _REAL["mirror"] and g.FREEZE_MIRROR != _REAL["freeze"]
    assert _REAL["trials"] == Path(g.__file__).resolve().parent.parent / "trials.jsonl"
    assert g.ROOT == Path(g.__file__).resolve().parents[3] and g.PLAN_PATH == Path(g.__file__).resolve().parent / "holdout_plan.json"  # no sandbox leaked


def test_the_snapshot_notices_a_change_of_the_real_trials_file(monkeypatch, tmp_path):
    fake = tmp_path / "trials.jsonl"
    fake.write_text("a\n")
    monkeypatch.setitem(_REAL, "trials", fake)
    before = _real_snapshot()
    fake.write_text("a\nb\n")
    assert _real_snapshot() != before
