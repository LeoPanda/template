"""tests/test_v314_agents_and_workflows.py - v3.1.4 Agent Frontmatter, Workflow & Version Verification."""
import ast
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / ".agents" / "plugins" / "system-dev-pipeline"
AGENTS_DIR = PLUGIN_DIR / "agents"
WORKFLOWS_DIR = PLUGIN_DIR / "workflows"

LEGACY_AGENT_KEYS = (
    "enable_write_tools",
    "enable_subagent_tools",
    "enable_mcp_tools",
    "default_model",
    "default_workspace",
)

EXPECTED_TOOLS_BY_ROLE = {
    "architect": {"read_file", "write_file", "edit_file", "send_message"},
    "backend-engineer": {"read_file", "write_file", "edit_file", "run_command", "manage_task", "send_message"},
    "ui-designer": {
        "read_file",
        "write_file",
        "edit_file",
        "run_command",
        "manage_task",
        "send_message",
    },
    "qa-engineer": {
        "read_file",
        "write_file",
        "edit_file",
        "run_command",
        "manage_task",
        "send_message",
    },
}

FORBIDDEN_TOOLS_ALL = {"invoke_subagent", "define_subagent", "call_mcp_tool", "list_resources", "read_resource"}
FORBIDDEN_TOOLS_ARCHITECT = {"run_command", "call_mcp_tool", "list_resources", "read_resource"}


def _extract_frontmatter_and_tools(text: str) -> tuple[str, list[str]]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return "", []
    fm = match.group(1)
    tools: list[str] = []
    in_tools = False
    for line in fm.splitlines():
        if re.match(r"^tools:\s*$", line):
            in_tools = True
            continue
        if in_tools:
            item = re.match(r"^\s*-\s*([a-zA-Z0-9_]+)\s*$", line)
            if item:
                tools.append(item.group(1))
            elif line.strip() and not line.startswith(" "):
                in_tools = False
    return fm, tools


def validate_agent_frontmatter(role_name: str, text: str) -> list[str]:
    """Validate Antigravity native frontmatter and least-privilege tool bindings."""
    errors: list[str] = []
    fm, tools = _extract_frontmatter_and_tools(text)
    if not fm:
        return [f"{role_name}: missing YAML frontmatter"]
    if not re.search(r"^subagent:\s*true\s*$", fm, re.MULTILINE):
        errors.append(f"{role_name}: missing 'subagent: true'")
    if not tools:
        errors.append(f"{role_name}: missing or empty 'tools:' list")
    for legacy_key in LEGACY_AGENT_KEYS:
        if re.search(rf"^{legacy_key}\s*:", fm, re.MULTILINE):
            errors.append(f"{role_name}: forbidden legacy key '{legacy_key}'")

    tool_set = set(tools)
    for forbidden in sorted(FORBIDDEN_TOOLS_ALL):
        if forbidden in tool_set:
            errors.append(f"{role_name}: forbidden tool '{forbidden}'")
    if role_name == "architect":
        for forbidden in sorted(FORBIDDEN_TOOLS_ARCHITECT):
            if forbidden in tool_set:
                errors.append(f"{role_name}: architect must not bind '{forbidden}'")

    expected = EXPECTED_TOOLS_BY_ROLE.get(role_name, set())
    missing = sorted(expected - tool_set)
    if missing:
        errors.append(f"{role_name}: missing expected tools {missing}")
    return errors


class TestV314AgentsAndWorkflows(unittest.TestCase):
    def test_req_f_314_01_agents_frontmatter_tools_and_no_legacy_keys(self):
        """[REQ-F-314-01] 4エージェントのフロントマターが公式 tools: 形式かつ最小権限であること"""
        for role_name in EXPECTED_TOOLS_BY_ROLE:
            agent_path = AGENTS_DIR / f"{role_name}.md"
            assert agent_path.is_file(), f"Missing agent file: {agent_path}"
            errors = validate_agent_frontmatter(role_name, agent_path.read_text(encoding="utf-8"))
            assert errors == [], f"Frontmatter validation failed for {role_name}: {errors}"

    def test_req_f_314_01_negative_architect_no_run_command_and_validator_rejects(self):
        """[REQ-F-314-01] @test_type: negative 不正フロントマター（architectへのrun_command混入・旧キー残存・tools欠落）を検知すること"""
        bad_architect = (
            "---\nname: architect\nsubagent: true\nmainAgent: false\n"
            "tools:\n  - read_file\n  - write_file\n  - edit_file\n  - send_message\n  - run_command\n---\n"
        )
        errs_arch = validate_agent_frontmatter("architect", bad_architect)
        assert any("run_command" in e for e in errs_arch), errs_arch

        bad_legacy = (
            "---\nname: backend-engineer\nsubagent: true\nenable_write_tools: true\n"
            "tools:\n  - read_file\n  - write_file\n  - edit_file\n  - run_command\n  - manage_task\n  - send_message\n---\n"
        )
        errs_legacy = validate_agent_frontmatter("backend-engineer", bad_legacy)
        assert any("enable_write_tools" in e for e in errs_legacy), errs_legacy

        bad_no_tools = "---\nname: qa-engineer\nsubagent: true\n---\n"
        errs_no_tools = validate_agent_frontmatter("qa-engineer", bad_no_tools)
        assert any("tools:" in e for e in errs_no_tools), errs_no_tools

    def test_req_f_314_02_workflows_inherit_workspace_and_explicit_models(self):
        """[REQ-F-314-02] wf_parallel_build.py で workspace='share' が排除され、wf_*.py 3本すべてが model= 明示指定と妥当な async AST を持つこと"""
        build_src = (WORKFLOWS_DIR / "wf_parallel_build.py").read_text(encoding="utf-8")
        assert 'workspace="share"' not in build_src
        assert "workspace='share'" not in build_src
        assert 'workspace="inherit"' in build_src

        for wf_name in ("wf_parallel_build.py", "wf_parallel_audit.py", "wf_self_heal_loop.py"):
            src = (WORKFLOWS_DIR / wf_name).read_text(encoding="utf-8")
            wrapped = "async def _wf():\n" + "\n".join(f"    {ln}" for ln in src.splitlines())
            tree = ast.parse(wrapped, filename=wf_name)
            assert isinstance(tree, ast.Module)
            assert "model=" in src, f"{wf_name} missing explicit model= argument"
            assert "__file__" not in src, f"{wf_name} must not reference __file__ in run_workflow"
            assert "from _metrics_helper import" not in src, f"{wf_name} must be self-contained without local _metrics_helper import"

    def test_req_f_314_03_browser_delegation_and_qa_boundary_guard(self):
        """[REQ-F-314-03] ui-designer / qa-engineer の browser 責務が案A（コンダクター統括）に整合し、QAワークフローに事後境界検証が存在すること"""
        for role_name in ("ui-designer", "qa-engineer"):
            text = (AGENTS_DIR / f"{role_name}.md").read_text(encoding="utf-8")
            assert "コンダクターが統括" in text, f"{role_name}.md missing conductor browser delegation"
            assert "Chrome DevTools MCP" in text, f"{role_name}.md missing Chrome DevTools MCP focus"

        for wf_name in ("wf_parallel_audit.py", "wf_self_heal_loop.py"):
            src = (WORKFLOWS_DIR / wf_name).read_text(encoding="utf-8")
            assert "FORBIDDEN_QA_PREFIXES" in src, f"{wf_name} missing FORBIDDEN_QA_PREFIXES"
            assert "verify_allowed_paths" in src, f"{wf_name} missing verify_allowed_paths"

    def test_req_nf_314_01_version_314_sync_and_agents_md_budget(self):
        """[REQ-NF-314-01] [REQ-F-314-04] .env / plugin.json / PIPELINE_MANIFEST.json の 3.1.4 統一、AGENTS.md 15,000 bytes 以下、およびリリース前スモークゲート規約を検証する"""
        env_text = (ROOT / ".env").read_text(encoding="utf-8")
        assert "APP_VERSION=3.1.4" in env_text

        plugin_json = json.loads((PLUGIN_DIR / "plugin.json").read_text(encoding="utf-8"))
        assert plugin_json["version"] == "3.1.4"

        manifest_json = json.loads((PLUGIN_DIR / "PIPELINE_MANIFEST.json").read_text(encoding="utf-8"))
        assert manifest_json["version"] == "3.1.4"
        assert manifest_json["invariants_version"] == "3.1.4"

        agents_bytes_data = (PLUGIN_DIR / "rules" / "AGENTS.md").read_bytes()
        assert len(agents_bytes_data) <= 15000, f"AGENTS.md size {len(agents_bytes_data)} > 15000"
        agents_text = agents_bytes_data.decode("utf-8")
        assert "実機スモーク" in agents_text, "AGENTS.md missing pre-release live smoke gate rule"


if __name__ == "__main__":
    unittest.main()
