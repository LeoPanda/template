# REV-6: メトリクス・知見昇格・リリース手順書 (v3.1.3)

- **改訂依頼番号**: `v3.1.3` (`PLAN-V313-001`)
- **フェーズ**: `REV-6` (6段階標準改訂パイプライン 最終段階)
- **親計画書**: [00_v3.1.3改訂基本計画書.md](./00_v3.1.3改訂基本計画書.md)
- **前フェーズ**: [REV-5_本番総合監査・成果物ビルド手順書.md](./REV-5_本番総合監査・成果物ビルド手順書.md)

---

## 1. フェーズ目的

`v3.1.3` 改訂の定量メトリクス集計、知見昇格（`CLAIM-*.md`）、5大 Invariants Gate 通過、`template-pipeline-sync` によるグローバル反映、**GitHub push 前の `README.md` と `CHANGELOG.md` の改訂**、および Git 本番リリース（タグ `v3.1.3`）を完了する。

---

## 2. 実施タスクリスト

- [ ] **T6-1: 定量メトリクス集計 (`dev-metrics-collector`)**
  - `metrics_collector.py --all --sync-state` を実行し、最新メトリクスを台帳へ同期する。

- [ ] **T6-2: 知見昇格と 5大 Invariants Gate 検証**
  - 必要に応じて `wiki-proposer` で汎用知見原票を投函・決裁する。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py complete-revision --id PLAN-V313-001 --version 3.1.3 --title "Profile A セキュリティ・認証バグ是正（allUsers付与防止・IAP JWT検証401防止）およびREV-6リリース文書改訂標準化"` を実行し PASS を確認する。

- [ ] **T6-3: GitHub Push 前の `README.md` および `CHANGELOG.md` 改訂（必須）**
  - `README.md` のバージョン表記および概要・進化ポイントを `v3.1.3` に更新する。
  - `CHANGELOG.md` のバージョン一覧サマリおよび詳細改訂履歴に `v3.1.3` セクションを追加し、**① Cloud Run `allUsers` 権限付与防止（多層防御）、② Profile A IAP JWT (ES256 / JWK) 検証 401 根治＆FEエラー指針、③ REV-6 文書改訂手順の標準化** をすべて改訂記録へ記載する。

- [ ] **T6-4: グローバル環境へのパイプライン同期 (`template-pipeline-sync`)**
  - `bash .agents/skills/template-pipeline-sync/scripts/sync_pipeline.sh --status` を確認し、ユーザー承認の上で `--deploy` を実行して `[SYNCED]` を確認する。

- [ ] **T6-5: Git 本番リリース (`dev-git-release`)**
  - `README.md`・`CHANGELOG.md` 更新および全テスト・`harness_guard.py --all --self-check` PASS を確認後、`main` へ Squash Merge、タグ `v3.1.3` 付与、GitHub へ Push、新 `feature` ブランチ再作成を実行する。

---

## 3. 完了判定条件（Exit Criteria）

- `README.md` および `CHANGELOG.md` に `v3.1.3`（`allUsers` 是正含む）の改訂記録が反映されていること。
- `complete-revision`、`template-pipeline-sync`（`[SYNCED]`）、および GitHub Push（タグ `v3.1.3`）が完了していること。
