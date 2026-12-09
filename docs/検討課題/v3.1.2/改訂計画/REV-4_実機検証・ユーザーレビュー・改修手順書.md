# REV-4: 実機検証・ユーザーレビュー・改修手順書 (v3.1.2)

- **改訂依頼番号**: `v3.1.2` (`PLAN-V312-001`)
- **フェーズ**: `REV-4` (6段階標準改訂パイプライン 第4段階)
- **親計画書**: [00_v3.1.2改訂基本計画書.md](./00_v3.1.2改訂基本計画書.md)
- **前フェーズ**: [REV-3_テスト・自動検証・Readinessゲート手順書.md](./REV-3_テスト・自動検証・Readinessゲート手順書.md)

---

## 1. フェーズ目的

REV-3 の `verify-review-readiness` 合格を前提として、Antigravity 実環境における `system-dev-pipeline` プラグインのロード、`hooks.json` の実動作、`run_workflow` の実疎通、および `LOCAL_FEEDBACK_RULES.md` 探索経路を実演・検証し、ユーザー実機レビューと承認記録を完了する。

---

## 2. 実施タスクリスト

- [ ] **T4-1: REV-4 突入前提条件の確認 (インターロック)**
  - `python3 scripts/state_manager.py set-phase REV_4` を実行し、`verify-review-readiness` の合格状態が `project_state.json` に記録されていることを確認する。

- [ ] **T4-2: Antigravity 実環境でのプラグインロード & 動作実演**
  - プラグインインベントリ（`GetAllPlugins` 相当）で `system-dev-pipeline` がエラー 0 件でロードされ、`hooks: true` かつ `agents` にサブエージェント4種（`architect`, `backend-engineer`, `ui-designer`, `qa-engineer`）のみが露出していることを確認する。
  - 以下の実環境スモーク動作をユーザーへ実演・提示する：
    1. `hooks.json`: `project_state.json` 直接編集試行時の `PreToolUse` 遮断、および非開発環境での誤遮断なしスルー。
    2. `run_workflow`: `wf_parallel_audit.py` の試験実行と構造化 JSON 集約、および `metrics/workflow_runs.jsonl` 出力。
    3. `LOCAL_FEEDBACK_RULES.md`: Antigravity 自動探索パスへの出力・読込確認。

- [ ] **T4-3: ユーザー実機レビュー要請**
  - ユーザーに対し、上記の実機挙動、`rules/AGENTS.md`（15KB以下）の可読性、および Orchestrator 運用3原則の妥当性についてレビューを要請する。

- [ ] **T4-4: ユーザー指摘事項の対話的改修・再検証ループ**
  - ユーザーからの指摘・改善要望があった場合は、`architect` / `backend-engineer` 等へ委譲して改修し、再度 `harness_guard.py --all --self-check` および `tests/test_hooks.py` を実行して品質を維持する。

- [ ] **T4-5: ユーザー実機承認の記録 (Audit Gate)**
  - ユーザーから「実機レビュー承認」の明示的受領を確認した上で、`python3 scripts/state_manager.py record-review-approval` を実行し、承認タイムスタンプと承認ハッシュを台帳へ不可逆記録する。

---

## 3. 完了判定条件（Exit Criteria）

- 実環境でのプラグインロード・フック・ワークフロー動作が確認され、ユーザー指摘事項がすべて解決されていること。
- `state_manager.py record-review-approval` によりユーザー承認が `project_state.json` に記録されていること。
