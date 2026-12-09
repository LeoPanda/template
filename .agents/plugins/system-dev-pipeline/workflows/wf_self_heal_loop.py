"""Dynamic Workflow: Bounded self-healing test loop (max 5 iterations per INV-08)."""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _metrics_helper import get_git_changed_files, now_utc_iso, record_workflow_run, verify_allowed_paths  # noqa: E402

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
    started_at = now_utc_iso()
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
