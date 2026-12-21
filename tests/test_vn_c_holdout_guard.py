"""VN-C holdout lock (holdout/guard.py): every refusal condition, in throw-away git repositories only.

Nothing here touches the real repository's .git/vn_c_holdout or .git/vn_a_holdout: every test runs inside guard.sandbox.
"""

import json
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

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


_CLOCK_START = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)  # before not_before, as when these tests were written


@pytest.fixture(autouse=True)
def _fixed_clock():
    """The guard reads the wall clock (freeze time, record times and the default `today` of the not_before rule).
    Every test runs on a fixed clock that starts before not_before and advances one second per reading, so the
    results do not depend on the day the suite is run. Tests that need another clock still monkeypatch g.datetime."""
    now = [_CLOCK_START]

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            now[0] += timedelta(seconds=1)
            return now[0].astimezone(tz) if tz else now[0].replace(tzinfo=None)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(g, "datetime", Clock)
        yield


OK_DAY = date(2027, 1, 5)
PRE_DAY = date(2026, 12, 1)
REFUSED_AMEND = "changed after the opening|holdout_plan.json differs"  # an amendment that is not accepted is refused by one of the two


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                    "-c", "tag.gpgsign=false", *args], cwd=cwd, check=True, capture_output=True)


def put_vn_a(root, begin_time):
    rh.write_fake_vn_a(root, pd.DataFrame({"a": [1.0]}), pd.DataFrame({"b": [2.0]}), begin_time)


def vn_a_snapshot():
    d = g.vn_a_dir()
    return {p.name: p.read_bytes() for p in d.iterdir()} if d.exists() else None


@pytest.fixture
def raw_repo(tmp_path):
    """Sandboxed repository with a frozen tag; no freeze.json and no VN-A records yet."""
    root = tmp_path / "repo"
    root.mkdir()
    (root / "d.csv").write_text("a\n1\n")
    plan = {"frozen_tag": "frozen", "not_before": "2026-12-20", "holdout_end": "2026-11-20", "sigma_star_A": 0.01,
            "environment": g.environment(), "data_sha256": {"d.csv": g.sha256(root / "d.csv")}}
    with g.sandbox(**rh.make_repo(root, plan)):
        yield root


@pytest.fixture
def repo(raw_repo):
    """Frozen design: freeze.json written before a finished VN-A forecast_consolidated."""
    fr = g.write_freeze(today=PRE_DAY)
    put_vn_a(raw_repo, datetime.fromisoformat(fr["time_utc"]) + timedelta(minutes=1))
    return raw_repo


def do(step, root):
    g.begin(step, today=OK_DAY)
    out = root / "out.csv"
    out.write_text("1")
    g.finish(step, [out])


def crash():
    g._release_process_lock()  # what the operating system does when the process dies


def set_plan(root, **kw):
    f = root / "pkg" / "holdout_plan.json"
    f.write_text(json.dumps({**json.loads(f.read_text()), **kw}))


def retag(root, name, **kw):
    set_plan(root, frozen_tag=name, **kw)
    git(root, "commit", "-q", "--allow-empty", "-am", "plan")
    git(root, "tag", "-a", name, "-m", "x")


# ------------------------------------------------------------------ constants
def test_defaults_point_at_the_real_vn_c_files():
    here = Path(rh.__file__).resolve().parent
    assert g.STATE == "vn_c_holdout" and g.VN_A_STATE == "vn_a_holdout"
    assert g.STEPS == {"vnc_forecast": [], "vnc_statistics": ["vnc_forecast"]}
    assert "numba" in g.PACKAGES and "numba" in g.environment()
    assert g.CODE_PATHS == ["core", ":(glob)*.py", ":(glob)vietnam/*.py", "vietnam/method2_bocpd_vs_jump", ":(glob)tests/test_vn_c_holdout_*.py"]
    assert (g.HERE, g.ROOT) == (here, here.parents[2]) and (g.ROOT / "core").is_dir()


def test_code_paths_cover_everything_the_analysis_imports():
    """Every project module imported by run_holdout lies inside CODE_PATHS (fresh process: other tests import other methods)."""
    import fnmatch

    root = g.ROOT
    code = ("import sys; from vietnam.method2_bocpd_vs_jump.holdout import run_holdout; "
            "print(*[m.__file__ for n, m in list(sys.modules.items()) "
            "if n.split('.')[0] in ('core', 'australia', 'vietnam') and getattr(m, '__file__', None)], sep='|')")
    out = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, check=True).stdout
    rel = [p.replace("\\", "/")[len(root.as_posix()) + 1:] for p in out.strip().split("|")]
    ok = [x.startswith(("core/", "vietnam/method2_bocpd_vs_jump/")) or (x.count("/") == 1 and fnmatch.fnmatch(x, "vietnam/*.py")) for x in rel]
    assert len(rel) > 10 and all(ok), [x for x, k in zip(rel, ok) if not k]


# ------------------------------------------------------------------ freeze
def test_freeze_is_written_once_before_not_before(raw_repo):
    with pytest.raises(g.HoldoutLockError, match="before 2026-12-20"):
        g.write_freeze(today=date(2026, 12, 20))
    assert g.read_freeze() is None
    fr = g.write_freeze(today=PRE_DAY)
    assert g.read_freeze() == fr and json.loads(g.FREEZE_MIRROR.read_text()) == fr
    assert fr["tag_commit"] == g._git("rev-parse", "frozen^{commit}").strip()
    assert fr["holdout_plan_md_sha256"] == g.sha256(g.PLAN_PATH.parent / "HOLDOUT_PLAN.md")
    assert fr["holdout_plan_json_sha256"] == g.sha256(g.PLAN_PATH)
    with pytest.raises(g.HoldoutLockError, match="already exists"):
        g.write_freeze(today=PRE_DAY)


def test_freeze_refused_if_vn_a_already_begun(raw_repo):
    put_vn_a(raw_repo, g.datetime.now(timezone.utc))
    with pytest.raises(g.HoldoutLockError, match="VN-A has already begun"):
        g.write_freeze(today=PRE_DAY)


def test_freeze_refused_with_changed_code_data_or_libraries(raw_repo, monkeypatch):
    (raw_repo / "pkg" / "code.py").write_text("x = 2\n")
    with pytest.raises(g.HoldoutLockError, match="code differs"):
        g.write_freeze(today=PRE_DAY)
    git(raw_repo, "checkout", "pkg/code.py")
    (raw_repo / "d.csv").write_text("a\n2\n")
    with pytest.raises(g.HoldoutLockError, match="frozen hashes"):
        g.write_freeze(today=PRE_DAY)
    (raw_repo / "d.csv").write_text("a\n1\n")
    monkeypatch.setattr(g, "environment", lambda: {"python": "0"})
    with pytest.raises(g.HoldoutLockError, match="library versions"):
        g.write_freeze(today=PRE_DAY)
    assert g.read_freeze() is None


def test_begin_needs_the_freeze(raw_repo):
    put_vn_a(raw_repo, g.datetime.now(timezone.utc) + timedelta(days=1))
    with pytest.raises(g.HoldoutLockError, match="freeze.json is missing"):
        g.begin("vnc_forecast", today=OK_DAY)
    assert g.records() == []


def test_freeze_must_be_earlier_than_the_vn_a_begin(raw_repo):
    fr = g.write_freeze(today=PRE_DAY)
    t = datetime.fromisoformat(fr["time_utc"])
    put_vn_a(raw_repo, t - timedelta(minutes=1))
    with pytest.raises(g.HoldoutLockError, match="not before VN-A's begin"):
        g.begin("vnc_forecast", today=OK_DAY)
    put_vn_a(raw_repo, t)  # the same second is also refused
    with pytest.raises(g.HoldoutLockError, match="not before VN-A's begin"):
        g.begin("vnc_forecast", today=OK_DAY)
    put_vn_a(raw_repo, t + timedelta(seconds=1))
    g.begin("vnc_forecast", today=OK_DAY)


def test_freeze_compares_with_the_earliest_vn_a_begin(repo):
    d = g.vn_a_dir() / "openings.jsonl"
    early = datetime.fromisoformat(g.read_freeze()["time_utc"]) - timedelta(hours=1)
    d.write_text(json.dumps({"time_utc": early.isoformat(timespec="seconds"), "event": "begin", "step": g.VN_A_STEP}) + "\n" + d.read_text())
    with pytest.raises(g.HoldoutLockError, match="not before VN-A's begin"):
        g.begin("vnc_forecast", today=OK_DAY)


def test_tag_moved_between_freeze_and_opening(repo):
    (repo / "pkg" / "code.py").write_text("x = 3\n")
    git(repo, "commit", "-qam", "fix")
    git(repo, "tag", "-f", "-a", "frozen", "-m", "moved")
    with pytest.raises(g.HoldoutLockError, match="different commit than the one frozen"):
        g.begin("vnc_forecast", today=OK_DAY)
    assert g.records() == []


def test_plan_or_plan_text_changed_after_the_freeze(repo, monkeypatch):
    monkeypatch.setattr(g, "code_differences", lambda tag: [])  # isolate the freeze checks from the tag comparison
    f = repo / "pkg" / "holdout_plan.json"
    original = f.read_text()
    f.write_text(json.dumps({**json.loads(original), "sigma_star_A": 0.5}))
    with pytest.raises(g.HoldoutLockError, match="frozen plan"):
        g.begin("vnc_forecast", today=OK_DAY)
    f.write_text(json.dumps(json.loads(original), indent=2))  # same content, other bytes: the file hash is part of the freeze
    with pytest.raises(g.HoldoutLockError, match="holdout_plan.json differs"):
        g.begin("vnc_forecast", today=OK_DAY)
    f.write_text(original)
    (repo / "pkg" / "HOLDOUT_PLAN.md").write_text("changed\n")
    with pytest.raises(g.HoldoutLockError, match="HOLDOUT_PLAN.md differs"):
        g.begin("vnc_forecast", today=OK_DAY)
    (repo / "pkg" / "HOLDOUT_PLAN.md").write_text("plan\n")
    g.begin("vnc_forecast", today=OK_DAY)


# ------------------------------------------------------------------ VN-A conditions
def test_refuses_until_vn_a_forecast_consolidated_is_done(repo):
    d = g.vn_a_dir() / "openings.jsonl"
    lines = d.read_text().splitlines()
    d.write_text(lines[0] + "\n")  # begun, not done
    with pytest.raises(g.HoldoutLockError, match="not done"):
        g.begin("vnc_forecast", today=OK_DAY)
    d.write_text("")
    with pytest.raises(g.HoldoutLockError, match="no begin record|not done"):
        g.begin("vnc_forecast", today=OK_DAY)
    assert g.records() == []


def test_refuses_if_vn_a_output_missing_or_changed(repo):
    f = repo / g.VN_A_FORECASTS
    f.write_text("tampered")
    with pytest.raises(g.HoldoutLockError, match="VN-A forecast_consolidated is missing or changed"):
        g.begin("vnc_forecast", today=OK_DAY)
    f.unlink()
    with pytest.raises(g.HoldoutLockError, match="missing or changed"):
        g.begin("vnc_forecast", today=OK_DAY)


def test_refuses_if_the_vn_a_record_lacks_the_forecast_file(repo):
    d = g.vn_a_dir() / "openings.jsonl"
    begin, done = [json.loads(x) for x in d.read_text().splitlines()]
    done["outputs_sha256"] = {k: v for k, v in done["outputs_sha256"].items() if k != g.VN_A_FORECASTS}
    d.write_text(json.dumps(begin) + "\n" + json.dumps(done) + "\n")
    with pytest.raises(g.HoldoutLockError, match="lacks"):
        g.begin("vnc_forecast", today=OK_DAY)


def test_refuses_while_the_vn_a_lock_is_held_and_never_creates_it(repo):
    assert not (g.vn_a_dir() / "running.lock").exists() and g.vn_a_lock_held() is False
    g.begin("vnc_forecast", today=OK_DAY)
    assert not (g.vn_a_dir() / "running.lock").exists()  # looking at VN-A's lock does not create it
    crash()
    fh = (g.vn_a_dir() / "running.lock").open("a+")
    g._lock_file(fh)  # "VN-A is running a step"
    try:
        assert g.vn_a_lock_held() is True
        with pytest.raises(g.HoldoutLockError, match="VN-A's running.lock is held"):
            g.begin("vnc_forecast", "resume", today=OK_DAY)
    finally:
        g._unlock_file(fh)
        fh.close()
    assert g.vn_a_lock_held() is False
    g.begin("vnc_forecast", "resume", today=OK_DAY)


def test_the_vn_a_directory_is_never_written(repo):
    before = vn_a_snapshot()
    do("vnc_forecast", repo)
    do("vnc_statistics", repo)
    crash()
    assert vn_a_snapshot() == before and "running.lock" not in before


def test_vn_c_never_creates_the_vn_a_directory(raw_repo):
    assert g.vn_a_records() == [] and not g.vn_a_dir().exists()
    with pytest.raises(g.HoldoutLockError):
        g.begin("vnc_forecast", today=OK_DAY)
    assert not g.vn_a_dir().exists()


# ------------------------------------------------------------------ the usual lock behaviour
def test_begin_records_before_returning(repo):
    g.begin("vnc_forecast", today=OK_DAY)
    assert [r["event"] for r in g.records()] == ["begin"]
    assert g.records()[0]["environment"]["numba"]


def test_refuses_before_date(repo):
    with pytest.raises(g.HoldoutLockError, match="before"):
        g.begin("vnc_forecast", today=date(2026, 12, 19))
    assert g.records() == []
    g.begin("vnc_forecast", today=date(2026, 12, 20))  # the day itself is allowed


def test_check_records_nothing(repo):
    g.check("vnc_forecast", today=OK_DAY)
    assert g.records() == [] and not (g.state_dir() / "openings.jsonl").exists()


def test_refuses_other_library_versions(repo, monkeypatch):
    env = g.environment()
    monkeypatch.setattr(g, "environment", lambda: {**env, "numba": "0.0.1"})  # numba is pinned too
    with pytest.raises(g.HoldoutLockError, match="library versions"):
        g.begin("vnc_forecast", today=OK_DAY)


def test_code_outside_the_analysis_does_not_block(repo):
    (repo / "other.py").write_text("y = 1\n")
    g.begin("vnc_forecast", today=OK_DAY)


@pytest.mark.parametrize("change", ["edit", "untracked", "plan", "committed", "plan_text", "tests", "ignored"])
def test_refuses_changed_code(repo, change, monkeypatch):
    if change == "tests":
        monkeypatch.setattr(g, "CODE_PATHS", ["pkg", ":(glob)tests/test_vn_c_holdout_*.py"])
        (repo / "tests").mkdir()
        (repo / "tests" / "test_vn_c_holdout_x.py").write_text("x = 1\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "t")
        git(repo, "tag", "-f", "-a", "frozen", "-m", "re")
        (repo / "tests" / "test_vn_c_holdout_x.py").write_text("x = 2\n")
    elif change == "plan":
        set_plan(repo, sigma_star_A=0.02)
    elif change == "plan_text":
        (repo / "pkg" / "HOLDOUT_PLAN.md").write_text("edited\n")
    elif change == "ignored":
        (repo / ".git" / "info").mkdir(exist_ok=True)
        (repo / ".git" / "info" / "exclude").write_text("hidden.py\n")
        (repo / "pkg" / "hidden.py").write_text("x = 1\n")
    else:
        (repo / "pkg" / ("new.py" if change == "untracked" else "code.py")).write_text("x = 2\n")
    if change == "committed":
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "later")
    with pytest.raises(g.HoldoutLockError, match="code differs"):
        g.begin("vnc_forecast", today=OK_DAY)
    assert g.records() == []


def test_missing_tag_refused(repo):
    git(repo, "tag", "-d", "frozen")
    with pytest.raises(g.HoldoutLockError):
        g.begin("vnc_forecast", today=OK_DAY)


def test_refuses_changed_or_missing_data(repo):
    (repo / "d.csv").write_text("a\n2\n")
    with pytest.raises(g.HoldoutLockError, match="frozen hashes"):
        g.begin("vnc_forecast", today=OK_DAY)
    (repo / "d.csv").unlink()
    with pytest.raises(g.HoldoutLockError, match="frozen hashes"):
        g.begin("vnc_forecast", today=OK_DAY)


@pytest.mark.parametrize("how", ["stash", "checkout", "clean", "worktree"])
def test_records_survive_git_operations(repo, how, tmp_path_factory, monkeypatch):
    do("vnc_forecast", repo)
    keep = {rel: (repo / rel).read_bytes() for rel in (g.VN_A_FORECASTS, rh.VN_A_BACKTEST)}

    def restore(root):
        for rel, b in keep.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_bytes(b)

    if how == "stash":
        git(repo, "stash", "-u")
        restore(repo)
    elif how == "checkout":
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "records")
        git(repo, "checkout", "-q", "frozen")
    elif how == "clean":
        git(repo, "clean", "-fdxq")
        (repo / "d.csv").write_text("a\n1\n")
        restore(repo)
    else:
        wt = tmp_path_factory.mktemp("wt") / "w"
        git(repo, "worktree", "add", "-q", str(wt), "frozen")
        (wt / "d.csv").write_text("a\n1\n")
        restore(wt)
        monkeypatch.setattr(g, "ROOT", wt)
        monkeypatch.setattr(g, "HERE", wt)
        monkeypatch.setattr(g, "PLAN_PATH", wt / "pkg" / "holdout_plan.json")
    assert len(g.records()) == 2
    with pytest.raises(g.HoldoutLockError, match="already done"):
        g.begin("vnc_forecast", today=OK_DAY)


@pytest.mark.parametrize("trace", ["mirror", "results", "log"])
def test_refuses_if_records_lost_but_traces_exist(repo, trace):
    if trace == "mirror":
        g.MIRROR.write_text("{}\n")
    elif trace == "results":
        g.RESULTS.mkdir(parents=True)
        (g.RESULTS / "vnc_forecasts_holdout_daily.csv").write_text("x")
    else:
        g.TRIALS.write_text(json.dumps({"split": "dev"}) + "\n" + json.dumps({"split": "holdout"}) + "\n")
    with pytest.raises(g.HoldoutLockError, match="traces"):
        g.begin("vnc_forecast", today=OK_DAY)


def test_dev_logs_and_results_are_not_traces(repo):
    g.RESULTS.mkdir(parents=True)
    (g.RESULTS / "forecasts_daily.csv").write_text("x")
    g.TRIALS.write_text(json.dumps({"split": "dev"}) + "\n")
    g.begin("vnc_forecast", today=OK_DAY)


def test_damaged_records_fail_closed(repo):
    g.state_dir(create=True)
    (g.state_dir() / "openings.jsonl").write_text('{"event": "beg')
    with pytest.raises(g.HoldoutLockError, match="damaged"):
        g.begin("vnc_forecast", today=OK_DAY)


def test_only_one_process_at_a_time(repo):
    g.begin("vnc_forecast", today=OK_DAY)
    with pytest.raises(g.HoldoutLockError, match="this process"):
        g.begin("vnc_forecast", "hung?", today=OK_DAY)
    held, g._lock_handle = g._lock_handle, None  # look at it from "another process"
    try:
        with pytest.raises(g.HoldoutLockError, match="another process"):
            g.begin("vnc_forecast", "hung?", today=OK_DAY)
    finally:
        g._lock_handle = held


def test_refused_begin_releases_the_process_lock(repo):
    with pytest.raises(g.HoldoutLockError):
        g.begin("vnc_statistics", today=OK_DAY)
    g.begin("vnc_forecast", today=OK_DAY)


def test_finish_twice_refused_and_outputs_copied(repo):
    do("vnc_forecast", repo)
    assert (g.state_dir() / "out.csv").read_text() == "1"
    with pytest.raises(g.HoldoutLockError, match="already done"):
        g.finish("vnc_forecast", [repo / "out.csv"])


def test_done_step_cannot_repeat_even_with_reason(repo):
    do("vnc_forecast", repo)
    for why in ("", "again"):
        with pytest.raises(g.HoldoutLockError, match="already done"):
            g.begin("vnc_forecast", why, today=OK_DAY)


def test_crashed_step_needs_reason(repo):
    g.begin("vnc_forecast", today=OK_DAY)
    crash()
    for why in ("", "   "):
        with pytest.raises(g.HoldoutLockError, match="reason"):
            g.begin("vnc_forecast", why, today=OK_DAY)
    g.begin("vnc_forecast", "power cut", today=OK_DAY)
    assert g.records()[-1]["resume_reason"] == "power cut"


def test_reason_without_start_refused(repo):
    with pytest.raises(g.HoldoutLockError, match="never started"):
        g.begin("vnc_forecast", "because", today=OK_DAY)


def test_order_and_output_integrity(repo):
    with pytest.raises(g.HoldoutLockError, match="needs vnc_forecast"):
        g.begin("vnc_statistics", today=OK_DAY)
    do("vnc_forecast", repo)
    (repo / "out.csv").unlink()
    with pytest.raises(g.HoldoutLockError, match="missing or changed"):
        g.begin("vnc_statistics", today=OK_DAY)
    (repo / "out.csv").write_text("tampered")
    with pytest.raises(g.HoldoutLockError, match="changed"):
        g.begin("vnc_statistics", today=OK_DAY)
    with pytest.raises(g.HoldoutLockError, match="never begun"):
        g.finish("vnc_statistics", [])


def test_unknown_step(repo):
    with pytest.raises(g.HoldoutLockError, match="unknown"):
        g.begin("statistics", today=OK_DAY)


def test_moved_tag_is_detected_and_amendment_allowed(repo):
    do("vnc_forecast", repo)
    old = g.records()[0]["tag_commit"]
    (repo / "pkg" / "code.py").write_text("x = 3\n")
    git(repo, "commit", "-qam", "fix")
    git(repo, "tag", "-f", "-a", "frozen", "-m", "moved")
    with pytest.raises(g.HoldoutLockError, match=REFUSED_AMEND):
        g.begin("vnc_statistics", today=OK_DAY)
    set_plan(repo, amends=old, amend_reason="crash")  # amended, but the old tag name is reused
    git(repo, "commit", "-qam", "plan")
    git(repo, "tag", "-f", "-a", "frozen", "-m", "moved again")
    with pytest.raises(g.HoldoutLockError, match=REFUSED_AMEND):
        g.begin("vnc_statistics", today=OK_DAY)
    retag(repo, "frozen2", amends=old, amend_reason=" ")  # empty reason
    with pytest.raises(g.HoldoutLockError, match=REFUSED_AMEND):
        g.begin("vnc_statistics", today=OK_DAY)
    retag(repo, "wrong", amend_reason="crash in step 2", amends="0" * 40)
    with pytest.raises(g.HoldoutLockError, match=REFUSED_AMEND):
        g.begin("vnc_statistics", today=OK_DAY)
    retag(repo, "design", amends=old, sigma_star_A=0.5)  # an amendment may not touch the design
    with pytest.raises(g.HoldoutLockError, match="frozen plan"):
        g.begin("vnc_statistics", today=OK_DAY)
    retag(repo, "frozen3", amends=old, sigma_star_A=0.01)
    g.begin("vnc_statistics", today=OK_DAY)  # allowed: the amendment names the commit of the last begin
    crash()
    # a second amendment must name the LATEST recorded commit, not the first
    retag(repo, "frozen4", amends=old)
    with pytest.raises(g.HoldoutLockError, match=REFUSED_AMEND):
        g.begin("vnc_statistics", "restart", today=OK_DAY)
    retag(repo, "frozen5", amends=g.records()[-1]["tag_commit"])
    g.begin("vnc_statistics", "restart", today=OK_DAY)


def test_line_endings_of_the_plan_do_not_matter(repo):
    do("vnc_forecast", repo)
    a = g._freeze_id(g.load_plan())
    f = repo / "pkg" / "holdout_plan.json"
    f.write_bytes(json.dumps(json.loads(f.read_text()), indent=2).replace("\n", "\r\n").encode())
    assert g._freeze_id(g.load_plan()) == a


# ------------------------------------------------------------------ review round 4: new refusals
def test_vnc_forecast_refuses_if_vn_a_has_started_other_steps(repo):
    d = g.vn_a_dir() / "openings.jsonl"
    keep = d.read_text()
    t = datetime.fromisoformat(g.read_freeze()["time_utc"]) + timedelta(minutes=30)
    for event in ("begin", "done"):
        d.write_text(keep + json.dumps({"time_utc": t.isoformat(timespec="seconds"), "event": event, "step": "other_step", "outputs_sha256": {}}) + "\n")
        with pytest.raises(g.HoldoutLockError, match="other steps.*other_step"):
            g.begin("vnc_forecast", today=OK_DAY)
        assert g.records() == []
    d.write_text(keep)
    do("vnc_forecast", repo)
    d.write_text(keep + json.dumps({"time_utc": t.isoformat(timespec="seconds"), "event": "begin", "step": "other_step"}) + "\n")
    g.begin("vnc_statistics", today=OK_DAY)  # the order rule is about the first VN-C step only


@pytest.fixture
def frozen_copy(raw_repo, monkeypatch):
    """d.csv plays the role of a dev result file that is copied at freeze time."""
    monkeypatch.setattr(g, "FREEZE_COPIES", ("d.csv",))
    fr = g.write_freeze(today=PRE_DAY)
    put_vn_a(raw_repo, datetime.fromisoformat(fr["time_utc"]) + timedelta(minutes=1))
    return raw_repo


def test_freeze_copies_the_dev_results_and_a_dev_rerun_cannot_block(frozen_copy):
    assert g.dev_result_copy("d.csv") == g.copies_dir() / "d.csv" and (g.copies_dir() / "d.csv").read_text() == "a\n1\n"
    assert g.dev_result_copy("other.csv") is None
    (frozen_copy / "d.csv").write_text("a\n999\n")  # the dev script is rerun and its output changes
    assert g.data_differences(g.load_plan()) == []
    g.begin("vnc_forecast", today=OK_DAY)


def test_the_frozen_copy_itself_is_hash_checked(frozen_copy):
    (g.copies_dir() / "d.csv").write_text("a\n2\n")
    with pytest.raises(g.HoldoutLockError, match="frozen hashes"):
        g.begin("vnc_forecast", today=OK_DAY)
    (g.copies_dir() / "d.csv").unlink()
    with pytest.raises(g.HoldoutLockError, match="frozen hashes"):
        g.begin("vnc_forecast", today=OK_DAY)
    assert g.records() == []


def test_no_copy_before_the_freeze_and_a_bad_copy_stops_the_freeze(raw_repo, monkeypatch):
    monkeypatch.setattr(g, "FREEZE_COPIES", ("d.csv",))
    assert g.dev_result_copy("d.csv") is None and g.frozen_path("d.csv") == g.ROOT / "d.csv"
    real = g.shutil.copy2
    monkeypatch.setattr(g.shutil, "copy2", lambda a, b: (real(a, b), Path(b).write_text("broken"))[0])
    with pytest.raises(g.HoldoutLockError, match="copy of d.csv differs"):
        g.write_freeze(today=PRE_DAY)
    assert g.read_freeze() is None  # freeze.json is written last


def test_the_dev_result_files_are_the_frozen_copies_in_the_real_plan():
    plan = json.loads((Path(g.__file__).parent / "holdout_plan.json").read_text(encoding="utf-8"))
    assert set(g.FREEZE_COPIES) <= set(plan["data_sha256"]) and {Path(x).name for x in g.FREEZE_COPIES} == set(rh.DEV_RESULT_SHA)


def _log_trial(name):
    with g.TRIALS.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"trial": name, "split": "holdout"}) + "\n")


def test_a_step_whose_end_is_logged_cannot_be_resumed(repo):
    g.begin("vnc_forecast", today=OK_DAY)
    crash()
    _log_trial("vnc_holdout_forecast:start")
    g.begin("vnc_forecast", "after crash", today=OK_DAY)  # only a start record: resumable
    crash()
    _log_trial("vnc_holdout_forecast:end")  # results exist (crash between the log and finish)
    with pytest.raises(g.HoldoutLockError, match="end of vnc_forecast is already in trials.jsonl"):
        g.begin("vnc_forecast", "again", today=OK_DAY)
    with pytest.raises(g.HoldoutLockError, match="end of vnc_forecast"):
        g.begin("vnc_forecast", "", today=OK_DAY)


def test_the_end_of_one_step_does_not_block_the_other(repo):
    g.begin("vnc_forecast", today=OK_DAY)
    _log_trial("vnc_holdout_forecast:end")
    g.finish("vnc_forecast", [])
    g.begin("vnc_statistics", today=OK_DAY)
    crash()
    _log_trial("vnc_holdout_statistics:end")
    with pytest.raises(g.HoldoutLockError, match="end of vnc_statistics"):
        g.begin("vnc_statistics", "again", today=OK_DAY)


def test_amends_before_any_begin_does_not_skip_the_plan_file_hash(repo, monkeypatch):
    monkeypatch.setattr(g, "code_differences", lambda tag: [])
    set_plan(repo, amends="a" * 40, amend_reason="because")
    with pytest.raises(g.HoldoutLockError, match="holdout_plan.json differs"):
        g.begin("vnc_forecast", today=OK_DAY)
    assert g.records() == []


def test_amends_naming_the_wrong_commit_or_the_same_tag_does_not_skip_the_hash(repo, monkeypatch):
    do("vnc_forecast", repo)
    monkeypatch.setattr(g, "code_differences", lambda tag: [])
    old = g.records()[0]["tag_commit"]
    for kw in ({"amends": "b" * 40, "amend_reason": "x"}, {"amends": old, "amend_reason": " "}, {"amends": old, "amend_reason": "x"}):
        set_plan(repo, **kw)  # same tag name for the last one: not an amendment
        with pytest.raises(g.HoldoutLockError, match=REFUSED_AMEND):
            g.begin("vnc_statistics", today=OK_DAY)


def _set_freeze_time(t):
    p = g.state_dir() / "freeze.json"
    p.write_text(json.dumps({**json.loads(p.read_text()), "time_utc": t}))


def test_the_freeze_time_must_be_before_not_before_in_utc(repo):
    put_vn_a(repo, datetime(2027, 1, 1, tzinfo=timezone.utc))  # later than any freeze time tried below
    _set_freeze_time("2026-12-20T00:00:00+00:00")
    with pytest.raises(g.HoldoutLockError, match="not before not_before 2026-12-20"):
        g.begin("vnc_forecast", today=OK_DAY)
    _set_freeze_time("2026-12-19T23:59:59+00:00")
    g.begin("vnc_forecast", today=OK_DAY)
    crash()
    _set_freeze_time("2026-12-20T05:00:00+07:00")  # = 2026-12-19 22:00 UTC: before
    g.begin("vnc_forecast", "resume", today=OK_DAY)
    crash()
    _set_freeze_time("2026-12-20T05:00:00+00:00")
    with pytest.raises(g.HoldoutLockError, match="not before not_before"):
        g.begin("vnc_forecast", "resume 2", today=OK_DAY)


@pytest.mark.parametrize("utc, ok", [(datetime(2026, 12, 19, 23, 30, tzinfo=timezone.utc), False),
                                     (datetime(2026, 12, 20, 0, 30, tzinfo=timezone.utc), True)])
def test_today_is_the_utc_date(repo, monkeypatch, utc, ok):
    class FakeDT(datetime):
        @classmethod
        def now(cls, tz=None):
            return utc.astimezone(tz) if tz else utc.replace(tzinfo=None)

    monkeypatch.setattr(g, "datetime", FakeDT)
    assert g._today() == utc.date()
    if ok:
        g.begin("vnc_forecast")
    else:
        with pytest.raises(g.HoldoutLockError, match="must not be opened before"):
            g.begin("vnc_forecast")
    monkeypatch.undo()
    crash()


def test_write_freeze_uses_the_utc_date_too(raw_repo, monkeypatch):
    class FakeDT(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 20, 0, 5, tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(g, "datetime", FakeDT)
    with pytest.raises(g.HoldoutLockError, match="before 2026-12-20"):
        g.write_freeze()


def test_python_files_at_the_repository_root_count_as_code(repo, monkeypatch):
    monkeypatch.setattr(g, "CODE_PATHS", ["pkg", ":(glob)*.py"])
    (repo / "top.py").write_text("x = 1\n")
    with pytest.raises(g.HoldoutLockError, match="code differs.*top.py"):
        g.begin("vnc_forecast", today=OK_DAY)
    git(repo, "add", "top.py")
    git(repo, "commit", "-q", "-m", "top")
    git(repo, "tag", "-f", "-a", "frozen", "-m", "re")
    assert g.code_differences("frozen") == []
    (repo / "top.py").write_text("x = 2\n")
    assert g.code_differences("frozen") == ["top.py"]
    (repo / "pkg" / "sub").mkdir()
    (repo / "pkg" / "sub" / "deep.py").write_text("x = 1\n")
    assert g.code_differences("frozen") == ["pkg/sub/deep.py", "top.py"]  # the pkg path is still recursive


def test_only_the_forecast_consolidated_begin_is_compared_with_the_freeze_time(repo):
    do("vnc_forecast", repo)
    d = g.vn_a_dir() / "openings.jsonl"
    early = datetime.fromisoformat(g.read_freeze()["time_utc"]) - timedelta(hours=1)  # an older record of another VN-A step
    d.write_text(json.dumps({"time_utc": early.isoformat(timespec="seconds"), "event": "begin", "step": "other_step"}) + "\n" + d.read_text())
    g.begin("vnc_statistics", today=OK_DAY)


# ------------------------------------------------------------------ final fixes
def test_freeze_written_twice_is_refused_and_leaves_the_first_one(raw_repo):
    first = g.write_freeze(today=PRE_DAY)
    text = (g.state_dir() / "freeze.json").read_text()
    with pytest.raises(g.HoldoutLockError, match="already exists"):
        g.write_freeze(today=PRE_DAY)
    assert (g.state_dir() / "freeze.json").read_text() == text and g.read_freeze() == first
    assert g.FREEZE_MIRROR.read_text() == text


@pytest.mark.parametrize("key,value", [("seeds", {"bootstrap": 1}), ("tol", 1e-9), ("holdout_start", "2024-02-01"),
                                       ("sigma_star_A", 0.02), ("not_before", "2026-12-21"),
                                       ("etf", {"file": "x.xlsx", "sha256": "0" * 64, "anomaly_abs_logret": 0.07})])
def test_seeds_tol_and_holdout_start_are_covered_by_design_sha256(repo, key, value):
    plan = {**g.load_plan(), "seeds": {"bootstrap": 20261125}, "tol": 1e-12, "holdout_start": "2024-01-01",
            "etf": {"file": "x.xlsx", "sha256": "1" * 64, "anomaly_abs_logret": 0.07}}
    base = g._freeze_id(plan)["design_sha256"]
    assert g._freeze_id({**plan, key: value})["design_sha256"] != base
    # while the amendment fields and key order are not part of the design
    assert g._freeze_id({**plan, "amends": "x", "amend_reason": "y"})["design_sha256"] == base
    assert g._freeze_id(dict(reversed(list(plan.items()))))["design_sha256"] == base


def test_state_dir_refuses_to_create_the_real_state_under_pytest():
    """Outside a sandbox (ROOT is the real repository) a test cannot create .git/vn_c_holdout."""
    assert g.ROOT == g._REAL_ROOT and not (g.ROOT / ".git" / "vn_c_holdout").exists()
    with pytest.raises(g.HoldoutLockError, match="refusing to create the real"):
        g.state_dir(create=True)
    assert not (g.ROOT / ".git" / "vn_c_holdout").exists()


def test_state_dir_can_be_created_inside_a_sandbox(raw_repo):
    assert g.ROOT != g._REAL_ROOT
    d = g.state_dir(create=True)
    assert d.is_dir() and raw_repo in d.parents or d.parent.parent == raw_repo or str(raw_repo) in str(d)


def test_the_isolation_snapshot_hashes_contents_not_names(tmp_path):
    f = tmp_path / "a.csv"
    f.write_text("x")
    before = _tree(tmp_path)
    f.write_text("y")  # same name, same size, other content
    assert _tree(tmp_path) != before and _tree(tmp_path / "missing") is None
