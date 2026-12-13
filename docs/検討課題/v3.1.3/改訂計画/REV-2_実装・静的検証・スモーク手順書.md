# REV-2: 実装・静的検証・スモーク手順書 (v3.1.3)

- **改訂依頼番号**: `v3.1.3` (`PLAN-V313-001`)
- **フェーズ**: `REV-2` (6段階標準改訂パイプライン 第2段階)
- **親計画書**: [00_v3.1.3改訂基本計画書.md](./00_v3.1.3改訂基本計画書.md)
- **前フェーズ**: [REV-1_要件・設計・契約フィクスチャ精査手順書.md](./REV-1_要件・設計・契約フィクスチャ精査手順書.md)

---

## 1. フェーズ目的

`v3.1.3` の差分要件（`[REQ-F-313-02]`〜`04`, `[REQ-NF-313-01]`）をワークスペース正本・スケルトン・スキル・エージェント定義へ実装し、`state_revision.py` スケルトン同期と版数統一を完了する（`[REQ-F-313-01]` の `allUsers` 是正はワークツリー適用済みの状態を維持・検証する）。

---

## 2. 実施タスクリスト

- [ ] **T2-1: Profile A スケルトン IAP JWT 検証是正 (`[REQ-F-313-02]`)**
  - `.agents/plugins/system-dev-pipeline/skeletons/profile-a/backend/requirements.txt` に `PyJWT[crypto]>=2.8.0` を追加する。
  - `.agents/plugins/system-dev-pipeline/skeletons/profile-a/backend/core/auth.py` の `id_token.verify_token` に `certs_url="https://www.gstatic.com/iap/verify/public_key-jwk"` および `iss == "https://cloud.google.com/iap"` 検証を追加する。
  - `.agents/plugins/system-dev-pipeline/skeletons/profile-a/backend/tests/test_auth_iap.py` を新設し、ES256 署名済み JWT＋JWK による正常系・不正 `iss` 異常系・ヘッダー欠落異常系を実装する。

- [ ] **T2-2: システム総合レビューゲート強化 (`[REQ-F-313-02]`)**
  - `.agents/plugins/system-dev-pipeline/skills/dev-review-system/SKILL.md` および `templates/システム総合レビュー結果報告書.md.template` に、`PyJWT[crypto]` 依存確認および ES256/JWK 正常系テスト必須化を追記する。

- [ ] **T2-3: UI デザイナーエラー表示指針の標準化 (`[REQ-F-313-03]`)**
  - `.agents/plugins/system-dev-pipeline/agents/ui-designer.md` に、初期データ取得等の API 失敗時の `.catch(console.error)` 握りつぶし・空リスト描画禁止、および明示的エラーバナー／リトライ UI 表示指針を追加する。

- [ ] **T2-4: REV-6 文書改訂標準化とスケルトン同期 (`[REQ-F-313-04]`, `[REQ-NF-313-01]`)**
  - `templates/システム改訂運用基準書.md`、`scripts/state_revision.py`（および `skeletons/common/scripts/state_revision.py`）、`skills/dev-git-release/SKILL.md` に GitHub push 前 `README.md` / `CHANGELOG.md` 更新手順を追加する。
  - `plugin.json` および `PIPELINE_MANIFEST.json` のバージョンを `3.1.3` に統一する。

---

## 3. 完了判定条件（Exit Criteria）

- `scripts/state_revision.py` と `skeletons/common/scripts/state_revision.py` の `diff -u` が差分 0 であること。
- `harness_guard.py --all --self-check` で BLOCK 違反 0 件であること。
