"""Khóa một lần cho holdout VN-C (2024-01-01 .. 2026-11-20). Bản sao điều chỉnh của
vietnam/method1_bayes_forgetting/holdout_guard.py (không import, không sửa bản gốc); xem HOLDOUT_PLAN.md (§6 thắng §0-§5).

Mỗi bước gọi `begin(step)` TRƯỚC khi nạp bất kỳ giá 2024+ nào và `finish(step, outputs)` sau khi đã lưu và ghi log.
`begin` từ chối nếu không đủ mọi điều kiện sau:

1. hôm nay >= plan["not_before"];
2. code của phân tích (CODE_PATHS, gồm *.py ở gốc repo, holdout/, HOLDOUT_PLAN.md, tests/test_vn_c_holdout_*.py) và holdout_plan.json
   bằng tag đóng băng, không có .py chưa theo dõi;
3. mã băm file dữ liệu khớp và phiên bản thư viện (kể cả numba) khớp kế hoạch;
4. freeze.json (ghi trước not_before, trước bản ghi `begin` của VN-A `forecast_consolidated`) còn khớp: tag trỏ đúng commit
   đã ghi, kế hoạch không đổi, giờ ghi < not_before (UTC) và < giờ `begin` của VN-A; bản sao file dev (FREEZE_COPIES) đúng mã băm;
5. VN-A `forecast_consolidated` đã `done` và VN-A chưa có bản ghi của bước nào khác (với `vnc_forecast`), file đầu ra của nó (vn_a_holdout/openings.jsonl) không đổi, và
   vn_a_holdout/running.lock không bị giữ (khóa VN-C không bao giờ ghi vào thư mục của VN-A);
6. bước phụ thuộc đã xong và đầu ra không đổi; bước chưa từng xong, và chưa từng bắt đầu trừ khi có lý do (resume_reason);
7. tag chỉ được đổi theo `amends` có lý do (không đổi ngày, mã băm, sigma*, thiết lập);
8. không có tiến trình nào khác đang trong một bước holdout.

Bản ghi nằm ở <git-common-dir>/vn_c_holdout/ (checkout, stash, clean, worktree không chạm tới) và được sao sang
holdout_openings.jsonl. Nếu bản ghi mất mà còn dấu vết (bản sao, file kết quả holdout, dòng holdout trong trials.jsonl) thì
`begin` từ chối. Khóa chống nhầm lẫn, không chống người cố tình vượt qua.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_REAL_ROOT = ROOT  # never changed by sandbox()
PLAN_PATH = HERE / "holdout_plan.json"
MIRROR = HERE / "holdout_openings.jsonl"
FREEZE_MIRROR = HERE / "freeze.json"
RESULTS = HERE / "results"
TRIALS = HERE.parent / "trials.jsonl"
CODE_PATHS = ["core", ":(glob)*.py", ":(glob)vietnam/*.py", "vietnam/method2_bocpd_vs_jump", ":(glob)tests/test_vn_c_holdout_*.py"]
DOC_NAMES = ("HOLDOUT_PLAN.md", "PLAN.md", "PLAN.sha256")  # non-.py files that count as code of the analysis
PACKAGES = ["numpy", "scipy", "pandas", "arch", "numba"]
STATE = "vn_c_holdout"
VN_A_STATE = "vn_a_holdout"
VN_A_STEP = "forecast_consolidated"
VN_A_FORECASTS = "vietnam/method1_bayes_forgetting/results/vn_a_forecasts_holdout_daily.csv"
# dev result files that are copied into the state directory at freeze time (hash checked) and read from there afterwards,
# so that a later rerun of the dev scripts cannot block (or silently change) the holdout
FREEZE_COPIES = ("vietnam/method2_bocpd_vs_jump/results/forecasts_daily.csv", "vietnam/method2_bocpd_vs_jump/results/signals_daily.csv",
                 "vietnam/method2_bocpd_vs_jump/results/diagnostics.json")
STEPS = {  # step -> steps that must be done first
    "vnc_forecast": [],
    "vnc_statistics": ["vnc_forecast"],
}
_lock_handle = None


class HoldoutLockError(RuntimeError):
    pass


# ------------------------------------------------------------------ small helpers
def load_plan() -> dict:
    return json.loads(PLAN_PATH.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _git(*args: str) -> str:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30)
    if out.returncode != 0:
        raise HoldoutLockError(f"git {' '.join(args)} failed: {out.stderr.strip()}")
    return out.stdout


def _common_dir() -> Path:
    d = Path(_git("rev-parse", "--git-common-dir").strip())
    return d if d.is_absolute() else ROOT / d


def state_dir(create: bool = False) -> Path:
    d = _common_dir() / STATE
    if create:
        if "pytest" in sys.modules and ROOT == _REAL_ROOT:  # a test that forgot the sandbox must not create the real lock state
            raise HoldoutLockError("refusing to create the real .git/vn_c_holdout under pytest: run inside guard.sandbox")
        d.mkdir(exist_ok=True)
    return d


def vn_a_dir() -> Path:
    """Read only. Never created, never written by this module."""
    return _common_dir() / VN_A_STATE


def environment() -> dict:
    return {"python": platform.python_version(), **{p: importlib.metadata.version(p) for p in PACKAGES}}


def _lines(path: Path) -> list[str]:
    return [x for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.exists() else []


def records() -> list[dict]:
    try:
        return [json.loads(x) for x in _lines(state_dir() / "openings.jsonl")]
    except json.JSONDecodeError as e:
        raise HoldoutLockError("the opening records are damaged: repair by hand and document it in trials.md") from e


def vn_a_records() -> list[dict]:
    try:
        return [json.loads(x) for x in _lines(vn_a_dir() / "openings.jsonl")]
    except json.JSONDecodeError as e:
        raise HoldoutLockError("the VN-A opening records are damaged") from e


def _today() -> date:
    """The date that the not_before rule uses: UTC, everywhere (the records and freeze.json are UTC too)."""
    return datetime.now(timezone.utc).date()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _append(rec: dict) -> None:
    line = json.dumps({"time_utc": _now(), **rec}, ensure_ascii=False)
    state_dir(create=True)
    for path in (state_dir() / "openings.jsonl", MIRROR):
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
            fh.flush()
            os.fsync(fh.fileno())


def _lock_file(fh) -> None:
    if os.name == "nt":
        import msvcrt

        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)


def _unlock_file(fh) -> None:
    if os.name == "nt":
        import msvcrt

        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(fh, fcntl.LOCK_UN)


def _take_process_lock() -> None:
    """Held until finish() or process death (the operating system releases it)."""
    global _lock_handle
    if _lock_handle is not None:
        raise HoldoutLockError("a holdout step is already running in this process")
    fh = (state_dir(create=True) / "running.lock").open("a+")
    try:
        _lock_file(fh)
    except OSError as e:
        fh.close()
        raise HoldoutLockError("another process is running a holdout step") from e
    _lock_handle = fh


def _release_process_lock() -> None:
    global _lock_handle
    if _lock_handle is not None:
        _lock_handle.close()
        _lock_handle = None


def vn_a_lock_held() -> bool:
    """True if another process holds VN-A's running.lock. Only opens an existing file; takes and drops the lock at once."""
    p = vn_a_dir() / "running.lock"
    if not p.exists():
        return False
    with p.open("a+") as fh:
        try:
            _lock_file(fh)
        except OSError:
            return True
        _unlock_file(fh)
    return False


# ------------------------------------------------------------------ checks
def _plan_rel() -> str:
    return PLAN_PATH.relative_to(ROOT).as_posix()


def code_differences(tag: str) -> list[str]:
    """Files of this analysis that differ from the frozen tag, plus untracked .py files among them."""
    keep = (".py", ".pyd", ".so", ".dll")
    # -z: names are not quoted; a trailing "/" is a nested git repository, whose files git does not list
    changed = _git("diff", "-z", "--name-only", f"{tag}^{{commit}}", "--", *CODE_PATHS).split("\0")
    new = _git("ls-files", "-z", "--others", "--", *CODE_PATHS).split("\0")  # including ignored files
    return sorted({x for x in changed + new if x.lower().endswith(keep) or x == _plan_rel() or x.endswith("/")
                   or Path(x).name in DOC_NAMES})


def copies_dir() -> Path:
    return state_dir() / "dev_results"


def frozen_path(rel: str) -> Path:
    """Where a pinned file is read: for FREEZE_COPIES, once freeze.json exists, the copy kept next to the records."""
    if rel in FREEZE_COPIES and read_freeze() is not None:
        return copies_dir() / Path(rel).name
    return ROOT / rel


def dev_result_copy(name: str) -> Path | None:
    """The frozen copy of a dev result file (by file name), or None before the freeze or if the plan does not pin it."""
    rel = next((r for r in FREEZE_COPIES if Path(r).name == name), None)
    if rel is None or read_freeze() is None:
        return None
    p = copies_dir() / name
    return p if rel in load_plan()["data_sha256"] else None


def data_differences(plan: dict) -> list[str]:
    return [rel for rel, h in plan["data_sha256"].items() if not frozen_path(rel).exists() or sha256(frozen_path(rel)) != h]


def traces_of_opening() -> list[str]:
    """Evidence of an earlier opening other than the records themselves."""
    out = [p.name for p in RESULTS.glob("vnc_*holdout*")] if RESULTS.exists() else []
    out += ["holdout_openings.jsonl"] if _lines(MIRROR) else []
    for x in _lines(TRIALS):
        if json.loads(x).get("split") == "holdout":
            out.append("trials.jsonl")
            break
    return out


def _freeze_id(plan: dict) -> dict:
    """`design_sha256` covers everything in the plan that an amendment may not change. It hashes the
    parsed content, so line endings do not matter (code_differences compares the plan with the tag)."""
    design = {k: v for k, v in plan.items() if k not in ("frozen_tag", "amends", "amend_reason")}
    return {"tag": plan["frozen_tag"], "tag_commit": _git("rev-parse", f"{plan['frozen_tag']}^{{commit}}").strip(),
            "design_sha256": hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()}


def _check_same_freeze(plan: dict, recs: list[dict]) -> None:
    """All steps must use one freeze. A crash fix may move to a new tag only if the new plan names the
    commit it amends and why; dates, data hashes, sigma* and versions in the plan may never change."""
    begun = [r for r in recs if r["event"] == "begin"]
    if not begun:
        return
    last, now = {k: begun[-1][k] for k in ("tag", "tag_commit", "design_sha256")}, _freeze_id(plan)
    if now == last:
        return
    if now["design_sha256"] != last["design_sha256"]:
        raise HoldoutLockError("the frozen plan (dates, data hashes, sigma*, versions) changed after the opening")
    if _amendment_accepted(plan, begun):
        return
    raise HoldoutLockError(f"the frozen tag or plan changed after the opening: {last} -> {now}")


def _parse_time(s: str) -> datetime:
    return datetime.fromisoformat(s)


def read_freeze() -> dict | None:
    p = state_dir() / "freeze.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _freeze_body(plan: dict) -> dict:
    ident = _freeze_id(plan)
    return {"tag": ident["tag"], "tag_commit": ident["tag_commit"], "design_sha256": ident["design_sha256"],
            "holdout_plan_md_sha256": sha256(PLAN_PATH.parent / "HOLDOUT_PLAN.md"),
            "holdout_plan_json_sha256": sha256(PLAN_PATH), "time_utc": _now()}


def write_freeze(today: date | None = None) -> dict:
    """Write freeze.json: proof that the design was fixed before VN-A was opened. Refused on/after not_before, if a
    freeze exists, if VN-A has begun any step, or if code, data or libraries differ from the tag and the plan."""
    plan = load_plan()
    if (today or _today()) >= date.fromisoformat(plan["not_before"]):
        raise HoldoutLockError(f"the freeze must be written before {plan['not_before']}")
    if read_freeze() is not None:
        raise HoldoutLockError("freeze.json already exists")
    if any(r["event"] == "begin" for r in vn_a_records()):
        raise HoldoutLockError("VN-A has already begun a holdout step: too late to freeze VN-C")
    diff = code_differences(plan["frozen_tag"])
    if diff:
        raise HoldoutLockError(f"code differs from tag {plan['frozen_tag']}: {diff}")
    bad = data_differences(plan)
    if bad:
        raise HoldoutLockError(f"files differ from the frozen hashes: {bad}")
    if environment() != plan["environment"]:
        raise HoldoutLockError(f"library versions differ from the plan: {environment()} vs {plan['environment']}")
    state_dir(create=True)
    copies = [rel for rel in FREEZE_COPIES if rel in plan["data_sha256"]]
    if copies:
        copies_dir().mkdir(exist_ok=True)
        for rel in copies:  # source already hash-checked above; the copy is checked again
            shutil.copy2(ROOT / rel, copies_dir() / Path(rel).name)
            if sha256(copies_dir() / Path(rel).name) != plan["data_sha256"][rel]:
                raise HoldoutLockError(f"copy of {rel} differs from the frozen hash")
    body = _freeze_body(plan)
    for p in (state_dir() / "freeze.json", FREEZE_MIRROR):
        with p.open("w", encoding="utf-8") as fh:
            fh.write(json.dumps(body, indent=2, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    return body


def _amendment_accepted(plan: dict, begun: list[dict]) -> bool:
    """A plan that amends the commit of the latest `begin` record, with a reason, under a new tag name."""
    return bool(begun) and plan.get("amends") == begun[-1]["tag_commit"] and bool(str(plan.get("amend_reason", "")).strip())         and plan["frozen_tag"] != begun[-1]["tag"]


def _check_freeze(plan: dict, recs: list[dict], vna: list[dict]) -> None:
    fr = read_freeze()
    if fr is None:
        raise HoldoutLockError("freeze.json is missing: it must be written before not_before (--write-freeze)")
    if _parse_time(fr["time_utc"]) >= datetime.combine(date.fromisoformat(plan["not_before"]), datetime.min.time(), tzinfo=timezone.utc):
        raise HoldoutLockError(f"freeze time {fr['time_utc']} is not before not_before {plan['not_before']} (UTC)")
    begun = [r for r in recs if r["event"] == "begin"]
    now = _freeze_id(plan)
    first_commit = begun[0]["tag_commit"] if begun else now["tag_commit"]  # later tags are chained by _check_same_freeze
    if fr["tag_commit"] != first_commit:
        raise HoldoutLockError(f"tag {plan['frozen_tag']} points to a different commit than the one frozen: "
                               f"{first_commit} vs {fr['tag_commit']}")
    if fr["design_sha256"] != now["design_sha256"]:
        raise HoldoutLockError("the plan differs from the frozen plan (design_sha256)")
    if fr["holdout_plan_md_sha256"] != sha256(PLAN_PATH.parent / "HOLDOUT_PLAN.md"):
        raise HoldoutLockError("HOLDOUT_PLAN.md differs from the frozen one")
    if not _amendment_accepted(plan, begun) and fr["holdout_plan_json_sha256"] != sha256(PLAN_PATH):
        raise HoldoutLockError("holdout_plan.json differs from the frozen file")
    times = [_parse_time(r["time_utc"]) for r in vna if r["event"] == "begin" and r["step"] == VN_A_STEP]
    if not times:
        raise HoldoutLockError(f"VN-A {VN_A_STEP} has no begin record: freeze cannot be shown to precede it")
    if _parse_time(fr["time_utc"]) >= min(times):
        raise HoldoutLockError(f"freeze time {fr['time_utc']} is not before VN-A's begin of {VN_A_STEP} ({min(times).isoformat()})")


def vn_a_done(vna: list[dict] | None = None) -> dict:
    """The `done` record of VN-A's forecast_consolidated with its outputs verified (raises otherwise)."""
    vna = vn_a_records() if vna is None else vna
    done = [r for r in vna if r["event"] == "done" and r["step"] == VN_A_STEP]
    if not done:
        raise HoldoutLockError(f"VN-A {VN_A_STEP} is not done: VN-C may not open before it")
    outs = done[-1]["outputs_sha256"]
    if VN_A_FORECASTS not in outs:
        raise HoldoutLockError(f"VN-A done record lacks {VN_A_FORECASTS}")
    for rel, h in outs.items():
        if not (ROOT / rel).exists() or sha256(ROOT / rel) != h:
            raise HoldoutLockError(f"output of VN-A {VN_A_STEP} is missing or changed: {rel}")
    return done[-1]


def _trial_end_logged(step: str) -> bool:
    name = f"vnc_holdout_{step.removeprefix('vnc_')}:end"
    return any(json.loads(x).get("trial") == name for x in _lines(TRIALS))


def check(step: str, resume_reason: str = "", today: date | None = None) -> dict:
    """All conditions, without recording anything. Returns the plan."""
    if step not in STEPS:
        raise HoldoutLockError(f"unknown step {step!r}")
    plan = load_plan()
    if (today or _today()) < date.fromisoformat(plan["not_before"]):
        raise HoldoutLockError(f"holdout must not be opened before {plan['not_before']}")
    diff = code_differences(plan["frozen_tag"])
    if diff:
        raise HoldoutLockError(f"code differs from tag {plan['frozen_tag']}: {diff}")
    bad = data_differences(plan)
    if bad:
        raise HoldoutLockError(f"files differ from the frozen hashes: {bad}")
    env = environment()
    if env != plan["environment"]:
        raise HoldoutLockError(f"library versions differ from the plan: {env} vs {plan['environment']}")
    recs = records()
    if not recs and traces_of_opening():
        raise HoldoutLockError(f"no opening record, but traces of an opening exist: {traces_of_opening()}")
    vna = vn_a_records()
    _check_freeze(plan, recs, vna)
    vn_a_done(vna)
    if step == "vnc_forecast":  # VN-A order: VN-C runs before any other VN-A step
        other = sorted({str(r.get("step")) for r in vna if r.get("step") != VN_A_STEP})
        if other:
            raise HoldoutLockError(f"VN-A has records for other steps {other}: vnc_forecast must run before them")
    if vn_a_lock_held():
        raise HoldoutLockError("VN-A's running.lock is held: a VN-A holdout step is running")
    _check_same_freeze(plan, recs)
    done = {r["step"]: r for r in recs if r["event"] == "done"}
    started = {r["step"] for r in recs if r["event"] == "begin"}
    if step in done:
        raise HoldoutLockError(f"{step} was already done on {done[step]['time_utc']}; it cannot be repeated")
    for dep in STEPS[step]:
        if dep not in done:
            raise HoldoutLockError(f"{step} needs {dep} first")
        for rel, h in done[dep]["outputs_sha256"].items():
            if not (ROOT / rel).exists() or sha256(ROOT / rel) != h:
                raise HoldoutLockError(f"output of {dep} is missing or changed: {rel} (copy kept in {state_dir()})")
    if step in started and _trial_end_logged(step):
        raise HoldoutLockError(f"the end of {step} is already in trials.jsonl: results were produced; it cannot be resumed")
    if step in started and not resume_reason.strip():
        raise HoldoutLockError(f"{step} was started before and did not finish; give a reason to restart it")
    if step not in started and resume_reason.strip():
        raise HoldoutLockError(f"{step} was never started: no restart reason expected")
    return plan


def begin(step: str, resume_reason: str = "", today: date | None = None) -> dict:
    """Check everything, take the process lock, write the opening record, return the plan."""
    _take_process_lock()
    try:
        plan = check(step, resume_reason, today)
        _append({"event": "begin", "step": step, **_freeze_id(plan), "head": _git("rev-parse", "HEAD").strip(),
                 "environment": environment(), "resume_reason": resume_reason})
    except BaseException:
        _release_process_lock()
        raise
    return plan


def finish(step: str, outputs: list[Path]) -> None:
    recs = records()
    if step not in {r["step"] for r in recs if r["event"] == "begin"}:
        raise HoldoutLockError(f"{step} was never begun")
    if step in {r["step"] for r in recs if r["event"] == "done"}:
        raise HoldoutLockError(f"{step} is already done")
    out = {Path(o).resolve().relative_to(ROOT.resolve()).as_posix(): sha256(o) for o in outputs}
    for o in outputs:
        shutil.copy2(o, state_dir(create=True) / Path(o).name)
    _append({"event": "done", "step": step, "outputs_sha256": out})
    _release_process_lock()


@contextmanager
def sandbox(root: Path, plan_path: Path, code_paths: list[str], mirror: Path, results: Path, trials: Path):
    """Point the module at a throw-away repository (tests and the synthetic preflight). Restores everything on exit."""
    global ROOT, PLAN_PATH, CODE_PATHS, MIRROR, FREEZE_MIRROR, RESULTS, TRIALS, HERE
    old = (ROOT, PLAN_PATH, CODE_PATHS, MIRROR, FREEZE_MIRROR, RESULTS, TRIALS, HERE)
    ROOT, PLAN_PATH, CODE_PATHS, MIRROR, RESULTS, TRIALS = root, plan_path, code_paths, mirror, results, trials
    HERE = plan_path.parent
    FREEZE_MIRROR = mirror.parent / "freeze.json"
    try:
        yield
    finally:
        _release_process_lock()
        ROOT, PLAN_PATH, CODE_PATHS, MIRROR, FREEZE_MIRROR, RESULTS, TRIALS, HERE = old
