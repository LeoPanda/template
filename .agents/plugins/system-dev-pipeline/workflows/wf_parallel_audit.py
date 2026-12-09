"""Dynamic Workflow: Parallel QA audit with post-run git diff boundary verification."""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _metrics_helper import get_git_changed_files, now_utc_iso, record_workflow_run, verify_allowed_paths  # noqa: E402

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
    started_at = now_utc_iso()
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
