"""tests/test_hooks.py - Agent Plugins 1.1.0 hooks.json & plugin.json verification suite."""
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / ".agents" / "plugins" / "system-dev-pipeline"
HOOKS_DIR = PLUGIN_DIR / "hooks"


def _run_hook(script_name: str, payload: object, cwd: Path | None = None) -> tuple[int, str, str, float]:
    stdin_text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    start = time.monotonic()
    res = subprocess.run(
        [sys.executable, str(HOOKS_DIR / script_name)],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=str(cwd or ROOT),
        timeout=5,
    )
    elapsed = time.monotonic() - start
    return res.returncode, res.stdout.strip(), res.stderr.strip(), elapsed


class TestPluginAndHooks(unittest.TestCase):
    def test_req_f_312_01_plugin_json_official_schema(self):
        """[REQ-F-312-01] plugin.json が公式スキーマ準拠 (SemVer version, displayName, 非公式配列除外) であること"""
        data = json.loads((PLUGIN_DIR / "plugin.json").read_text(encoding="utf-8"))
        assert isinstance(data.get("version"), str) and len(data["version"].split(".")) == 3
        assert isinstance(data.get("displayName"), str) and len(data["displayName"]) > 0
        assert "agents" not in data
        assert "skills" not in data

    def test_req_f_312_01_hooks_json_schema_and_timeout(self):
        """[REQ-F-312-01] [REQ-NF-312-03] hooks.json に4フックが定義され全 timeout <= 5 かつ実体ファイルが存在すること"""
        data = json.loads((PLUGIN_DIR / "hooks.json").read_text(encoding="utf-8"))
        assert set(data.keys()) == {
            "single-writer-guard",
            "scope-elevation-guard",
            "cli-safety-guard",
            "post-edit-harness-guard",
        }
        for hook_name, events in data.items():
            assert "PreToolUse" in events or "PostToolUse" in events, f"Invalid event in {hook_name}"
            for event_entries in events.values():
                for entry in event_entries:
                    for item in entry.get("hooks", []):
                        assert item.get("timeout", 99) <= 5
                        cmd_parts = item.get("command", "").split()
                        assert len(cmd_parts) >= 2
                        script_rel = cmd_parts[-1].lstrip("./")
                        assert (PLUGIN_DIR / script_rel).is_file(), f"Missing {script_rel}"

    def test_req_f_312_01_single_writer_guard_allow_normal_file(self):
        """[REQ-F-312-01] single_writer_guard が通常のソースファイル編集を allow すること"""
        code, out, _, elapsed = _run_hook(
            "single_writer_guard.py",
            {"toolCall": {"args": {"Path": str(ROOT / "src" / "main.py")}}},
        )
        assert code == 0
        assert elapsed < 5.0
        assert json.loads(out).get("decision") == "allow"

    def test_req_f_312_01_single_writer_guard_negative_deny_ledger(self):
        """[REQ-F-312-01] @test_type: negative single_writer_guard が project_state.json / PROJECT_STATE.md 直接編集を deny すること"""
        for target in ("project_state.json", "PROJECT_STATE.md"):
            code, out, _, _ = _run_hook(
                "single_writer_guard.py",
                {"toolCall": {"args": {"Path": str(ROOT / target)}}},
            )
            assert code == 0
            parsed = json.loads(out)
            assert parsed.get("decision") == "deny"
            assert "INV-01" in parsed.get("reason", "")

    def test_req_nf_312_03_scope_guard_allow_when_no_state_file(self):
        """[REQ-NF-312-03] project_state.json 不在環境で scope_elevation_guard が即 allow すること"""
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _, elapsed = _run_hook(
                "scope_elevation_guard.py",
                {"cwd": tmp, "toolCall": {"args": {"Path": str(Path(tmp) / "backend" / "main.py")}}},
            )
            assert code == 0
            assert elapsed < 5.0
            assert json.loads(out).get("decision") == "allow"

    def test_req_nf_312_03_scope_guard_negative_deny_when_sleep_mode(self):
        """[REQ-NF-312-03] @test_type: negative session_mode=SLEEP 環境での backend/ 編集を deny すること"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "project_state.json").write_text(
                json.dumps({"project_metadata": {"session_mode": "SLEEP"}}),
                encoding="utf-8",
            )
            code, out, _, _ = _run_hook(
                "scope_elevation_guard.py",
                {"cwd": tmp, "toolCall": {"args": {"Path": str(tmp_path / "backend" / "app.py")}}},
            )
            assert code == 0
            assert json.loads(out).get("decision") == "deny"

    def test_req_f_312_01_cli_safety_guard_allow_and_negative_deny(self):
        """[REQ-F-312-01] @test_type: negative cli_safety_guard が通常コマンドを allow し 2>/dev/null を deny すること"""
        code_ok, out_ok, _, _ = _run_hook(
            "cli_safety_guard.py",
            {"toolCall": {"args": {"CommandLine": "git status"}}},
        )
        assert code_ok == 0
        assert json.loads(out_ok).get("decision") == "allow"

        code_ng, out_ng, _, _ = _run_hook(
            "cli_safety_guard.py",
            {"toolCall": {"args": {"CommandLine": "ls -la 2>/dev/null"}}},
        )
        assert code_ng == 0
        assert json.loads(out_ng).get("decision") == "deny"

    def test_req_nf_312_03_post_edit_guard_negative_violation_and_bad_json(self):
        """[REQ-NF-312-03] @test_type: negative post_edit_harness_guard が違反検知および不正JSON入力で5秒以内終了すること"""
        with tempfile.TemporaryDirectory() as tmp:
            bad_doc = Path(tmp) / "bad_doc.md"
            bad_doc.write_text("[link](file:///Users/test/a.md)\n", encoding="utf-8")
            code, out, _, elapsed = _run_hook(
                "post_edit_harness_guard.py",
                {"cwd": tmp, "toolCall": {"args": {"Path": str(bad_doc)}}},
                cwd=Path(tmp),
            )
            assert code == 0
            assert elapsed < 5.0
            parsed = json.loads(out)
            assert "overwriteResult" in parsed

        code_bad, out_bad, _, elapsed_bad = _run_hook("post_edit_harness_guard.py", "{invalid-json")
        assert code_bad == 0
        assert elapsed_bad < 5.0
        assert json.loads(out_bad) == {}

    def test_req_f_312_01_cli_safety_guard_cloud_run_all_users_block_and_allow(self):
        """[REQ-F-312-01] @test_type: negative cli_safety_guard が Cloud Run allUsers 付与を deny し、--no-allow-unauthenticated や remove-iam-policy-binding を allow すること"""
        allow_cases = [
            "gcloud run deploy app --region=asia-northeast1 --no-allow-unauthenticated --quiet",
            'gcloud run services remove-iam-policy-binding app --region=asia-northeast1 --member="allUsers" --role="roles/run.invoker" --quiet',
        ]
        for cmd in allow_cases:
            code, out, _, _ = _run_hook("cli_safety_guard.py", {"toolCall": {"args": {"CommandLine": cmd}}})
            assert code == 0
            assert json.loads(out).get("decision") == "allow", f"Expected allow for: {cmd}"

        deny_cases = [
            "gcloud run deploy app --region=asia-northeast1 --allow-unauthenticated --quiet",
            "gcloud beta run deploy app --allow-unauthenticated",
            'gcloud run services add-iam-policy-binding app --region=asia-northeast1 --member="allUsers" --role="roles/run.invoker"',
        ]
        for cmd in deny_cases:
            code, out, _, _ = _run_hook("cli_safety_guard.py", {"toolCall": {"args": {"CommandLine": cmd}}})
            assert code == 0
            parsed = json.loads(out)
            assert parsed.get("decision") == "deny", f"Expected deny for: {cmd}"
            assert "INV-06" in parsed.get("reason", "")

    def test_req_f_312_01_deploy_guide_template_forbids_allow_unauthenticated(self):
        """[REQ-F-312-01] 本番適用作業手順書.md に --allow-unauthenticated が含まれず --no-allow-unauthenticated が含まれること"""
        guide_path = PLUGIN_DIR / "templates" / "本番適用作業手順書.md"
        content = guide_path.read_text(encoding="utf-8")
        assert "--no-allow-unauthenticated" in content
        stripped = content.replace("--no-allow-unauthenticated", "")
        # コマンド例として --allow-unauthenticated が指定されていないこと（禁止注記除く）
        for line in stripped.splitlines():
            if line.lstrip().startswith("#"):
                continue
            assert "--allow-unauthenticated" not in line, f"Unexpected --allow-unauthenticated in: {line}"


if __name__ == "__main__":
    unittest.main()
