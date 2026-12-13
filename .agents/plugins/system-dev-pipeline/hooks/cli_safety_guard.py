#!/usr/bin/env python3
"""PreToolUse hook: Block stderr suppression (2>/dev/null) and Cloud Run allUsers grants."""
import json
import re
import sys

STDERR_SUPPRESS_PATTERN = re.compile(r"2\s*>\s*/dev/null\b")
GCLOUD_CMD_PATTERN = re.compile(r"\bgcloud\b")
RUN_DEPLOY_PATTERN = re.compile(r"\brun\s+deploy\b")
ALLOW_UNAUTH_PATTERN = re.compile(r"(?<![-\w])--allow-unauthenticated(?![-\w])")
RUN_SUBCMD_PATTERN = re.compile(r"\brun\b")
ADD_IAM_BINDING_PATTERN = re.compile(r"\badd-iam-policy-binding\b")
ALL_USERS_MEMBER_PATTERN = re.compile(r"--member(?:=|\s+)[\"']?allUsers[\"']?")


def _deny(reason: str) -> None:
    print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return

    args = payload.get("toolCall", {}).get("args", {})
    cmd = str(args.get("CommandLine") or args.get("command") or "")
    if STDERR_SUPPRESS_PATTERN.search(cmd):
        _deny(
            "[INV-06] 2>/dev/null による標準エラー出力の破棄は禁止されています。"
            "エラー出力を保持したままコマンドを実行してください。"
        )
        return

    if GCLOUD_CMD_PATTERN.search(cmd):
        if RUN_DEPLOY_PATTERN.search(cmd) and ALLOW_UNAUTH_PATTERN.search(cmd):
            _deny(
                "[INV-06] gcloud run deploy での --allow-unauthenticated 指定は "
                "allUsers (roles/run.invoker) 権限を自動付与するため禁止されています。"
                "--no-allow-unauthenticated --quiet を指定し、IAM/IAP で認可を制御してください。"
            )
            return
        if (
            RUN_SUBCMD_PATTERN.search(cmd)
            and ADD_IAM_BINDING_PATTERN.search(cmd)
            and ALL_USERS_MEMBER_PATTERN.search(cmd)
        ):
            _deny(
                "[INV-06] Cloud Run サービスへの allUsers 権限付与 (add-iam-policy-binding) は禁止されています。"
                "IAP または許可された Principal 単位で認可を設定してください。"
            )
            return

    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
