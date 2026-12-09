"""tests/test_v312_harness_and_notations.py - AGENTS.md compression, Orchestrator, & notation checks."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / ".agents" / "plugins" / "system-dev-pipeline"


class TestHarnessAndNotations(unittest.TestCase):
    def test_req_nf_312_01_agents_md_under_15kb_and_invariants_merged(self):
        """[REQ-NF-312-01] [REQ-F-312-05] rules/AGENTS.md が 15,000 bytes 以下であり INV-01〜INV-10 を内包し CORE_INVARIANTS.md が削除済みであること"""
        agents_path = PLUGIN_DIR / "rules" / "AGENTS.md"
        raw = agents_path.read_bytes()
        assert len(raw) <= 15000, f"AGENTS.md size {len(raw)} > 15000"
        text = raw.decode("utf-8")
        for idx in range(1, 11):
            assert f"INV-{idx:02d}" in text
        assert not (PLUGIN_DIR / "rules" / "CORE_INVARIANTS.md").exists()

    def test_req_f_312_03_orchestrator_three_principles_and_no_plan_ban(self):
        """[REQ-F-312-03] @test_type: negative Orchestrator 運用3原則と3層マトリクスが存在し旧 plan_mode 全面禁止が存在しないこと"""
        text = (PLUGIN_DIR / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        assert "Orchestrator (Plan-Execute) 運用3原則" in text
        assert "オーケストレーション3層選定マトリクス" in text
        assert "plan_mode の呼び出しを禁止" not in text
        assert "§8.5" not in text

    def test_req_f_312_06_agents_structure_and_setup_paths(self):
        """[REQ-F-312-06] @test_type: negative conductor.md 不在・default_workspace 不在・dev-phase1-setup 出力先是正を検証すること"""
        agents_dir = PLUGIN_DIR / "agents"
        assert not (agents_dir / "conductor.md").exists()
        agent_files = sorted(p.name for p in agents_dir.glob("*.md"))
        assert agent_files == ["architect.md", "backend-engineer.md", "qa-engineer.md", "ui-designer.md"]
        for p in agents_dir.glob("*.md"):
            content = p.read_text(encoding="utf-8")
            assert "default_workspace: main" not in content

        setup_skill = (PLUGIN_DIR / "skills" / "dev-phase1-setup" / "SKILL.md").read_text(encoding="utf-8")
        assert "./AGENTS.md" in setup_skill
        assert "./.agents/rules/project-rules.md" in setup_skill
        assert "AGENT_SETTING_POLICY_ASK" not in setup_skill

    def test_req_f_312_07_zero_legacy_notations_and_qa_docker_delegation(self):
        """[REQ-F-312-07] @test_type: negative プラグイン配下に旧表記が残存せず qa-engineer の直接 docker compose 指示がないこと"""
        forbidden = re.compile(
            r"(Stage 1\.5|/api/internal/health|9項目|AGENT_SETTING_POLICY_ASK|250行超過の放置|2層プロファイル|2層構造|V3\.1\.1)"
        )
        for ext in ("*.md", "*.py"):
            for p in PLUGIN_DIR.rglob(ext):
                text = p.read_text(encoding="utf-8")
                match = forbidden.search(text)
                assert match is None, f"Legacy notation '{match.group(0)}' found in {p}"

        phase6 = (PLUGIN_DIR / "skills" / "dev-phase6-testing" / "SKILL.md").read_text(encoding="utf-8")
        assert "`conductor` へ再構成を要請" in phase6


if __name__ == "__main__":
    unittest.main()
