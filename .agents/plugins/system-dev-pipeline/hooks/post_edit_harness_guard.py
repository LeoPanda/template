#!/usr/bin/env python3
"""PostToolUse hook: Run single-file harness_guard.py check after edit_file/write_file."""
import json
import subprocess
import sys
from pathlib import Path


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
        print("{}")
        return

    if payload.get("error"):
        print("{}")
        return

    root = _resolve_root(payload)
    args = payload.get("toolCall", {}).get("args", {})
    raw_target = str(args.get("Path") or args.get("path") or "")
    if not raw_target:
        print("{}")
        return

    target_path = Path(raw_target)
    if not target_path.is_absolute():
        target_path = root / target_path
    if not target_path.is_file():
        print("{}")
        return

    guard_script = Path(__file__).resolve().parent.parent / "scripts" / "harness_guard.py"
    if not guard_script.is_file():
        print("{}")
        return

    try:
        proc = subprocess.run(
            [sys.executable, str(guard_script), "--file", str(target_path), "--quiet"],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=4,
        )
    except Exception:
        print("{}")
        return

    if proc.returncode != 0:
        msg = (proc.stderr or proc.stdout or "Harness Guard BLOCK violation detected.").strip()
        print(json.dumps({
            "overwriteResult": f"[HARNESS GUARD BLOCK]\n{msg}\n上記違反を直ちに修正してください。"
        }, ensure_ascii=False))
        return

    print("{}")


if __name__ == "__main__":
    main()
