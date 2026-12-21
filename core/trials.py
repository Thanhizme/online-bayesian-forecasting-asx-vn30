"""Append-only trial log (project rule: record every strategy trial to limit overfitting).

Each method folder keeps its own `trials.jsonl`. Every run of the method's
run.py appends one JSON line with its configuration, the data range, the split
that was scored and a results summary. Never edit or delete lines; add a note
in the method's trials.md instead.
"""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from core import PROJECT_ROOT


def _git_commit() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=10
        )
        return out.stdout.strip() or None
    except Exception:
        return None


def _dirty_code() -> list[str] | None:
    """.py files that differ from HEAD (so `git_commit` alone does not identify the code)."""
    try:
        out = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all", "--", "*.py", "**/*.py"],
            cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=10,
        )
        return [x[3:] for x in out.stdout.splitlines()] if out.returncode == 0 else None
    except Exception:
        return None


def code_state() -> dict:
    """Call at the START of a long run and pass to log_trial: the code may be edited meanwhile."""
    return {"git_commit": _git_commit(), "git_dirty_code": _dirty_code()}


def log_trial(
    log_path: Path, name: str, config: dict, split: str, results: dict, note: str = "", code: dict | None = None
) -> dict:
    rec = {
        "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "trial": name,
        **(code or code_state()),
        "split": split,
        "config": config,
        "results": results,
        "note": note,
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, default=str, ensure_ascii=False) + "\n")
    return rec
