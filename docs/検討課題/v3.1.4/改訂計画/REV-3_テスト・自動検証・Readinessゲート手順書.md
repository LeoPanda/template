# REV-3: テスト・自動検証・Readinessゲート手順書 (v3.1.4)

- **改訂依頼番号**: `v3.1.4` (`PLAN-V314-001`)
- **フェーズ**: `REV-3` (6段階標準改訂パイプライン 第3段階)
- **親計画書**: [00_v3.1.4改訂基本計画書.md](./00_v3.1.4改訂基本計画書.md)
- **前フェーズ**: [REV-2_実装・静的検証・スモーク手順書.md](./REV-2_実装・静的検証・スモーク手順書.md)

---

## 1. フェーズ目的

全自動単体テストの PASS に加え、今回の最重要検証である **「`invoke_subagent` 4ロール単発実機スモーク」** および **「`run_workflow` 経路実機スモーク（`mainAgent` 互換性・`_metrics_helper` import 可否・成果物保全・境界検証）」** を完了し、`verify-review-readiness` ゲートを通過する。

---

## 2. 実施タスクリスト

- [ ] **T3-1: 全自動テストスイート実行 (`[REQ-F-314-04]`, `[REQ-NF-314-01]`)**
  - `python3 -m unittest discover -s tests -p "test_*.py" -v` を実行し、`test_v314_agents_and_workflows.py` を含む全件 PASS を確認する。

- [ ] **T3-2: `invoke_subagent` 4ロール単発起動スモーク (`[REQ-F-314-01]`)**
  - `architect`, `backend-engineer`, `ui-designer`, `qa-engineer` をそれぞれ `invoke_subagent` で単発起動し、「現在バインドされているツール一覧」を出力させて以下を確認する：
    - 全4ロールに `read_file`, `write_file`, `edit_file`, `send_message` がバインドされていること。
    - **`architect` に `run_command` が含まれないこと**。
    - `backend-engineer`, `ui-designer`, `qa-engineer` に `run_command`, `manage_task` が含まれること。
    - `ui-designer`, `qa-engineer` に MCP ツール（`call_mcp_tool` 等）が含まれること。
    - 全4ロールに `invoke_subagent` / `define_subagent` が含まれないこと。
  - ※ もし `view_file` / `write_to_file` / `replace_file_content` 等の旧名称との差異が検知された場合は、即座に `REV-2` へ戻しランタイム適合名へ修正・再検証する。

- [ ] **T3-3: `run_workflow` 経路実機スモーク (`[REQ-F-314-02]`, `[REQ-F-314-03]`)**
  - `run_workflow(ScriptPath=...)` を用いて `wf_parallel_build.py`・`wf_parallel_audit.py`・`wf_self_heal_loop.py` の軽量スモークを実行し、以下を確認する：
    - `mainAgent` フラグとの互換性（`mainAgent: false` で呼び出しが拒否・フォールバックする場合は `mainAgent: true` / `subagent: true` 併用へ即座に修正）。
    - `_metrics_helper.py` のローカル import および `__file__` 解決の成否（不可の場合は各 `wf_*.py` へ自己完結インライン化）。
    - `wf_parallel_build.py` で作成した一時変更が消失せず親ワークスペースに残ること。
    - `wf_parallel_audit.py` / `wf_self_heal_loop.py` の `git diff` 境界検証が正常動作すること。

- [ ] **T3-4: Readiness ゲート実行**
  - `python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py verify-review-readiness` を実行し、`[READINESS ALL PASS]` を確認する。

---

## 3. 完了判定条件（Exit Criteria）

- 全単体テスト、`invoke_subagent` 4ロール単発スモーク、および `run_workflow` 経路スモークがすべて PASS していること。
- `verify-review-readiness` が `[READINESS ALL PASS]` であること。
