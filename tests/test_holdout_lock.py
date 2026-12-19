"""One-time holdout lock, and a full dry run of the holdout path on SYNTHETIC prices."""

import json
import subprocess
from datetime import date

import numpy as np
import pandas as pd
import pytest

from core.models import EWMA, BayesHAR, Calibrated, GARCHt
from vietnam import data
from vietnam.method1_bayes_forgetting import holdout_guard as g
from vietnam.method1_bayes_forgetting import run as vn_run
from vietnam.method1_bayes_forgetting import significance as sg

OK_DAY = date(2027, 1, 5)


def _git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=cwd, check=True,
                   capture_output=True)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A throw-away git repository with a frozen tag, one code file, one data file."""
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "code.py").write_text("x = 1\n")
    (tmp_path / "d.csv").write_text("a\n1\n")
    (tmp_path / ".gitignore").write_text("d.csv\nout.csv\nresults/\n")
    plan = {"frozen_tag": "frozen", "not_before": "2026-12-20", "holdout_end": "2026-11-20", "sigma_star": 0.01,
            "environment": g.environment(), "data_sha256": {"d.csv": g.sha256(tmp_path / "d.csv")}}
    (tmp_path / "pkg" / "plan.json").write_text(json.dumps(plan))
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "x")
    _git(tmp_path, "tag", "-a", "frozen", "-m", "x")
    monkeypatch.setattr(g, "ROOT", tmp_path)
    monkeypatch.setattr(g, "HERE", tmp_path)
    monkeypatch.setattr(g, "CODE_PATHS", ["pkg"])
    monkeypatch.setattr(g, "PLAN_PATH", tmp_path / "pkg" / "plan.json")
    monkeypatch.setattr(g, "MIRROR", tmp_path / "openings.jsonl")
    yield tmp_path
    g._release_process_lock()


def _do(step, repo):
    g.begin(step, today=OK_DAY)
    out = repo / "out.csv"
    out.write_text("1")
    g.finish(step, [out])


def _crash():
    g._release_process_lock()  # what the operating system does when the process dies


def _set_plan(repo, **kw):
    f = repo / "pkg" / "plan.json"
    f.write_text(json.dumps({**json.loads(f.read_text()), **kw}))


def test_begin_records_before_returning(repo):
    g.begin("forecast_consolidated", today=OK_DAY)
    assert [r["event"] for r in g.records()] == ["begin"]


def test_refuses_before_date(repo):
    with pytest.raises(g.HoldoutLockError, match="before"):
        g.begin("forecast_consolidated", today=date(2026, 12, 19))
    assert g.records() == []
    g.begin("forecast_consolidated", today=date(2026, 12, 20))  # the day itself is allowed


def test_check_records_nothing(repo):
    g.check("forecast_consolidated", today=OK_DAY)
    assert g.records() == []


def test_refuses_other_library_versions(repo, monkeypatch):
    monkeypatch.setattr(g, "environment", lambda: {"python": "0"})
    with pytest.raises(g.HoldoutLockError, match="library versions"):
        g.begin("forecast_consolidated", today=OK_DAY)


def test_code_outside_the_analysis_does_not_block(repo):
    (repo / "other.py").write_text("y = 1\n")
    g.begin("forecast_consolidated", today=OK_DAY)


@pytest.mark.parametrize("how", ["stash", "checkout", "clean", "worktree"])
def test_records_survive_git_operations(repo, how, tmp_path_factory, monkeypatch):
    _do("forecast_consolidated", repo)
    if how == "stash":
        _git(repo, "stash", "-u")
    elif how == "checkout":
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "records")
        _git(repo, "checkout", "-q", "frozen")
    elif how == "clean":
        _git(repo, "clean", "-fdxq")
        (repo / "d.csv").write_text("a\n1\n")
    else:
        wt = tmp_path_factory.mktemp("wt") / "w"
        _git(repo, "worktree", "add", "-q", str(wt), "frozen")
        (wt / "d.csv").write_text("a\n1\n")
        monkeypatch.setattr(g, "ROOT", wt)
        monkeypatch.setattr(g, "HERE", wt)
        monkeypatch.setattr(g, "PLAN_PATH", wt / "pkg" / "plan.json")
    assert len(g.records()) == 2
    with pytest.raises(g.HoldoutLockError, match="already done"):
        g.begin("forecast_consolidated", today=OK_DAY)


@pytest.mark.parametrize("trace", ["mirror", "results", "log"])
def test_refuses_if_records_lost_but_traces_exist(repo, trace):
    if trace == "mirror":
        g.MIRROR.write_text("{}\n")
    elif trace == "results":
        (repo / "results").mkdir()
        (repo / "results" / "vn_a_scores_holdout.csv").write_text("x")
    else:
        (repo / "trials.jsonl").write_text(json.dumps({"split": "dev"}) + "\n" + json.dumps({"split": "holdout"}) + "\n")
    with pytest.raises(g.HoldoutLockError, match="traces"):
        g.begin("forecast_consolidated", today=OK_DAY)


def test_damaged_records_fail_closed(repo):
    (g.state_dir() / "openings.jsonl").write_text('{"event": "beg')
    with pytest.raises(g.HoldoutLockError, match="damaged"):
        g.begin("forecast_consolidated", today=OK_DAY)


def test_moved_tag_is_detected_and_amendment_allowed(repo):
    _do("forecast_consolidated", repo)
    old = g.records()[0]["tag_commit"]
    (repo / "pkg" / "code.py").write_text("x = 3\n")
    _git(repo, "commit", "-qam", "fix")
    _git(repo, "tag", "-f", "-a", "frozen", "-m", "moved")
    with pytest.raises(g.HoldoutLockError, match="changed after the opening"):
        g.begin("forecast_vci", today=OK_DAY)
    _set_plan(repo, amends=old, amend_reason="crash")  # amended, but the old tag name is reused
    _git(repo, "commit", "-qam", "plan")
    _git(repo, "tag", "-f", "-a", "frozen", "-m", "moved again")
    with pytest.raises(g.HoldoutLockError, match="changed after the opening"):
        g.begin("forecast_vci", today=OK_DAY)
    _set_plan(repo, frozen_tag="frozen2", amends=old, amend_reason=" ")
    _git(repo, "commit", "-qam", "plan")
    _git(repo, "tag", "-a", "frozen2", "-m", "x")
    with pytest.raises(g.HoldoutLockError, match="changed after the opening"):  # empty reason
        g.begin("forecast_vci", today=OK_DAY)
    def retag(name, **kw):
        _set_plan(repo, frozen_tag=name, **kw)
        _git(repo, "commit", "-q", "--allow-empty", "-am", "plan")
        _git(repo, "tag", "-a", name, "-m", "x")

    retag("wrong", amend_reason="crash in step 2", amends="0" * 40)
    with pytest.raises(g.HoldoutLockError, match="changed after the opening"):
        g.begin("forecast_vci", today=OK_DAY)
    retag("design", amends=old, sigma_star=0.5)  # an amendment may not touch the design
    with pytest.raises(g.HoldoutLockError, match="frozen plan"):
        g.begin("forecast_vci", today=OK_DAY)
    retag("frozen3", amends=old, sigma_star=0.01)
    _do("forecast_vci", repo)
    # a second amendment must name the LATEST recorded commit, not the first
    retag("frozen4", amends=old)
    with pytest.raises(g.HoldoutLockError, match="changed after the opening"):
        g.begin("forecast_cafef", today=OK_DAY)
    retag("frozen5", amends=g.records()[-2]["tag_commit"])
    g.begin("forecast_cafef", today=OK_DAY)


def test_line_endings_of_the_plan_do_not_matter(repo):
    _do("forecast_consolidated", repo)
    a = g._freeze_id(g.load_plan())
    f = repo / "pkg" / "plan.json"
    f.write_bytes(json.dumps(json.loads(f.read_text()), indent=2).replace("\n", "\r\n").encode())
    assert g._freeze_id(g.load_plan()) == a


@pytest.mark.parametrize("name", ["ignored.py", "thành.py"])
def test_ignored_or_unusual_untracked_code_is_seen(repo, name):
    (repo / ".git" / "info").mkdir(exist_ok=True)
    (repo / ".git" / "info" / "exclude").write_text("ignored.py\n")
    (repo / "pkg" / name).write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(g.HoldoutLockError, match="code differs"):
        g.begin("forecast_consolidated", today=OK_DAY)


def test_code_paths_cover_everything_the_analysis_imports():
    """Every project module imported by run.py / significance.py lies inside CODE_PATHS."""
    import fnmatch
    import sys

    root = vn_run.HERE.parents[1]
    # a fresh process: other test files may already have imported other methods here
    code = ("import sys; from vietnam.method1_bayes_forgetting import run, significance; "
            "print(*[m.__file__ for n, m in list(sys.modules.items()) "
            "if n.split('.')[0] in ('core', 'australia', 'vietnam') and getattr(m, '__file__', None)], sep='|')")
    out = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, check=True).stdout
    mods = out.strip().split("|")
    rel = [p.replace("\\", "/")[len(root.as_posix()) + 1:] for p in mods]
    ok = [x.startswith(("core/", "vietnam/method1_bayes_forgetting/")) or (x.count("/") == 1 and fnmatch.fnmatch(x, "*/*.py")) for x in rel]
    assert len(rel) > 10 and all(ok), [x for x, k in zip(rel, ok) if not k]
    assert g.CODE_PATHS == ["core", ":(glob)australia/*.py", ":(glob)vietnam/*.py", "vietnam/method1_bayes_forgetting"]


def test_only_one_process_at_a_time(repo):
    g.begin("forecast_consolidated", today=OK_DAY)
    with pytest.raises(g.HoldoutLockError, match="this process"):
        g.begin("forecast_consolidated", "hung?", today=OK_DAY)
    held, g._lock_handle = g._lock_handle, None  # look at it from "another process"
    try:
        with pytest.raises(g.HoldoutLockError, match="another process"):
            g.begin("forecast_consolidated", "hung?", today=OK_DAY)
    finally:
        g._lock_handle = held


def test_refused_begin_releases_the_process_lock(repo):
    with pytest.raises(g.HoldoutLockError):
        g.begin("forecast_vci", today=OK_DAY)
    g.begin("forecast_consolidated", today=OK_DAY)


def test_finish_twice_refused_and_outputs_copied(repo):
    _do("forecast_consolidated", repo)
    assert (g.state_dir() / "out.csv").read_text() == "1"
    with pytest.raises(g.HoldoutLockError, match="already done"):
        g.finish("forecast_consolidated", [repo / "out.csv"])


@pytest.mark.parametrize("change", ["edit", "untracked", "plan", "committed"])
def test_refuses_changed_code(repo, change):
    if change == "plan":
        _set_plan(repo, sigma_star=0.02)
    else:
        (repo / "pkg" / ("new.py" if change == "untracked" else "code.py")).write_text("x = 2\n")
    if change == "committed":
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "later")
    with pytest.raises(g.HoldoutLockError, match="code differs"):
        g.begin("forecast_consolidated", today=OK_DAY)
    assert g.records() == []


def test_missing_tag_refused(repo):
    _git(repo, "tag", "-d", "frozen")
    with pytest.raises(g.HoldoutLockError):
        g.begin("forecast_consolidated", today=OK_DAY)


def test_refuses_changed_or_missing_data(repo):
    (repo / "d.csv").write_text("a\n2\n")
    with pytest.raises(g.HoldoutLockError, match="frozen hashes"):
        g.begin("forecast_consolidated", today=OK_DAY)
    (repo / "d.csv").unlink()
    with pytest.raises(g.HoldoutLockError, match="frozen hashes"):
        g.begin("forecast_consolidated", today=OK_DAY)


def test_done_step_cannot_repeat_even_with_reason(repo):
    _do("forecast_consolidated", repo)
    for why in ("", "again"):
        with pytest.raises(g.HoldoutLockError, match="already done"):
            g.begin("forecast_consolidated", why, today=OK_DAY)


def test_crashed_step_needs_reason(repo):
    g.begin("forecast_consolidated", today=OK_DAY)
    _crash()
    for why in ("", "   "):
        with pytest.raises(g.HoldoutLockError, match="reason"):
            g.begin("forecast_consolidated", why, today=OK_DAY)
    g.begin("forecast_consolidated", "power cut", today=OK_DAY)
    assert g.records()[-1]["resume_reason"] == "power cut"


def test_reason_without_start_refused(repo):
    with pytest.raises(g.HoldoutLockError, match="never started"):
        g.begin("forecast_consolidated", "because", today=OK_DAY)


def test_order_and_output_integrity(repo):
    for step in ("forecast_vci", "forecast_cafef", "statistics"):
        with pytest.raises(g.HoldoutLockError, match="needs"):
            g.begin(step, today=OK_DAY)
    _do("forecast_consolidated", repo)
    (repo / "out.csv").unlink()
    with pytest.raises(g.HoldoutLockError, match="missing or changed"):
        g.begin("forecast_vci", today=OK_DAY)
    (repo / "out.csv").write_text("tampered")
    with pytest.raises(g.HoldoutLockError, match="changed"):
        g.begin("forecast_vci", today=OK_DAY)
    with pytest.raises(g.HoldoutLockError, match="never begun"):
        g.finish("statistics", [])


def test_statistics_needs_every_forecast(repo):
    _do("forecast_consolidated", repo)
    _do("forecast_vci", repo)
    with pytest.raises(g.HoldoutLockError, match="needs forecast_cafef"):
        g.begin("statistics", today=OK_DAY)


def test_unknown_step(repo):
    with pytest.raises(g.HoldoutLockError, match="unknown"):
        g.begin("other", today=OK_DAY)


# ------------------------------------------------------------ pieces of the analysis
def test_cut_before_consolidation(monkeypatch):
    d = pd.bdate_range("2015-01-05", periods=10)
    seen = []

    def fake(name, refresh=False):
        c = pd.Series(np.linspace(100, 109, 10), index=d)
        return pd.DataFrame({"close": c, "high": c * 1.01, "low": c * 0.99})

    real = data.consolidate

    def spy(src, last):
        seen.append(max(s.index.max() for s in src.values()))
        return real(src, last)

    monkeypatch.setattr(data, "load_source", fake)
    monkeypatch.setattr(data, "consolidate", spy)
    out = vn_run.load_prices("consolidated", d[5])
    assert seen == [d[5]] and out.index[-1] == d[5]
    assert vn_run.load_prices("vci", d[5]).index[-1] == d[5]


def test_range_spread_and_doubtful_days():
    d = pd.bdate_range("2015-01-05", periods=4)
    c = pd.Series([100.0, 101, 102, 103], index=d)

    def src():
        return pd.DataFrame({"close": c, "high": c * 1.01, "low": c * 0.99})

    a, b = src(), src()
    b.loc[d[1], "low"] *= 0.98  # 2% lower: still inside the +-7% band, so admissible
    b.loc[d[2], "high"] = 50.0  # inadmissible: only one range left
    out = data.consolidate({"cafef": a, "vci": b, "vni": src()})
    assert np.isclose(out["range_spread"].iloc[1], -np.log(0.98))
    assert np.allclose(out["range_spread"].iloc[[0, 2, 3]], 0)
    assert sg.doubtful_days(out).tolist() == [False, True, True, False]


def test_sensitive_decision_window():
    n = 20
    p = pd.DataFrame({"status": "consensus", "n_range_sources": 2, "range_spread": 0.0},
                     index=pd.bdate_range("2015-01-05", periods=n))
    p.iloc[10, 2] = 0.05  # bad day 10: decisions t with t-5 <= 10 <= t+2, i.e. t = 8..15
    assert np.flatnonzero(sg.sensitive_decisions(p)).tolist() == list(range(8, 16))


def test_doubtful_day_thresholds():
    p = pd.DataFrame({"status": ["consensus", "single", "arbitrated", "consensus", "consensus", "consensus"],
                      "n_range_sources": [2, 2, 2, 1, 2, 3], "range_spread": [0.0, 0, 0, 0, 0.0101, 0.0099]})
    assert sg.doubtful_days(p).tolist() == [False, True, True, True, True, False]


def test_range_spread_sees_the_high_too():
    d = pd.bdate_range("2015-01-05", periods=2)
    c = pd.Series([100.0, 101], index=d)
    a, b = (pd.DataFrame({"close": c, "high": c * 1.01, "low": c * 0.99}) for _ in range(2))
    b.loc[d[1], "high"] *= 1.02
    assert np.isclose(data.consolidate({"cafef": a, "vci": b, "vni": a})["range_spread"].iloc[1], np.log(1.02))


def test_compare_dev():
    dev = pd.DataFrame({"date": pd.to_datetime(["2023-01-02"] * 2), "model": ["m", "GARCH(1,1)-t"], "var": 1e-4, "logscore": 3.0})
    assert vn_run.compare_dev(dev.copy(), dev)["ok"].all()
    ok = lambda new, **k: vn_run.compare_dev(new, dev, **k)["ok"].to_dict()  # noqa: E731
    assert ok(dev.assign(var=1e-4 * (1 + 5e-5))) == {"m": False, "GARCH(1,1)-t": True}  # optimiser tolerance
    assert ok(dev.assign(var=1.1e-4)) == {"m": False, "GARCH(1,1)-t": False}
    assert ok(dev.assign(logscore=3.1)) == {"m": False, "GARCH(1,1)-t": False}
    assert ok(dev.iloc[:1]) == {"m": True, "GARCH(1,1)-t": False}  # missing row
    assert ok(dev.iloc[:1], models=["m"]) == {"m": True}


def test_end_date_check(monkeypatch):
    end = pd.Timestamp("2026-11-20")
    monkeypatch.setattr(vn_run.data, "source_dates", lambda n: pd.DatetimeIndex([end] if n != "dnse" else ["2026-11-19"]))
    vn_run.check_end_dates("vci", end)
    with pytest.raises(RuntimeError, match="dnse"):
        vn_run.check_end_dates("consolidated", end)


def test_ci_table_by_hand():
    rng = np.random.default_rng(1)
    _, a, b, _ = sg.CONFIRM[0]
    ls = pd.DataFrame({a: rng.standard_normal(500) + 0.1, b: rng.standard_normal(500)})
    r = sg.dm_test((ls[a] - ls[b]).to_numpy())
    t = sg.ci_table(ls).iloc[0]
    se = r["mean_diff"] / r["stat"]
    assert np.isclose(t["ci95_lo"], r["mean_diff"] - 1.96 * se) and np.isclose(t["ci95_hi"], r["mean_diff"] + 1.96 * se)


def _fc(n=700, seed=2):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range("2015-01-05", periods=n)
    y = 0.01 * rng.standard_t(4, n)
    rows = []
    for m, v in (("EWMA(0.94)+cal", np.full(n, 2e-4)), (sg.BEST, np.full(n, 1.7e-4))):
        rows.append(pd.DataFrame({"date": d, "model": m, "var": v, "y_next": y, "logscore": 3.0 + 0.1 * rng.standard_normal(n)}))
    return pd.concat(rows, ignore_index=True)


def test_tail_c5_by_hand():
    from scipy import stats

    fc = _fc(250)  # fewer than 252 decisions: nu stays at its starting value 8
    d = pd.Index(sorted(fc["date"].unique()))
    out = sg.tail_adjusted_c5(fc, d).set_index("variant")["mean_diff"]
    e = fc[fc["model"] == "EWMA(0.94)+cal"]
    b = fc[fc["model"] == sg.BEST]
    t = stats.t.logpdf(e["y_next"], 8, scale=np.sqrt(e["var"] * 6 / 8))
    assert np.isclose(out["BEST vs EWMA+cal with t tail"], b["logscore"].mean() - t.mean())
    n = stats.norm.logpdf(b["y_next"], scale=np.sqrt(b["var"])).mean() - stats.norm.logpdf(e["y_next"], scale=np.sqrt(e["var"])).mean()
    assert np.isclose(out["both as Normal"], n)


def test_tail_c5_has_no_look_ahead_and_uses_history():
    fc = _fc()
    d = pd.Index(sorted(fc["date"].unique()))
    base = sg.tail_adjusted_c5(fc, d[:500])["mean_diff"].iloc[0]
    later = fc.copy()
    later.loc[later["date"] >= d[500], "y_next"] *= 30.0
    assert np.isclose(base, sg.tail_adjusted_c5(later, d[:500])["mean_diff"].iloc[0], rtol=0, atol=1e-14)
    # row 504 re-estimates nu (504 = 8 x 63): at its decision only outcomes of rows <= 502 are known
    edge = fc.copy()
    edge.loc[edge["date"] == d[503], "y_next"] *= 30.0
    sel = d[504:505].append(d[505:566])
    assert np.isclose(sg.tail_adjusted_c5(fc, sel)["mean_diff"].iloc[0], sg.tail_adjusted_c5(edge, sel)["mean_diff"].iloc[0], atol=1e-14)
    past = fc.copy()
    past.loc[past["date"] == d[400], "y_next"] *= 30.0  # earlier outcomes DO matter (history before the scored dates)
    assert not np.isclose(sg.tail_adjusted_c5(fc, sel)["mean_diff"].iloc[0], sg.tail_adjusted_c5(past, sel)["mean_diff"].iloc[0], atol=1e-9)


def test_r3_offsets_differ_and_match_backtest():
    fc = _fc()
    rng = np.random.default_rng(5)
    fc["var"] = 1e-4 * np.exp(rng.standard_normal(len(fc)))
    out = sg.r3_offsets(fc, 0.01)
    g3 = fc[fc["model"] == sg.BEST].iloc[3:]
    cfg = sg.backtest.BacktestConfig(sigma_star=0.01, cost_bps_side=27.5, rebalance_every=5)
    want = sg.backtest.metrics(sg.backtest.run(g3["var"].to_numpy(), g3["y_next"].to_numpy(), cfg))["sharpe"]
    assert np.isclose(out["sharpe"].iloc[3], want) and out["sharpe"].nunique() == 5


def test_range_sensitivity_drops_exactly_the_flagged_days():
    _, a, b, _ = sg.CONFIRM[0]
    d = pd.bdate_range("2015-01-05", periods=300)
    ls = pd.DataFrame(np.random.default_rng(3).standard_normal((300, 2)), index=d, columns=[a, b])
    drop = pd.Series(np.arange(300) % 10 == 0, index=d)
    few = sg.range_sensitivity(ls, drop)
    assert few.columns.tolist() == ["n"] and few["n"].iloc[0] == 270  # below 300: count only
    ls = pd.concat([ls, ls.set_index(ls.index + pd.Timedelta(days=2000))])
    drop = pd.concat([drop, drop.set_axis(drop.index + pd.Timedelta(days=2000))])
    t = sg.range_sensitivity(ls, drop).iloc[0]
    assert t["n"] == 540 and np.isclose(t["mean_diff"], (ls[a] - ls[b])[~drop].mean())


def test_single_source_range_filter(monkeypatch):
    d = pd.bdate_range("2015-01-05", periods=4)
    c = pd.Series([100.0, 101, 102, 103], index=d)
    raw = pd.DataFrame({"close": c, "high": c * 1.01, "low": c * 0.99})
    raw.loc[d[2], "low"] = 10.0
    monkeypatch.setattr(data, "load_source", lambda n, refresh=False: raw)
    out = vn_run.load_prices("vci", d[3])
    assert out["low"].isna().tolist() == [False, False, True, False]


# ------------------------------------------------------------ full dry run, synthetic data
def test_full_holdout_dry_run(tmp_path, monkeypatch):
    rng = np.random.default_rng(0)
    d = pd.bdate_range("2013-01-01", "2024-12-31")
    h, r = np.full(len(d), 1e-4), np.empty(len(d))
    for i in range(len(d)):
        if i:
            h[i] = 2e-6 + 0.08 * r[i - 1] ** 2 + 0.9 * h[i - 1]
        r[i] = np.sqrt(h[i]) * rng.standard_normal()
    c = pd.Series(1000 * np.exp(np.cumsum(r)), index=d)
    w = np.exp(np.sqrt(h) * np.abs(rng.standard_normal(len(d))) * 0.5)
    prices = pd.DataFrame({"close": c, "high": c * w, "low": c / w, "status": "consensus",
                           "n_range_sources": 2, "range_spread": 0.0})
    us = pd.Series(1000 * np.exp(np.cumsum(0.01 * rng.standard_normal(len(d)))), index=d - pd.Timedelta(days=1))
    res, log, us_file = tmp_path / "results", tmp_path / "trials.jsonl", tmp_path / "us.csv"
    us_file.write_text("x")
    start, end = pd.Timestamp("2023-06-01"), d[-11]  # prices go beyond the frozen end

    def models(smc=True):
        out = [EWMA(0.94), Calibrated(EWMA(0.94)), GARCHt(refit_every=250)]
        for lam in (1.0, 0.995):
            out += [BayesHAR(lam, us=True, base_k=4), Calibrated(BayesHAR(lam, us=True, base_k=4)),
                    Calibrated(BayesHAR(lam, base_k=4))]
        return out

    def load_prices(source, cut):
        p = prices.loc[:cut].copy()
        p["high"] *= {"consolidated": 1.0, "vci": 1.001, "cafef": 1.002}[source]
        return p

    monkeypatch.setattr(vn_run, "load_prices", load_prices)
    monkeypatch.setattr(vn_run.us_signal, "load_us_close", lambda: us)
    monkeypatch.setattr(vn_run.us_signal, "US_CACHE", us_file)
    monkeypatch.setattr(vn_run.data, "SOURCES", {})
    monkeypatch.setattr(vn_run, "RESULTS", res)
    monkeypatch.setattr(vn_run, "TRIAL_LOG", log)
    monkeypatch.setattr(vn_run, "DEV_START", start)
    monkeypatch.setattr(vn_run, "make_models", models)
    monkeypatch.setattr(sg, "DEV_START", start)
    monkeypatch.setattr(sg, "HERE", tmp_path)
    monkeypatch.setattr(sg, "MCS_REPS", 200)
    monkeypatch.setattr(sg, "SHARPE_BOOT_REPS", 50)
    y = np.log(c).diff().shift(-1)
    nd = pd.Series(d, index=d).shift(-1)
    plan = {"frozen_tag": "t", "not_before": "2000-01-01", "holdout_end": str(end.date()),
            "environment": g.environment(),
            "sigma_star": float(y[nd <= vn_run.WARMUP_END].dropna().std()), "data_sha256": {}}
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    monkeypatch.setattr(g, "ROOT", tmp_path)
    monkeypatch.setattr(g, "PLAN_PATH", tmp_path / "plan.json")
    monkeypatch.setattr(g, "HERE", tmp_path)
    monkeypatch.setattr(g, "MIRROR", tmp_path / "openings.jsonl")
    monkeypatch.setattr(g, "code_differences", lambda tag: [])
    monkeypatch.setattr(g, "_git", lambda *a: ".\n" if "--git-common-dir" in a else "abc\n")
    monkeypatch.setattr(vn_run.data, "source_dates", lambda n: d)
    monkeypatch.setattr(vn_run.data, "SOURCES", {})
    events = []

    def spy(obj, name, label):
        real = getattr(obj, name)

        def wrapped(*a, **k):
            events.append(label(*a, **k) if callable(label) else label)
            return real(*a, **k)

        monkeypatch.setattr(obj, name, wrapped)

    spy(vn_run, "load_prices", lambda source, cut: "load_holdout" if cut > pd.Timestamp("2023-12-31") else "load_dev")
    spy(g, "begin", "begin")
    spy(g, "finish", "finish")
    spy(vn_run.trials, "log_trial", "log")
    spy(vn_run, "check_end_dates", "end_dates")
    for mod in (vn_run, sg):
        monkeypatch.setattr(mod, "print", raising=False,
                            value=lambda *a, **k: events.append("print_info" if str(a[0]).startswith(("preflight", "HOLDOUT", "DEV")) else "print_result"))

    vn_run.main([])  # dev
    dev = pd.read_csv(res / "vn_a_forecasts_dev_daily.csv")
    assert dev["date"].max() < "2024-01-01" and g.records() == []
    with pytest.raises(g.HoldoutLockError, match="needs"):
        sg.analyse("holdout", unseal=True)
    with pytest.raises(sg.splits.HoldoutSealedError):
        sg.analyse("holdout")
    with pytest.raises(SystemExit):
        vn_run.main(["--unseal-holdout", "--no-smc"])
    assert g.records() == []
    # a failed preflight must not open anything
    events.clear()
    bad = dev.assign(var=dev["var"] * 1.5)
    bad.to_csv(res / "vn_a_forecasts_dev_daily.csv", index=False)
    with pytest.raises(RuntimeError, match="not reproduced"):
        vn_run.main(["--unseal-holdout"])
    dev.to_csv(res / "vn_a_forecasts_dev_daily.csv", index=False)
    (tmp_path / "plan.json").write_text(json.dumps({**plan, "sigma_star": 0.5}))
    with pytest.raises(RuntimeError, match="sigma"):
        vn_run.main(["--unseal-holdout"])
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    assert g.records() == [] and "load_holdout" not in events and "begin" not in events
    for t in ("vci", "cafef"):
        vn_run.main(["--source", t, "--no-smc"])
    events.clear()
    vn_run.main(["--unseal-holdout"])
    key = [e for e in events if e not in ("print_info", "load_dev")]
    assert key[:6] == ["end_dates", "begin", "load_holdout", "log", "finish", "print_result"]
    ho = pd.read_csv(res / "vn_a_forecasts_holdout_daily.csv")
    assert ho["outcome_end"].max() == str(end.date())
    assert (g.state_dir() / "vn_a_backtest_holdout.csv").exists()
    # step 2 dies after the opening: it can be restarted only with a reason, which is logged
    real_select = vn_run.splits.select

    def die(*a, **k):
        raise MemoryError

    monkeypatch.setattr(vn_run.splits, "select", die)
    with pytest.raises(MemoryError):
        vn_run.main(["--unseal-holdout", "--source", "vci", "--no-smc"])
    monkeypatch.setattr(vn_run.splits, "select", real_select)
    g._release_process_lock()
    with pytest.raises(g.HoldoutLockError, match="give a reason"):
        vn_run.main(["--unseal-holdout", "--source", "vci", "--no-smc"])
    vn_run.main(["--unseal-holdout", "--source", "vci", "--no-smc", "--resume-reason", "memory"])
    assert g.records()[-2]["resume_reason"] == "memory"
    assert "memory" in json.loads(log.read_text(encoding="utf-8").splitlines()[-1])["note"]
    vn_run.main(["--unseal-holdout", "--source", "cafef", "--no-smc"])
    # a missing robustness file stops the statistics even if the lock were bypassed
    with monkeypatch.context() as m:
        m.setattr(g, "begin", lambda *a, **k: plan)
        m.setattr(sg, "run_mcs", lambda ls: (_ for _ in ()).throw(AssertionError("must not get here")))
        f = res / "vn_a_forecasts_holdout_cafef_daily.csv"
        f.rename(res / "hidden.csv")
        with pytest.raises(RuntimeError, match="missing robustness run"):
            sg.analyse("holdout", unseal=True)
        (res / "hidden.csv").rename(f)
    # a dev forecast that is not reproduced is flagged, not raised
    stored = dev.copy()
    stored.loc[stored["model"] == "EWMA(0.94)", "var"] *= 1.01
    stored.to_csv(res / "vn_a_forecasts_dev_daily.csv", index=False)
    events.clear()
    sg.analyse("holdout", unseal=True)
    key = [e for e in events if e not in ("print_info", "load_dev")]
    assert key[:5] == ["begin", "load_holdout", "log", "finish", "print_result"]
    assert (g.state_dir() / "vn_a_forecasts_holdout_daily.csv").exists()
    assert [(r["event"], r["step"]) for r in g.records()] == [
        ("begin", "forecast_consolidated"), ("done", "forecast_consolidated"), ("begin", "forecast_vci"), ("begin", "forecast_vci"),
        ("done", "forecast_vci"), ("begin", "forecast_cafef"), ("done", "forecast_cafef"), ("begin", "statistics"), ("done", "statistics")]
    with pytest.raises(g.HoldoutLockError, match="already done"):
        vn_run.main(["--unseal-holdout"])
    with pytest.raises(g.HoldoutLockError, match="already done"):
        sg.analyse("holdout", unseal=True)
    dm = pd.read_csv(res / "vn_a_dm_holdout.csv")
    assert set(dm["id"]) == {"C1", "C2", "C3", "C4", "C5"} and dm["p_holm"].notna().all()
    recs = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert recs[-1]["split"] == "holdout" and {x["model"] for x in recs[-1]["results"]["dev_reproduction"] if not x["ok"]} == {"EWMA(0.94)"}
    rob = pd.read_csv(res / "vn_a_robustness_holdout.csv").pivot(index="id", columns="source", values="mean_diff")
    assert (rob["vci"] != rob["cafef"]).all()
    tr = pd.read_csv(res / "vn_a_trading_holdout.csv").set_index("model")
    b = ho[(ho["model"] == sg.BEST) & (ho["date"] >= "2024-01-01")]
    cfg = sg.backtest.BacktestConfig(sigma_star=plan["sigma_star"], cost_bps_side=27.5, rebalance_every=5)
    want = sg.backtest.metrics(sg.backtest.run(b["var"].to_numpy(), b["y_next"].to_numpy(), cfg))
    assert np.isclose(tr.loc[sg.BEST, "sharpe"], want["sharpe"]) and np.isclose(tr.loc[sg.BEST, "avg_weight"], want["avg_weight"])
    assert len(recs[-1]["results"]["dev_reproduction"]) == 9 and "git_dirty_code" in recs[-1]
