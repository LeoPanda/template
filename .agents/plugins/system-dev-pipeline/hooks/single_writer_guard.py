#!/usr/bin/env python3
"""PreToolUse hook: Enforce Single Writer principle on project_state.json and PROJECT_STATE.md."""
import json
import os
import sys

PROTECTED_BASENAMES = {"project_state.json", "PROJECT_STATE.md"}


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return

    args = payload.get("toolCall", {}).get("args", {})
    target = args.get("Path") or args.get("path") or ""
    if os.path.basename(str(target)) in PROTECTED_BASENAMES:
        print(json.dumps({
            "decision": "deny",
            "reason": (
                "[INV-01] Single Writer 違反: project_state.json / PROJECT_STATE.md の直接編集は禁止されています。"
                "必ず state_manager.py 経由で更新してください。"
            ),
        }, ensure_ascii=False))
        return

    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
