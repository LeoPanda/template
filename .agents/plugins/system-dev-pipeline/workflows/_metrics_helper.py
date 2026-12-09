#!/usr/bin/env python3
"""Helper utilities for Dynamic Workflows: metrics recording and post-run path boundary verification."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from typing import Any, Optional


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_git_changed_files(cwd: Optional[Path] = None) -> list[str]:
    """Return paths modified or untracked in the working tree for post-run boundary checks."""
    work_dir = str(cwd) if cwd else None
    try:
        out = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=work_dir,
            text=True,
        )
    except Exception:
        return []
    paths: list[str] = []
    for line in out.splitlines():
        if len(line) >= 4:
            p = line[3:].strip().strip('"')
            if " -> " in p:
                p = p.split(" -> ", 1)[1].strip('"')
            if p:
                paths.append(p.replace("\\", "/"))
    return paths


def verify_allowed_paths(
    changed_paths: list[str],
    allowed_prefixes: tuple[str, ...] = (),
    forbidden_prefixes: tuple[str, ...] = (),
) -> list[str]:
    """Return list of paths violating role edit boundaries."""
    violations: list[str] = []
    for raw in changed_paths:
        norm = raw.replace("\\", "/").lstrip("./")
        if forbidden_prefixes and any(norm.startswith(p) for p in forbidden_prefixes):
            violations.append(norm)
            continue
        if allowed_prefixes and not any(norm.startswith(p) for p in allowed_prefixes):
            violations.append(norm)
    return violations


def record_workflow_run(
    workflow_name: str,
    started_at: str,
    duration_sec: float,
    agents: list[dict[str, Any]],
    status: str,
    extra: Optional[dict[str, Any]] = None,
    root: Optional[Path] = None,
) -> Path:
    """Append a workflow execution summary record to metrics/workflow_runs.jsonl."""
    base = Path(root) if root else Path.cwd()
    out_file = base / "metrics" / "workflow_runs.jsonl"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    record: dict[str, Any] = {
        "schema_version": "1.0.0",
        "workflow_name": workflow_name,
        "started_at": started_at,
        "ended_at": now_utc_iso(),
        "duration_sec": round(float(duration_sec), 3),
        "agents": agents,
        "status": status,
    }
    if extra:
        record["extra"] = extra
    with out_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return out_file
