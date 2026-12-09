#!/usr/bin/env python3
"""PreToolUse hook: Block stderr suppression (2>/dev/null) in run_command calls."""
import json
import re
import sys

STDERR_SUPPRESS_PATTERN = re.compile(r"2\s*>\s*/dev/null\b")


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return

    args = payload.get("toolCall", {}).get("args", {})
    cmd = str(args.get("CommandLine") or args.get("command") or "")
    if STDERR_SUPPRESS_PATTERN.search(cmd):
        print(json.dumps({
            "decision": "deny",
            "reason": (
                "[INV-06] 2>/dev/null による標準エラー出力の破棄は禁止されています。"
                "エラー出力を保持したままコマンドを実行してください。"
            ),
        }, ensure_ascii=False))
        return

    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
