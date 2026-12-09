# REV-5: 本番総合監査・成果物ビルド手順書 (v3.1.2)

- **改訂依頼番号**: `v3.1.2` (`PLAN-V312-001`)
- **フェーズ**: `REV-5` (6段階標準改訂パイプライン 第5段階)
- **親計画書**: [00_v3.1.2改訂基本計画書.md](./00_v3.1.2改訂基本計画書.md)
- **前フェーズ**: [REV-4_実機検証・ユーザーレビュー・改修手順書.md](./REV-4_実機検証・ユーザーレビュー・改修手順書.md)

---

## 1. フェーズ目的

REV-4 までの決定事項・改修差分を `docs/設計書/Current/` 配下の正本設計書群へ完全反映し、第2段階ドキュメント多次元相互整合性監査（`dev-doc-reviewer`）、コード品質レビュー（`dev-review-code`）、およびシステム総合レビュー（`dev-review-system`）の 3重レビューゲートを完全通過させ、配布構成・版数整合を確定する。

---

## 2. 実施タスクリスト

- [ ] **T5-1: 正本設計書群（`docs/設計書/Current/`）への v3.1.2 仕様反映**
  - 以下の正本設計書へ `hooks.json`、Dynamic Workflows、Orchestrator 運用3原則、`state_manager.py` 4分割、`workflow_runs.jsonl`、24KB バイト上限監査の仕様を反映する（`architect` へ委譲）：
    - [エージェント設計書.md](../../../設計書/Current/エージェント設計書.md)
    - [AI駆動システム開発フェーズ定義書.md](../../../設計書/Current/AI駆動システム開発フェーズ定義書.md)
    - [レビューシステム設計書.md](../../../設計書/Current/レビューシステム設計書.md)
    - [定量測定・フィードバック設計書.md](../../../設計書/Current/定量測定・フィードバック設計書.md)
    - [状態管理機構設計書.md](../../../設計書/Current/状態管理機構設計書.md)

- [ ] **T5-2: 第2段階 ドキュメント多次元相互整合性監査 (`dev-doc-reviewer`)**
  - `dev-doc-reviewer` を実行し、要件・基本設計書・プラグイン定義（`plugin.json`, `AGENTS.md`, `agents/*.md`, `skills/*/SKILL.md`）間の相互整合性を検証し、矛盾 0 件（PASS）を確認する。

- [ ] **T5-3: コード品質レビュー (`dev-review-code`)**
  - `qa-engineer` へ委譲し、新設・分割した Python スクリプト群（`hooks/*.py`, `workflows/*.py`, `scripts/state_*.py`, `metrics_collector.py`）の DRY 原則・400行以下遵守・エラーハンドリングを監査し、判定 **`CLEAN`** を確認する。

- [ ] **T5-4: システム総合レビュー (`dev-review-system`)**
  - `qa-engineer` へ委譲し、フック誤遮断耐性（非開発環境スルー・`timeout: 5`）、セキュリティ（平文シークレット排除）、後方互換性、およびロールバック手順の完全性を監査し、判定 **`RELEASE APPROVED`** を確認する。

- [ ] **T5-5: 配布構成・版数・スケルトン最終整合検証**
  - `.env`（`APP_VERSION=3.1.2`）、`plugin.json`（`"version": "3.1.2"`）、`PIPELINE_MANIFEST.json`（`"version": "3.1.2"`）、および `skeletons/common/scripts/` の完全一致を機械確認する。

---

## 3. 完了判定条件（Exit Criteria）

- `dev-doc-reviewer` が PASS であること。
- `dev-review-code` 判定が `CLEAN` であること。
- `dev-review-system` 判定が `RELEASE APPROVED` であること。
- 配布構成・版数（`3.1.2`）・スケルトン同期の完全一致が確認されていること。
