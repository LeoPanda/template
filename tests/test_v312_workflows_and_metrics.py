"""tests/test_v312_workflows_and_metrics.py - Dynamic Workflows & Metrics aggregation tests."""
import ast
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / ".agents" / "plugins" / "system-dev-pipeline"
WORKFLOWS_DIR = PLUGIN_DIR / "workflows"
METRICS_SCRIPTS_DIR = PLUGIN_DIR / "skills" / "dev-metrics-collector" / "scripts"

if str(WORKFLOWS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKFLOWS_DIR))
if str(METRICS_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(METRICS_SCRIPTS_DIR))

import _metrics_helper  # noqa: E402
from workflow_parsers import TelemetrySource, WorkflowRunsParser  # noqa: E402


class TestWorkflowsAndMetrics(unittest.TestCase):
    def test_req_f_312_02_workflow_scripts_ast_and_contract(self):
        """[REQ-F-312-02] wf_*.py 3本が async AST 構文妥当であり record_workflow_run / error 契約を含むこと"""
        for name in ("wf_parallel_build.py", "wf_parallel_audit.py", "wf_self_heal_loop.py"):
            src = (WORKFLOWS_DIR / name).read_text(encoding="utf-8")
            wrapped = "async def _wf():\n" + "\n".join(f"    {ln}" for ln in src.splitlines())
            tree = ast.parse(wrapped, filename=name)
            assert isinstance(tree, ast.Module)
            assert "record_workflow_run" in src
            assert '"error"' in src or "'error'" in src
        assert callable(_metrics_helper.verify_allowed_paths)

    def test_req_f_312_02_verify_allowed_paths_and_negative_violation(self):
        """[REQ-F-312-02] @test_type: negative verify_allowed_paths が許可範囲外パスの編集を検知すること"""
        ok_violations = _metrics_helper.verify_allowed_paths(
            ["backend/api/health.py", "tests/test_api.py"],
            ["backend/", "tests/"],
        )
        assert ok_violations == []

        bad_violations = _metrics_helper.verify_allowed_paths(
            ["backend/api/health.py", "docs/設計書/Current/エージェント設計書.md"],
            ["backend/", "tests/"],
        )
        assert bad_violations == ["docs/設計書/Current/エージェント設計書.md"]

    def test_req_f_312_04_record_workflow_run_and_parser_aggregation(self):
        """[REQ-F-312-04] _metrics_helper による workflow_runs.jsonl 記録と WorkflowRunsParser 統合集計が機能すること"""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            _metrics_helper.record_workflow_run(
                workflow_name="wf_parallel_build",
                started_at=_metrics_helper.now_utc_iso(),
                duration_sec=1.25,
                agents=[{"role": "be", "status": "ok"}, {"role": "fe", "status": "ok"}],
                status="OK",
                extra={"note": "unit-test"},
                root=tmp_path,
            )
            _metrics_helper.record_workflow_run(
                workflow_name="wf_parallel_audit",
                started_at=_metrics_helper.now_utc_iso(),
                duration_sec=0.75,
                agents=[{"role": "qa1", "status": "error"}, {"role": "qa2", "status": "ok"}, {"role": "qa3", "status": "ok"}],
                status="ERROR",
                root=tmp_path,
            )
            parser = WorkflowRunsParser()
            assert isinstance(parser, TelemetrySource)
            summary = parser.summarize(tmp_path)
            assert summary.runs_count == 2
            assert summary.agent_runs == 5
            assert abs(summary.duration_sec - 2.0) < 1e-6

    def test_req_f_312_04_workflow_parser_negative_corrupt_and_missing(self):
        """[REQ-F-312-04] @test_type: negative 破損JSONL行や不在ファイルで WorkflowRunsParser が安全にフォールバックすること"""
        parser = WorkflowRunsParser()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            empty_sum = parser.summarize(tmp_path)
            assert empty_sum.runs_count == 0

            metrics_dir = tmp_path / "metrics"
            metrics_dir.mkdir(parents=True)
            (metrics_dir / "workflow_runs.jsonl").write_text(
                '{"workflow_name":"wf_parallel_build","status":"OK","duration_sec":0.5,"agents":[{"role":"be"}]}\n'
                "{corrupt-json-line\n",
                encoding="utf-8",
            )
            partial_sum = parser.summarize(tmp_path)
            assert partial_sum.runs_count == 1
            assert abs(partial_sum.duration_sec - 0.5) < 1e-6

    def test_req_f_312_04_metrics_collector_cli_runs(self):
        """[REQ-F-312-04] metrics_collector.py が正常に起動・ヘルプ表示できること"""
        res = subprocess.run(
            [sys.executable, str(METRICS_SCRIPTS_DIR / "metrics_collector.py"), "--help"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        assert res.returncode == 0
        assert "--sync-state" in res.stdout


if __name__ == "__main__":
    unittest.main()
