"""Run provenance for VN-C: a 'start' record (PLAN hash verified, SHA-256 of every method .py file) is appended to
trials.jsonl BEFORE any work; an 'end' record with the results is appended BEFORE anything is printed."""

from __future__ import annotations

import hashlib
from pathlib import Path

from core import trials

HERE = Path(__file__).resolve().parent
TRIAL_LOG = HERE / "trials.jsonl"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def verify_plan(folder: Path = HERE) -> str:
    """PLAN.md must hash to the value in PLAN.sha256 ('<hex> *PLAN.md'); returns the hash, raises otherwise."""
    expected = (folder / "PLAN.sha256").read_text(encoding="utf-8").split()[0].lower()
    got = sha256_file(folder / "PLAN.md")
    if got != expected:
        raise RuntimeError(f"PLAN.md changed: {got} != {expected}")
    return got


def input_hashes(paths: dict[str, Path]) -> dict[str, str]:
    """SHA-256 of the input files a script is about to read (recorded in the start record, so the exact inputs of a run
    can be identified later)."""
    return {name: sha256_file(p) for name, p in paths.items()}


def code_hashes(folder: Path = HERE) -> dict[str, str]:
    return {p.name: sha256_file(p) for p in sorted(folder.glob("*.py"))}


def start(trial: str, reason: str, config: dict | None = None, log_path: Path | None = None, folder: Path = HERE) -> dict:
    """Verify PLAN, hash the code, append '<trial>:start'. Returns the code state to pass to `end`."""
    plan = verify_plan(folder)
    code = trials.code_state()
    trials.log_trial(log_path or TRIAL_LOG, f"{trial}:start", {"reason": reason, "plan_sha256": plan,
                     "plan_verified": True, "py_sha256": code_hashes(folder), **(config or {})},
                     "start of run (no results yet)", {}, note=reason, code=code)
    return code


def end(trial: str, reason: str, config: dict, split: str, results: dict, code: dict, note: str = "",
        log_path: Path | None = None) -> dict:
    return trials.log_trial(log_path or TRIAL_LOG, f"{trial}:end", {"reason": reason, **config}, split, results,
                            note=f"{reason}. {note}".strip(), code=code)
