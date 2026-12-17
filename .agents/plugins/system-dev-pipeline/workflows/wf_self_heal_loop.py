"""Dynamic Workflow: Bounded self-healing test loop (max 5 iterations per INV-08)."""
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


HEAL_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["pass", "fixed_retry", "blocked_app_bug", "error"]},
        "summary": {"type": "string"},
        "edited_files": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["status", "summary", "edited_files"],
}
FORBIDDEN_QA_PREFIXES = ("backend/", "frontend/", "src/", "src-tauri/")


async def main(wf_args: dict) -> dict:
    started_at = _now_utc_iso()
    t0 = time.monotonic()
    max_iters = min(int(wf_args.get("max_iterations", 5)), 5)
    test_cmd = wf_args.get("test_command", "pytest")
    before_files = set(get_git_changed_files())
    healer = agent(
        prompt=(
            "テスト失敗時は tests/ または環境設定のみを修復すること。"
            "本体コード (backend/, frontend/, src/, src-tauri/) に起因するバグは直接修正せず status='blocked_app_bug' を返却すること。"
        ),
        role="QA Self-Healer",
        type_name="qa-engineer",
        workspace="inherit",
        model=wf_args.get("model", "pro"),
    )
    history = []
    final_status = "MAX_LOOPS_REACHED"
    phase("Self-Heal Loop")
    for idx in range(1, max_iters + 1):
        res = await healer(f"Iteration {idx}/{max_iters}: テスト `{test_cmd}` を実行・検証し、必要ならテスト側のみ修復してください。", HEAL_SCHEMA)
        history.append({"iteration": idx, **res})
        if res.get("status") in ("pass", "blocked_app_bug", "error"):
            final_status = res["status"].upper()
            break
    newly_changed = sorted(set(get_git_changed_files()) - before_files)
    boundary_violations = verify_allowed_paths(newly_changed, forbidden_prefixes=FORBIDDEN_QA_PREFIXES)
    if boundary_violations:
        final_status = "BOUNDARY_VIOLATION"
    record_workflow_run(
        "wf_self_heal_loop",
        started_at,
        time.monotonic() - t0,
        [{"role": "QA Self-Healer", "type_name": "qa-engineer", "status": final_status}],
        final_status,
        {"iterations": len(history), "boundary_violations": boundary_violations},
    )
    return {"status": final_status, "history": history, "boundary_violations": boundary_violations}


if "agent" in globals():
    await main(args if "args" in globals() else {})
