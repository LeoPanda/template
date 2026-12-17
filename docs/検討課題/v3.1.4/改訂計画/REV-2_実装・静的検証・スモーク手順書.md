# REV-2: 実装・静的検証・スモーク手順書 (v3.1.4)

- **改訂依頼番号**: `v3.1.4` (`PLAN-V314-001`)
- **フェーズ**: `REV-2` (6段階標準改訂パイプライン 第2段階)
- **親計画書**: [00_v3.1.4改訂基本計画書.md](./00_v3.1.4改訂基本計画書.md)
- **前フェーズ**: [REV-1_要件・設計・契約フィクスチャ精査手順書.md](./REV-1_要件・設計・契約フィクスチャ精査手順書.md)

---

## 1. フェーズ目的

`REV-1` で確定した仕様に基づき、4サブエージェント定義、3本の Dynamic Workflows、関連ルール、版数マニフェスト、および静的検証テストを実装し、Stage 1 静的検証（Hard Gate・サイズ上限・構文チェック）を完了する。

---

## 2. 実施タスクリスト

- [ ] **T2-1: 4サブエージェント定義のフロントマター刷新と責務整合 (`[REQ-F-314-01]`, `[REQ-F-314-03]`)**
  - `.agents/plugins/system-dev-pipeline/agents/architect.md`, `backend-engineer.md`, `ui-designer.md`, `qa-engineer.md` のフロントマターを刷新する（`tools:` 明示、`subagent: true` 設定、未サポートキー `enable_write_tools` / `enable_subagent_tools` / `enable_mcp_tools` / `default_model` / `default_workspace` 削除）。
  - `architect.md` に `run_command`・`call_mcp_tool`・`invoke_subagent` を含めないことを目視・機械双方で確認する。
  - `qa-engineer.md` / `ui-designer.md` 本文の `browser` サブエージェント記述を案A（`browser` はコンダクター統括、両ロールは Chrome DevTools MCP 診断専念）へ更新する。

- [ ] **T2-2: Dynamic Workflows の成果物消失バグ修正とモデル明示 (`[REQ-F-314-02]`)**
  - `.agents/plugins/system-dev-pipeline/workflows/wf_parallel_build.py` の `workspace="share"` を `REV-1` 決定方式（`inherit` 等）へ修正し、BE/FE 実装成果物が消失しないようにする。
  - `wf_parallel_build.py`, `wf_parallel_audit.py`, `wf_self_heal_loop.py` の `agent(...)` 呼び出しへロール別 `model=` 指定（`pro` / `flash`）を明示する。

- [ ] **T2-3: ルール微調整と版数・マニフェスト統一 (`[REQ-NF-314-01]`)**
  - 必要に応じて `.agents/plugins/system-dev-pipeline/rules/AGENTS.md` へ呼び出し側 `model=` 指定・スモーク確認・事後境界検証の最小限の補足を反映する（**15,000 bytes 以下** を厳守）。
  - `plugin.json` および `PIPELINE_MANIFEST.json` のバージョンを `3.1.4` へ更新する。

- [ ] **T2-4: 静的検証テスト新設と Stage 1 検証 (`[REQ-F-314-04]`, `[REQ-NF-314-01]`)**
  - `tests/test_v314_agents_and_workflows.py` を新設する。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/harness_guard.py --all --self-check` を実行し、違反 0 件（PASS）を確認する。
  - `wc -c .agents/plugins/system-dev-pipeline/rules/AGENTS.md` で 15,000 bytes 以下であることを確認する。

---

## 3. 完了判定条件（Exit Criteria）

- 4エージェントのフロントマター、3本のワークフロー、版数ファイル、および `tests/test_v314_agents_and_workflows.py` の実装が完了していること。
- `harness_guard.py --all --self-check` が PASS し、`AGENTS.md` が 15,000 bytes 以下であること。
