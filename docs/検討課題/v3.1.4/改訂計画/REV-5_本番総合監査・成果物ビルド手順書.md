# REV-5: 本番総合監査・成果物ビルド手順書 (v3.1.4)

- **改訂依頼番号**: `v3.1.4` (`PLAN-V314-001`)
- **フェーズ**: `REV-5` (6段階標準改訂パイプライン 第5段階)
- **親計画書**: [00_v3.1.4改訂基本計画書.md](./00_v3.1.4改訂基本計画書.md)
- **前フェーズ**: [REV-4_実機検証・ユーザーレビュー・改修手順書.md](./REV-4_実機検証・ユーザーレビュー・改修手順書.md)

---

## 1. フェーズ目的

`v3.1.4` で確定したプラグイン仕様（フロントマター `tools:` 形式、呼び出し側 `model=` 明示、`run_workflow` ワークスペース方針、スモークゲート標準化）を `docs/設計書/Current/` 配下の正本設計書へ逆同期し、3重監査（`dev-doc-reviewer`, `dev-review-code`, `dev-review-system`）を合格させる。

---

## 2. 実施タスクリスト

- [ ] **T5-1: 正本設計書 (`docs/設計書/Current/`) への逆同期**
  - `docs/設計書/Current/エージェント設計書.md` のサブエージェント定義仕様（フロントマター `tools:` 記述、`default_model` 廃止と呼び出し側指定、`browser` 委譲責務、`qa-engineer` 事後境界検証）を最新化する。
  - 必要に応じて `AI駆動システム開発フェーズ定義書.md` / `レビューシステム設計書.md` へリリース前スモークゲートおよび `wf_parallel_build.py` ワークスペース仕様を反映する。

- [ ] **T5-2: 3重監査の実施と合格確認**
  - `dev-doc-reviewer`：設計書間の整合性・相対パス規約（`[INV-10]`）・Mermaid 安全構文を検証する。
  - `dev-review-code`：`harness_guard.py --all --self-check` および全変更コード品質監査（`CLEAN`）を確認する。
  - `dev-review-system`：本番リリース基準・セキュリティ・テスト完全性（`RELEASE APPROVED`）を確認する。

---

## 3. 完了判定条件（Exit Criteria）

- `docs/設計書/Current/` の関連正本設計書が `v3.1.4` 実装と完全に同期していること。
- 3重監査（`dev-doc-reviewer` / `dev-review-code` / `dev-review-system`）がすべて合格していること。
