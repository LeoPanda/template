"""
test_v311_pipeline.py - Pipeline v3.1.1 Invariant & Functional Verification Suite
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / ".agents" / "plugins" / "system-dev-pipeline"


def _read(rel_path: str) -> str:
    path = ROOT / rel_path
    assert path.is_file(), f"Missing target file: {rel_path}"
    return path.read_text(encoding="utf-8")


def test_req_f_311_01_target_brief_and_partial_load():
    """[REQ-F-311-01] Target Brief・設計書全量フルロード禁止・2段階監査プロトコルが反映されていること"""
    agents_md = _read(".agents/plugins/system-dev-pipeline/rules/AGENTS.md")
    assert "Target Brief" in agents_md
    assert "設計書全量フルロード禁止" in agents_md
    assert "2段階監査プロトコル" in agents_md

    conductor_md = _read(".agents/plugins/system-dev-pipeline/agents/conductor.md")
    assert "Target Brief" in conductor_md

    for agent_rel in (
        ".agents/plugins/system-dev-pipeline/agents/backend-engineer.md",
        ".agents/plugins/system-dev-pipeline/agents/ui-designer.md",
    ):
        text = _read(agent_rel)
        assert "設計書全量フルロード禁止" in text
        assert "Target Brief" in text

    for qa_rel in (
        ".agents/plugins/system-dev-pipeline/agents/qa-engineer.md",
        ".agents/plugins/system-dev-pipeline/skills/dev-review-arch/SKILL.md",
        ".agents/plugins/system-dev-pipeline/skills/dev-doc-reviewer/SKILL.md",
    ):
        text = _read(qa_rel)
        assert "2段階監査プロトコル" in text
        assert "StartLine" in text and "EndLine" in text


def test_req_f_311_01_abnormal_no_legacy_or_abs_links():
    """[REQ-F-311-01] @test_type: negative 禁止される旧記述や絶対パスリンクが存在しないこと"""
    target_files = [
        ".agents/plugins/system-dev-pipeline/rules/AGENTS.md",
        ".agents/plugins/system-dev-pipeline/agents/conductor.md",
        ".agents/plugins/system-dev-pipeline/agents/backend-engineer.md",
        ".agents/plugins/system-dev-pipeline/agents/ui-designer.md",
        ".agents/plugins/system-dev-pipeline/agents/qa-engineer.md",
        ".agents/plugins/system-dev-pipeline/skills/dev-review-arch/SKILL.md",
        ".agents/plugins/system-dev-pipeline/skills/dev-doc-reviewer/SKILL.md",
    ]
    abs_link_pattern = re.compile(r"\]\((?:file:///|/Users/)")
    forbidden_legacy_phrases = (
        "設計書一式を全文読み込むこと",
        "全量フルロードを推奨",
        "Dual-Stage Testing Gate",
    )
    for rel in target_files:
        text = _read(rel)
        assert not abs_link_pattern.search(text), f"Absolute link detected in {rel}"
        for phrase in forbidden_legacy_phrases:
            assert phrase not in text, f"Legacy phrase '{phrase}' detected in {rel}"


def test_req_f_311_02_architect_specialization_and_conductor_rtm():
    """[REQ-F-311-02] architectのrun_command絶対禁止維持・設計書専任化・コンダクターRTM統括が反映されていること"""
    agents_md = _read(".agents/plugins/system-dev-pipeline/rules/AGENTS.md")
    assert "設計書 Markdown 専任化" in agents_md
    assert "Golden Fixture・RTM 検証の統括" in agents_md
    assert "いかなる場合も `run_command` を呼び出してはならない" in agents_md

    architect_md = _read(".agents/plugins/system-dev-pipeline/agents/architect.md")
    assert "基本設計 & 契約フィクスチャ定義への専任化" in architect_md
    assert "設計書 Markdown 作成/改訂に専念" in architect_md
    assert "いかなる場合も `run_command` を呼び出してはならない" in architect_md

    conductor_md = _read(".agents/plugins/system-dev-pipeline/agents/conductor.md")
    assert "Golden Fixture/RTM 検証統括" in conductor_md
    assert "Target Brief で `architect` へピンポイント差し戻し" in conductor_md

    phase3_skill = _read(".agents/plugins/system-dev-pipeline/skills/dev-phase3-design/SKILL.md")
    assert "コンダクターの統括責務" in phase3_skill
    assert "`architect` はいかなる場合も `run_command` を呼び出してはなりません" in phase3_skill


def test_req_f_311_02_abnormal_architect_tools_disabled():
    """[REQ-F-311-02] @test_type: negative architect.mdのツール無効化とrun_command許可記述不在の検証"""
    architect_md = _read(".agents/plugins/system-dev-pipeline/agents/architect.md")
    assert re.search(r"^enable_subagent_tools:\s*false\s*$", architect_md, re.MULTILINE)
    assert re.search(r"^enable_mcp_tools:\s*false\s*$", architect_md, re.MULTILINE)
    assert not re.search(r"^enable_subagent_tools:\s*true\s*$", architect_md, re.MULTILINE)
    assert not re.search(r"^enable_mcp_tools:\s*true\s*$", architect_md, re.MULTILINE)
    for forbidden in ("run_command を実行", "run_command で検証", "run_command 許可"):
        assert forbidden not in architect_md


def test_req_f_311_03_no_clone_and_single_deliverable():
    """[REQ-F-311-03] 権限回避目的のdefine_subagentクローン禁止と1サブエージェント=1成果物原則が反映されていること"""
    invariants_md = _read(".agents/plugins/system-dev-pipeline/rules/CORE_INVARIANTS.md")
    assert "INV-02" in invariants_md
    assert "define_subagent" in invariants_md
    assert "クローンエージェントを動的定義する行為を原則禁止" in invariants_md

    agents_md = _read(".agents/plugins/system-dev-pipeline/rules/AGENTS.md")
    assert "権限回避クローン禁止" in agents_md
    assert "1 サブエージェント＝1 成果物" in agents_md

    conductor_md = _read(".agents/plugins/system-dev-pipeline/agents/conductor.md")
    assert "権限回避クローン禁止" in conductor_md
    assert "1 サブエージェント＝1 成果物" in conductor_md

    rev_template = _read(".agents/plugins/system-dev-pipeline/templates/システム改訂運用基準書.md")
    assert "define_subagent" in rev_template
    assert "クローン動的定義を禁止" in rev_template
    assert "1サブエージェント＝1成果物" in rev_template


def test_req_f_311_03_abnormal_no_clone_tolerance():
    """[REQ-F-311-03] @test_type: negative 権限回避クローン容認表現が存在しないこと"""
    target_files = [
        ".agents/plugins/system-dev-pipeline/rules/CORE_INVARIANTS.md",
        ".agents/plugins/system-dev-pipeline/rules/AGENTS.md",
        ".agents/plugins/system-dev-pipeline/agents/conductor.md",
        ".agents/plugins/system-dev-pipeline/templates/システム改訂運用基準書.md",
    ]
    forbidden_tolerance_phrases = (
        "クローンを動的定義して回避",
        "define_subagent で権限を補完",
        "制限回避のため define_subagent を使用",
        "クローンエージェントの自由な定義を許可",
    )
    for rel in target_files:
        text = _read(rel)
        for phrase in forbidden_tolerance_phrases:
            assert phrase not in text, f"Clone tolerance phrase '{phrase}' found in {rel}"
        # define_subagent を含む行には必ず禁止文脈が含まれること
        for line in text.splitlines():
            if "define_subagent" in line:
                assert "禁止" in line, f"Unrestricted define_subagent line in {rel}: {line}"


def test_req_f_311_04_version_311_sync():
    """[REQ-F-311-04] .env, plugin.json, エージェント設計書.md のバージョン 3.1.1 が同期していること"""
    env_text = _read(".env")
    assert "APP_VERSION=3.1.1" in env_text

    plugin_data = json.loads(_read(".agents/plugins/system-dev-pipeline/plugin.json"))
    assert plugin_data["version"] == "3.1.1"

    agent_design = _read("docs/設計書/Current/エージェント設計書.md")
    assert "文書バージョン: 3.1.1" in agent_design
    assert "APP_VERSION=3.1.1" in agent_design


def test_req_f_311_04_abnormal_no_legacy_310_version():
    """[REQ-F-311-04] @test_type: negative 旧バージョン 3.1.0 が .env / plugin.json に残存していないこと"""
    env_text = _read(".env")
    assert "3.1.0" not in env_text
    assert "APP_VERSION=3.1.0" not in env_text

    plugin_raw = _read(".agents/plugins/system-dev-pipeline/plugin.json")
    assert "3.1.0" not in plugin_raw
    plugin_data = json.loads(plugin_raw)
    assert plugin_data["version"] != "3.1.0"
