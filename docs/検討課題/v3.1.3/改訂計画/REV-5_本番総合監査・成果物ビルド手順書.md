# REV-5: 本番総合監査・成果物ビルド手順書 (v3.1.3)

- **改訂依頼番号**: `v3.1.3` (`PLAN-V313-001`)
- **フェーズ**: `REV-5` (6段階標準改訂パイプライン 第5段階)
- **親計画書**: [00_v3.1.3改訂基本計画書.md](./00_v3.1.3改訂基本計画書.md)
- **前フェーズ**: [REV-4_実機検証・ユーザーレビュー・改修手順書.md](./REV-4_実機検証・ユーザーレビュー・改修手順書.md)

---

## 1. フェーズ目的

`REV-4` 承認後、`docs/設計書/Current/` 配下の関連正本設計書へ `v3.1.3` 改訂内容を逆同期し、ドキュメント相互整合性監査（`dev-doc-reviewer`）、コード品質レビュー（`dev-review-code`）、およびシステム総合レビュー（`dev-review-system`）を通過する。

---

## 2. 実施タスクリスト

- [ ] **T5-1: 正本設計書 (`docs/設計書/Current/`) への差分反映 (`architect` 委譲)**
  - `ProfileA詳細設計書.md`: `--no-allow-unauthenticated` 強制・`allUsers` 排除、`PyJWT[crypto]` 依存、IAP JWK (`certs_url`)・`iss` 検証、FE エラーバナー指針を反映する。
  - `レビューシステム設計書.md`: `dev-review-system` の Profile A 監査項目強化を反映する。
  - `エージェント設計書.md`: `ui-designer` のエラー表示指針および `REV-6` 文書改訂手順を反映する。

- [ ] **T5-2: 3重レビューゲート通過 (`qa-engineer` 委譲)**
  - `dev-doc-reviewer`: `docs/設計書/Current/` の相互整合性・相対パス規約を検証。
  - `dev-review-code`: 変更コード全域の品質・行数制限・Hard Gate 準拠を確認（`CLEAN`）。
  - `dev-review-system`: セキュリティ・平文シークレット排除・実行証跡を確認（`RELEASE APPROVED`）。

---

## 3. 完了判定条件（Exit Criteria）

- `dev-review-code` が `CLEAN`、`dev-review-system` が `RELEASE APPROVED` であること。
- `harness_guard.py --all --self-check` が違反 0 件で PASS すること。
