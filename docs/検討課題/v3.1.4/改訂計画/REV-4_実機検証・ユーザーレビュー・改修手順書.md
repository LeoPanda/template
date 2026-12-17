# REV-4: 実機検証・ユーザーレビュー・改修手順書 (v3.1.4)

- **改訂依頼番号**: `v3.1.4` (`PLAN-V314-001`)
- **フェーズ**: `REV-4` (6段階標準改訂パイプライン 第4段階)
- **親計画書**: [00_v3.1.4改訂基本計画書.md](./00_v3.1.4改訂基本計画書.md)
- **前フェーズ**: [REV-3_テスト・自動検証・Readinessゲート手順書.md](./REV-3_テスト・自動検証・Readinessゲート手順書.md)

---

## 1. フェーズ目的

`REV-3` までのテストおよび実機スモーク結果をユーザーへ提示し、変更差分と最小権限ツールバインド・ワークフロー挙動の実機確認および承認（`REV_4`）を取得する。

---

## 2. 実施タスクリスト

- [ ] **T4-1: 変更サマリと実機スモーク証跡の提示**
  - 4エージェントのバインドツール実測結果（`architect` に `write_file`/`edit_file` があり `run_command` がないこと等）を提示する。
  - `run_workflow` 経路スモーク（`wf_parallel_build.py` 成果物保全、`mainAgent` / `_metrics_helper` 検証結果）および `git diff` 要約を提示する。

- [ ] **T4-2: ユーザー指摘事項の反映（該当する場合）**
  - 指摘・修正要望があれば `REV-2` / `REV-3` へ差し戻して修正・再検証を行う。

- [ ] **T4-3: ユーザー承認記録**
  - ユーザーから承認を得た後、`python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py record-approval --phase REV_4` を実行する。

---

## 3. 完了判定条件（Exit Criteria）

- ユーザーによる実機レビューが完了し、`record-approval --phase REV_4` が記録されていること。
