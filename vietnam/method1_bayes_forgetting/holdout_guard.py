"""One-time lock for the VN-A holdout (2024-01-01 onward).

Every holdout step calls `begin(step)` BEFORE any 2024+ price is loaded and `finish(step)` after
its outputs are saved and logged. `begin` refuses unless all of the following hold:

1. today is on/after plan["not_before"];
2. the code this analysis uses and holdout_plan.json equal the frozen tag (no untracked .py there);
3. the frozen files match their SHA-256 hashes and the library versions match the plan;
4. the frozen tag still points to the commit recorded at the first step, and the plan is unchanged
   (a committed amendment is the only exception, see `_check_same_freeze`);
5. the steps it depends on are done and their output files are unchanged;
6. the step has never been done, nor started (a crashed step needs an explicit, logged reason);
7. no other process is inside a holdout step.

Records live in the git common directory, which checkout, stash, clean and linked worktrees do not
touch, and are mirrored to holdout_openings.jsonl. If records are missing but other traces of an
opening exist (the mirror, holdout result files, a holdout line in trials.jsonl), `begin` refuses.
A copy of every output is kept next to the records. This guards against mistakes, not against
someone deliberately bypassing it.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN_PATH = HERE / "holdout_plan.json"
MIRROR = HERE / "holdout_openings.jsonl"
CODE_PATHS = ["core", ":(glob)australia/*.py", ":(glob)vietnam/*.py", "vietnam/method1_bayes_forgetting"]
PACKAGES = ["numpy", "scipy", "pandas", "arch"]
STEPS = {  # step -> steps that must be done first
    "forecast_consolidated": [],
    "forecast_vci": ["forecast_consolidated"],
    "forecast_cafef": ["forecast_consolidated"],
    "statistics": ["forecast_consolidated", "forecast_vci", "forecast_cafef"],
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


def state_dir() -> Path:
    d = Path(_git("rev-parse", "--git-common-dir").strip())
    d = (d if d.is_absolute() else ROOT / d) / "vn_a_holdout"
    d.mkdir(exist_ok=True)
    return d


def environment() -> dict:
    return {"python": platform.python_version(), **{p: importlib.metadata.version(p) for p in PACKAGES}}


def _lines(path: Path) -> list[str]:
    return [x for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.exists() else []


def records() -> list[dict]:
    try:
        return [json.loads(x) for x in _lines(state_dir() / "openings.jsonl")]
    except json.JSONDecodeError as e:
        raise HoldoutLockError("the opening records are damaged: repair by hand and document it in trials.md") from e


def _append(rec: dict) -> None:
    line = json.dumps({"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), **rec}, ensure_ascii=False)
    for path in (state_dir() / "openings.jsonl", MIRROR):
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
            fh.flush()
            os.fsync(fh.fileno())


def _take_process_lock() -> None:
    """Held until finish() or process death (the operating system releases it)."""
    global _lock_handle
    if _lock_handle is not None:
        raise HoldoutLockError("a holdout step is already running in this process")
    fh = (state_dir() / "running.lock").open("a+")
    try:
        if os.name == "nt":
            import msvcrt

            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as e:
        fh.close()
        raise HoldoutLockError("another process is running a holdout step") from e
    _lock_handle = fh


def _release_process_lock() -> None:
    global _lock_handle
    if _lock_handle is not None:
        _lock_handle.close()
        _lock_handle = None


# ------------------------------------------------------------------ checks
def code_differences(tag: str) -> list[str]:
    """Files of this analysis that differ from the frozen tag, plus untracked .py files among them."""
    keep = (".py", ".pyd", ".so", ".dll")
    plan = PLAN_PATH.relative_to(ROOT).as_posix()
    # -z: names are not quoted; a trailing "/" is a nested git repository, whose files git does not list
    changed = _git("diff", "-z", "--name-only", f"{tag}^{{commit}}", "--", *CODE_PATHS).split("\0")
    new = _git("ls-files", "-z", "--others", "--", *CODE_PATHS).split("\0")  # including ignored files
    return sorted({x for x in changed + new if x.lower().endswith(keep) or x == plan or x.endswith("/")})


def data_differences(plan: dict) -> list[str]:
    return [rel for rel, h in plan["data_sha256"].items() if not (ROOT / rel).exists() or sha256(ROOT / rel) != h]


def traces_of_opening() -> list[str]:
    """Evidence of an earlier opening other than the records themselves."""
    out = [p.name for p in (HERE / "results").glob("vn_a_*holdout*")]
    out += ["holdout_openings.jsonl"] if _lines(MIRROR) else []
    for x in _lines(HERE / "trials.jsonl"):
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
    if plan.get("amends") == last["tag_commit"] and str(plan.get("amend_reason", "")).strip() and now["tag"] != last["tag"]:
        return
    raise HoldoutLockError(f"the frozen tag or plan changed after the opening: {last} -> {now}")


def check(step: str, resume_reason: str = "", today: date | None = None) -> dict:
    """All conditions, without recording anything. Returns the plan."""
    if step not in STEPS:
        raise HoldoutLockError(f"unknown step {step!r}")
    plan = load_plan()
    if (today or date.today()) < date.fromisoformat(plan["not_before"]):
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
        shutil.copy2(o, state_dir() / Path(o).name)
    _append({"event": "done", "step": step, "outputs_sha256": out})
    _release_process_lock()
