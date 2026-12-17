"""Dynamic Workflow: Parallel BE/FE build (run_workflow) with Fail-Fast JSON schema & approval gate stop."""
from datetime import datetime, timezone
import json
from pathlib import Path
import time


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _workspace_root() -> Path:
    ws = globals().get("WORKSPACES") or ()
    return Path(ws[0]) if ws else Path.cwd()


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
    started_at = _now_utc_iso()
    t0 = time.monotonic()
    targets = wf_args.get("targets") or [
        {"type_name": "backend-engineer", "role": "Backend Builder", "model": "pro", "brief": wf_args.get("backend_brief", "")},
        {"type_name": "ui-designer", "role": "Frontend Builder", "model": "flash", "brief": wf_args.get("frontend_brief", "")},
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
            workspace="inherit",
            model=t.get("model", "flash" if t["type_name"] == "ui-designer" else "pro"),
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
