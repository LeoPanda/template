# REV-6: メトリクス・知見昇格・リリース手順書 (v3.1.2)

- **改訂依頼番号**: `v3.1.2` (`PLAN-V312-001`)
- **フェーズ**: `REV-6` (6段階標準改訂パイプライン 最終段階)
- **親計画書**: [00_v3.1.2改訂基本計画書.md](./00_v3.1.2改訂基本計画書.md)
- **前フェーズ**: [REV-5_本番総合監査・成果物ビルド手順書.md](./REV-5_本番総合監査・成果物ビルド手順書.md)

---

## 1. フェーズ目的

`v3.1.2` 改訂ライフサイクル全体の定量メトリクスを集計し、汎用知見原票を Central Knowledge Hub へ投函する。さらに 5大 Invariants Gate を通過して改訂を正式クローズし、`template-pipeline-sync` によるグローバル環境への同期、Git 本番リリース（タグ `v3.1.2`）、および既存プロジェクト向け移行ガイドの配置を完了する。

---

## 2. 実施タスクリスト

- [ ] **T6-1: 定量メトリクス集計 (`dev-metrics-collector`)**
  - 拡張済み `metrics_collector.py --all --sync-state` を実行し、親セッションおよび `metrics/workflow_runs.jsonl` を統合集計した健全性レポートを出力する。

- [ ] **T6-2: 標準化知見の昇格 (`CLAIM-*.md` 原票投函)**
  - 本改訂から得られた汎用知見（`hooks.json` によるゼロ・トークン強制と事後変更パス検証の二層防御、`run_workflow` の `parallel()` Fail-Fast 正常データ返却パターン、24,000 bytes バイト上限監査）を `wiki-proposer` で原票化し、Central Knowledge Hub（`~/.gemini/knowledge-hub/inbox/`）へ投函・決裁する。

- [ ] **T6-3: 改訂クローズ Invariants Gate の機械検証**
  - `python3 scripts/state_manager.py complete-revision` を実行し、5大不変条件（成果物実在、メトリクス算出済み、未処理知見ゼロ、`REV-4` ユーザー実機承認記録済み、最新 `qa_runtime_evidence.json` 検証済み）がすべて PASS することを確認する。

- [ ] **T6-4: グローバル環境へのパイプライン同期 (`template-pipeline-sync`)**
  - `template-pipeline-sync` スキルを実行し、ワークスペース（`.agents/plugins/system-dev-pipeline/` および `rules/AGENTS.md`）とグローバル環境（`~/.gemini/config/plugins/system-dev-pipeline/`）の差分を確認・ユーザー承認の上で Deploy 同期する。

- [ ] **T6-5: `README.md` および `CHANGELOG.md` の更新（GitHub Push 直前）**
  - GitHub への Push 実行直前に、リポジトリルートの `README.md` および `CHANGELOG.md` へ `v3.1.2` の改訂内容・変更履歴を反映する。

- [ ] **T6-6: Git 本番リリース (`dev-git-release`)**
  - `revision/PLAN-V312-001` ブランチの変更を `main` へ Merge Squash し、バージョンタグ `v3.1.2` を付与して Commit & Push を実行する。

- [ ] **T6-7: 既存プロジェクト向け「v3.1.2 移行実践ガイド」の配置**
  - `v3.1.1` 以前のプロジェクトへ `hooks.json`、分割後 `state_manager.py`、および新ルール探索パス（`AGENTS.md` / `.agents/rules/`）を安全に適用するための移行ガイドを `docs/検討課題/v3.1.2/` 配下へ作成・配置する。

---

## 3. 完了判定条件（Exit Criteria）

- `state_manager.py complete-revision` が正常終了し、`active_revision_id` がクリアされていること。
- グローバル環境への `template-pipeline-sync` 同期が完了していること。
- `README.md` および `CHANGELOG.md` が `v3.1.2` の内容で更新されていること。
- Git 本番リリース（タグ `v3.1.2`）および移行ガイドの配置が完了していること。
