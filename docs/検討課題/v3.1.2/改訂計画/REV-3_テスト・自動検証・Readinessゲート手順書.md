# REV-3: テスト・自動検証・Readinessゲート手順書 (v3.1.2)

- **改訂依頼番号**: `v3.1.2` (`PLAN-V312-001`)
- **フェーズ**: `REV-3` (6段階標準改訂パイプライン 第3段階)
- **親計画書**: [00_v3.1.2改訂基本計画書.md](./00_v3.1.2改訂基本計画書.md)
- **前フェーズ**: [REV-2_実装・静的検証・スモーク手順書.md](./REV-2_実装・静的検証・スモーク手順書.md)

---

## 1. フェーズ目的

REV-2 で実装した `hooks.json`、バイト上限監査、Dynamic Workflows、メトリクス統合集計、および 4分割された `state_manager.py` の動作を自動テストで網羅検証する。あわせて第1段階ドキュメント衛生整理を完了し、`verify-review-readiness` を通過させた上で、Orchestrator 運用原則1に基づく `/compact` 境界を確定する。

---

## 2. 実施タスクリスト

- [ ] **T3-1: `hooks.json` 単体・異常系・性能テスト (`[REQ-F-312-01]`, `[REQ-NF-312-03]`)**
  - `tests/test_hooks.py` を実行し、ダミー stdin JSON ペイロードで以下を検証する：
    1. `single-writer-guard`: `project_state.json` / `PROJECT_STATE.md` 直接編集で `decision: "deny"` となること。
    2. `scope-elevation-guard`: 開発モード外での `backend/` 編集検知と、`project_state.json` 不在環境での安全スルー（`allow`）。
    3. `cli-safety-guard`: `2>/dev/null` を含むコマンドが `decision: "deny"` で遮断されること。
    4. `post-edit-harness-guard`: 行数超過・空実装・絶対パス混入ファイルを編集直後に検出し、5秒以内に終了すること。

- [ ] **T3-2: 24,000 bytes バイト上限監査テスト (`[REQ-NF-312-01]`)**
  - `reconciler_core.py` の `audit_budget` および `harness_guard.py` に対し、日本語マルチバイト文字を含むテストファイルで **20,000 bytes WARN / 23,500 bytes BLOCK** が正確に発火することを検証する。
  - `wc -c .agents/plugins/system-dev-pipeline/rules/AGENTS.md` が **15,000 bytes 以下** であることを機械確認する。

- [ ] **T3-3: Dynamic Workflows & メトリクス統合集計テスト (`[REQ-F-312-02]`, `[REQ-F-312-04]`)**
  - `workflows/wf_parallel_build.py`, `wf_parallel_audit.py`, `wf_self_heal_loop.py` の構文チェック（`py_compile`）および JSON Schema 契約テストを実行する。
  - `status: "error"` 正常データ返却時に `parallel()` 巻き添えキャンセルが発生しないこと、および事後 `git diff --name-only` によるロール別編集境界違反検知が機能することを検証する。
  - 合成 `metrics/workflow_runs.jsonl` を用いて `metrics_collector.py` が親ログと統合集計できることを確認する。

- [ ] **T3-4: `state_manager.py` 4分割後方互換 & Dogfooding テスト (`[REQ-NF-312-02]`, `[REQ-NF-312-04]`)**
  - 分割後の `state_manager.py` が従来の全 CLI サブコマンド・引数および `v3.1.1` 以前の `project_state.json` をエラーなく処理できることをテストする。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/harness_guard.py --all --self-check` を実行し、全スクリプト 400行以下・PASS を確認する。

- [ ] **T3-5: 旧表記残存ゼロ監査と第1段階ドキュメント衛生整理 (`[REQ-F-312-07]`)**
  - `grep` によりプラグイン配下から旧表記（`Stage 1.5`, `/api/internal/health`, `9項目`, 旧設定キー `AGENT_SETTING_POLICY_ASK` 等, 「250行超過の放置」等の旧表現）が **0件** であることを確認する。
  - 一時ファイル・未整理ドキュメントを排除し、相対パス・Mermaid クォートを全検証する。

- [ ] **T3-6: 証跡発行・Readiness ゲート通過と `/compact` 境界 (`[REQ-F-312-03]`)**
  - `python3 scripts/traceability_checker.py --mode full` を実行し、`metrics/qa_runtime_evidence.json` が発行されることを確認する。
  - `python3 scripts/state_manager.py verify-review-readiness` を実行し、`[READINESS ALL PASS]` を確認する。
  - 完了後、Orchestrator 運用原則1に従い、状態台帳へ永続化した上で `/compact` またはセッション分割を案内する。

---

## 3. 完了判定条件（Exit Criteria）

- `tests/test_hooks.py` および `tests/test_v312_*.py` が全件 PASS であること。
- `harness_guard.py --all --self-check` および `verify-review-readiness` が PASS であること。
- 旧表記の残存が 0 件であること。
