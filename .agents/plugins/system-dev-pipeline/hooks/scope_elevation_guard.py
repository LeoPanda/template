#!/usr/bin/env python3
"""PreToolUse hook: Scope Guard elevation check (HG-011) with instant allow outside dev projects."""
import json
import sys
from pathlib import Path

SYSTEM_CODE_PREFIXES = ("backend/", "frontend/", "src/", "src-tauri/", "docs/設計書/Current/")


def _resolve_root(payload: dict) -> Path:
    cwd = payload.get("cwd")
    if cwd:
        return Path(cwd)
    ws = payload.get("workspacePaths") or []
    return Path(ws[0]) if ws else Path.cwd()


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return

    root = _resolve_root(payload)
    state_file = root / "project_state.json"
    if not state_file.is_file():
        print(json.dumps({"decision": "allow"}))
        return

    try:
        state = json.loads(state_file.read_text(encoding="utf-8"))
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return

    meta = state.get("project_metadata", {})
    session_mode = meta.get("session_mode", "DEV_PIPELINE")
    current_status = state.get("current_status", "")
    rev_status = state.get("revisions", {}).get("current_revision_status", "IDLE")
    needs_elevation = rev_status == "IDLE" and (
        session_mode != "DEV_PIPELINE" or current_status == "PRODUCTION_ACTIVE"
    )
    if not needs_elevation:
        print(json.dumps({"decision": "allow"}))
        return

    args = payload.get("toolCall", {}).get("args", {})
    raw_target = str(args.get("Path") or args.get("path") or "")
    try:
        rel = Path(raw_target).resolve().relative_to(root.resolve()).as_posix()
    except Exception:
        rel = raw_target.replace("\\", "/")

    if any(rel.startswith(prefix) for prefix in SYSTEM_CODE_PREFIXES):
        print(json.dumps({
            "decision": "deny",
            "reason": (
                f"[HG-011] 非開発モードまたは改訂未起票状態でのシステム領域編集 ({rel}) を遮断しました。"
                "state_manager.py start-revision --id <ID> で改訂パイプラインへ昇格してください。"
            ),
        }, ensure_ascii=False))
        return

    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
