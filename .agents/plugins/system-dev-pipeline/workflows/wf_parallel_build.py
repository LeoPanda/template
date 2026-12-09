"""Dynamic Workflow: Parallel BE/FE build (run_workflow) with Fail-Fast JSON schema & approval gate stop."""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _metrics_helper import now_utc_iso, record_workflow_run  # noqa: E402

WORKER_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["ok", "error"]},
        "role": {"type": "string"},
        "changed_files": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
        "error_detail": {"type": "string"},
    },
    "required": ["status", "role", "changed_files", "summary"],
}


async def main(wf_args: dict) -> dict:
    started_at = now_utc_iso()
    t0 = time.monotonic()
    targets = wf_args.get("targets") or [
        {"type_name": "backend-engineer", "role": "Backend Builder", "brief": wf_args.get("backend_brief", "")},
        {"type_name": "ui-designer", "role": "Frontend Builder", "brief": wf_args.get("frontend_brief", "")},
    ]
    tasks = [t for t in targets if t.get("brief")]
    phase("Parallel Build (BE/FE)")
    results = await parallel(
        tasks,
        lambda t: agent(
            prompt=(
                f"{t['brief']}\n\n"
                "例外で終了せず、失敗時も必ず status='error' と error_detail を含む JSON を finish で返却すること。"
            ),
            schema=WORKER_SCHEMA,
            role=t.get("role", t["type_name"]),
            type_name=t["type_name"],
            workspace="share",
        ),
    )
    overall = "ERROR" if any(r.get("status") == "error" for r in results) else "OK"
    agent_records = [
        {"role": t.get("role", t["type_name"]), "type_name": t["type_name"], "status": r.get("status", "unknown")}
        for t, r in zip(tasks, results)
    ]
    record_workflow_run("wf_parallel_build", started_at, time.monotonic() - t0, agent_records, overall)
    log(f"wf_parallel_build completed with status={overall}; awaiting conductor merge & approval gate.")
    return {"status": overall, "results": results, "awaiting_conductor_gate": True}


if "parallel" in globals():
    await main(args if "args" in globals() else {})
