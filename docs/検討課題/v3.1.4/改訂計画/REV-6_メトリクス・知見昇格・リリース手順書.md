# REV-6: メトリクス・知見昇格・リリース手順書 (v3.1.4)

- **改訂依頼番号**: `v3.1.4` (`PLAN-V314-001`)
- **フェーズ**: `REV-6` (6段階標準改訂パイプライン 最終段階)
- **親計画書**: [00_v3.1.4改訂基本計画書.md](./00_v3.1.4改訂基本計画書.md)
- **前フェーズ**: [REV-5_本番総合監査・成果物ビルド手順書.md](./REV-5_本番総合監査・成果物ビルド手順書.md)

---

## 1. フェーズ目的

`v3.1.4` 改訂の定量メトリクス集計、知見昇格（`CLAIM-*.md`）、5大 Invariants Gate 通過、`README.md` と `CHANGELOG.md` の改訂、`template-pipeline-sync` によるグローバル反映、および Git 本番リリース（タグ `v3.1.4`）を完了する。

---

## 2. 実施タスクリスト

- [ ] **T6-1: 定量メトリクス集計 (`dev-metrics-collector`)**
  - `metrics_collector.py --all --sync-state` を実行し、最新メトリクスを台帳へ同期する。

- [ ] **T6-2: 知見昇格と 5大 Invariants Gate 検証**
  - 必要に応じて `wiki-proposer` で汎用知見原票（「静的定義と動的APIのキー混同防止」「エフェメラルワークスペースでの成果物保全」等）を投函・決裁する。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py complete-revision --id PLAN-V314-001 --version 3.1.4 --title "サブエージェントツール未バインド修正・wf_parallel_build成果物消失バグ是正およびスモークゲート標準化"` を実行し PASS を確認する。

- [ ] **T6-3: GitHub Push 前の `README.md` および `CHANGELOG.md` 改訂（必須）**
  - `README.md` のバージョン表記および機能概要を `v3.1.4` に更新する。
  - `CHANGELOG.md` に `v3.1.4` セクションを追加し、① 4サブエージェントの `tools:` 刷新・最小権限バインド回復、② `wf_parallel_build.py` 成果物消失バグ修正＆`run_workflow` 互換性是正、③ `browser` 責務整合＆事後境界検証強化、④ 静的検証テスト＆リリース前スモーク標準化を記録する。

- [ ] **T6-4: グローバル環境へのパイプライン同期 (`template-pipeline-sync`)**
  - `bash .agents/skills/template-pipeline-sync/scripts/sync_pipeline.sh --status` を確認し、ユーザー承認の上で `--deploy` を実行して `[SYNCED]` を確認する。

- [ ] **T6-5: Git 本番リリース (`dev-git-release`)**
  - `README.md`・`CHANGELOG.md` 更新および全テスト・`harness_guard.py --all --self-check` PASS を確認後、`main` へ Squash Merge、タグ `v3.1.4` 付与、GitHub へ Push、新 `feature` ブランチ再作成を実行する。

---

## 3. 完了判定条件（Exit Criteria）

- `README.md` および `CHANGELOG.md` に `v3.1.4` の改訂記録が反映されていること。
- `complete-revision`、`template-pipeline-sync`（`[SYNCED]`）、および GitHub Push（タグ `v3.1.4`）が完了していること。
