"""tests/test_v312_state_and_reconciler.py - Reconciler, Byte-Budget, State Split & Skeleton Sync tests."""
import filecmp
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / ".agents" / "plugins" / "system-dev-pipeline"
SCRIPTS_DIR = PLUGIN_DIR / "scripts"
SKELETON_SCRIPTS_DIR = PLUGIN_DIR / "skeletons" / "common" / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from reconciler_core import KnowledgeHubReconciler  # noqa: E402
from state_core import ensure_state_compat  # noqa: E402


class TestStateAndReconciler(unittest.TestCase):
    def test_req_f_312_05_reconciler_autodiscovery_sync(self):
        """[REQ-F-312-05] AGY_RULES_DIR 設定時に KnowledgeHubReconciler が自動探索先へ LOCAL_FEEDBACK_RULES.md を同期すること"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            hub_dir = tmp_path / "hub"
            rules_dir = tmp_path / "agy_rules"
            old_env = os.environ.get("AGY_RULES_DIR")
            os.environ["AGY_RULES_DIR"] = str(rules_dir)
            try:
                rec = KnowledgeHubReconciler(
                    hub_dir,
                    PLUGIN_DIR / "PIPELINE_MANIFEST.json",
                    PLUGIN_DIR / "rules" / "AGENTS.md",
                    PLUGIN_DIR,
                )
                rec.init_hub()
                rec.rebuild_overlay()
                overlay_file = hub_dir / "overlay" / "LOCAL_FEEDBACK_RULES.md"
                auto_file = rules_dir / "LOCAL_FEEDBACK_RULES.md"
                assert overlay_file.is_file()
                assert auto_file.is_file()
                assert overlay_file.read_text(encoding="utf-8") == auto_file.read_text(encoding="utf-8")
            finally:
                if old_env is None:
                    os.environ.pop("AGY_RULES_DIR", None)
                else:
                    os.environ["AGY_RULES_DIR"] = old_env

    def test_req_nf_312_01_reconciler_byte_budget_warn_and_negative_block(self):
        """[REQ-NF-312-01] @test_type: negative 日本語マルチバイトを含むルールで 20,000B WARN / 23,500B BLOCK が発火すること"""
        import io
        from contextlib import redirect_stderr
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            rules_dir = tmp_path / "agy_rules"
            old_env = os.environ.get("AGY_RULES_DIR")
            os.environ["AGY_RULES_DIR"] = str(rules_dir)
            try:
                rec = KnowledgeHubReconciler(
                    tmp_path / "hub",
                    PLUGIN_DIR / "PIPELINE_MANIFEST.json",
                    PLUGIN_DIR / "rules" / "AGENTS.md",
                    PLUGIN_DIR,
                )
                rec.init_hub()
                rec.overlay_rules_path.write_text("あ" * 7000, encoding="utf-8")  # 21,000 bytes
                buf = io.StringIO()
                with redirect_stderr(buf):
                    rec.audit_budget()
                assert "Byte Budget WARN" in buf.getvalue()

                rec.overlay_rules_path.write_text("あ" * 8000, encoding="utf-8")  # 24,000 bytes
                blocked = False
                try:
                    rec.audit_budget()
                except SystemExit as exc:
                    blocked = exc.code == 1
                assert blocked
            finally:
                if old_env is None:
                    os.environ.pop("AGY_RULES_DIR", None)
                else:
                    os.environ["AGY_RULES_DIR"] = old_env

    def test_req_nf_312_01_harness_guard_negative_rule_byte_block(self):
        """[REQ-NF-312-01] @test_type: negative harness_guard --file --quiet が 23,500B 超ルールを HG-012 で BLOCK すること"""
        with tempfile.TemporaryDirectory() as tmp:
            rules_sub = Path(tmp) / ".agents" / "rules"
            rules_sub.mkdir(parents=True)
            big_rule = rules_sub / "oversize.md"
            big_rule.write_text("あ" * 8000, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "harness_guard.py"), "--file", str(big_rule), "--quiet"],
                capture_output=True,
                text=True,
                cwd=tmp,
                timeout=5,
            )
            assert res.returncode == 1
            assert "HG-012" in (res.stdout + res.stderr)

    def test_req_nf_312_02_self_check_and_400_line_limit(self):
        """[REQ-NF-312-02] harness_guard --all --self-check が PASS し、全対象 .py が 400行以下であること"""
        res = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "harness_guard.py"), "--all", "--self-check"],
            capture_output=True,
            text=True,
            cwd=str(ROOT),
            timeout=10,
        )
        assert res.returncode == 0
        for py_dir in (SCRIPTS_DIR, PLUGIN_DIR / "hooks", PLUGIN_DIR / "workflows"):
            for py_file in py_dir.glob("*.py"):
                line_count = len(py_file.read_text(encoding="utf-8").splitlines())
                assert line_count <= 400, f"{py_file.name} has {line_count} lines > 400"

    def test_req_nf_312_04_state_compat_v311_and_skeleton_sync(self):
        """[REQ-NF-312-04] v3.1.1 形式 project_state.json の後方互換補完、re-export、および skeletons 同期が完全一致すること"""
        legacy_state = {
            "schema_version": "3.0.0",
            "project_metadata": {"project_name": "legacy-app", "app_version": "3.1.1"},
            "current_status": "PHASE_4_BUILD",
        }
        migrated = ensure_state_compat(legacy_state)
        assert migrated["project_metadata"]["session_mode"] == "DEV_PIPELINE"
        assert migrated["project_metadata"]["capability_traits"] == []
        assert "revisions" in migrated

        import state_manager  # noqa: E402
        assert callable(state_manager.run_live_invariant_probe)
        assert callable(state_manager.check_review_readiness)

        for name in (
            "state_manager.py",
            "state_core.py",
            "state_probe.py",
            "state_revision.py",
            "harness_guard.py",
            "traceability_checker.py",
        ):
            assert filecmp.cmp(SCRIPTS_DIR / name, SKELETON_SCRIPTS_DIR / name, shallow=False), f"Out of sync: {name}"


if __name__ == "__main__":
    unittest.main()
