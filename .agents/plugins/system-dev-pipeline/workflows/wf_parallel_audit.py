"""Dynamic Workflow: Parallel QA audit with post-run git diff boundary verification."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import time


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _workspace_root() -> Path:
    ws = globals().get("WORKSPACES") or ()
    return Path(ws[0]) if ws else Path.cwd()


def get_git_changed_files() -> list[str]:
    try:
        out = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=str(_workspace_root()),
            text=True,
        )
    except subprocess.SubprocessError:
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


def verify_allowed_paths(changed_paths: list[str], forbidden_prefixes: tuple[str, ...] = ()) -> list[str]:
    violations: list[str] = []
    for raw in changed_paths:
        norm = raw.replace("\\", "/").lstrip("./")
        if forbidden_prefixes and any(norm.startswith(p) for p in forbidden_prefixes):
            violations.append(norm)
    return violations


def record_workflow_run(workflow_name: str, started_at: str, duration_sec: float, agents: list, status: str, extra=None) -> Path:
    out_file = _workspace_root() / "metrics" / "workflow_runs.jsonl"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "schema_version": "1.0.0",
        "workflow_name": workflow_name,
        "started_at": started_at,
        "ended_at": _now_utc_iso(),
        "duration_sec": round(float(duration_sec), 3),
        "agents": agents,
        "status": status,
    }
    if extra:
        record["extra"] = extra
    with out_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return out_file


AUDIT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["ok", "error"]},
        "verdict": {"type": "string"},
        "findings": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["status", "verdict", "findings"],
}
FORBIDDEN_QA_PREFIXES = ("backend/", "frontend/", "src/", "src-tauri/")


async def main(wf_args: dict) -> dict:
    started_at = _now_utc_iso()
    t0 = time.monotonic()
    before_files = set(get_git_changed_files())
    angles = wf_args.get("angles") or [
        {"role": "Hard Gate & RTM Auditor", "brief": wf_args.get("static_brief", "Run harness_guard & traceability check.")},
        {"role": "Semantic & Contract Auditor", "brief": wf_args.get("semantic_brief", "Audit semantic consistency & Golden Fixtures.")},
    ]
    phase("Parallel Audit")
    results = await parallel(
        angles,
        lambda a: agent(
            prompt=(
                f"{a['brief']}\n\n"
                "注意: 本体コード (backend/, frontend/, src/, src-tauri/) を直接編集しないこと。"
                "例外終了せず status='ok'|'error' を含む JSON を finish で返却すること。"
            ),
            schema=AUDIT_SCHEMA,
            role=a["role"],
            type_name="qa-engineer",
            workspace="inherit",
            model=a.get("model", "pro"),
        ),
    )
    after_files = set(get_git_changed_files())
    newly_changed = sorted(after_files - before_files)
    boundary_violations = verify_allowed_paths(newly_changed, forbidden_prefixes=FORBIDDEN_QA_PREFIXES)
    overall = "BOUNDARY_VIOLATION" if boundary_violations else (
        "ERROR" if any(r.get("status") == "error" for r in results) else "OK"
    )
    agent_records = [{"role": a["role"], "type_name": "qa-engineer", "status": r.get("status", "unknown")} for a, r in zip(angles, results)]
    record_workflow_run("wf_parallel_audit", started_at, time.monotonic() - t0, agent_records, overall, {"boundary_violations": boundary_violations})
    return {"status": overall, "results": results, "boundary_violations": boundary_violations}


if "parallel" in globals():
    await main(args if "args" in globals() else {})
