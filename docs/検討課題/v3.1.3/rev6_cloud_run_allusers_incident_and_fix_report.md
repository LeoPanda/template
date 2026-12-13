# REV-6 Cloud Run デプロイ時 `allUsers` 権限付与問題・原因分析および是正レポート

- **起票日**: 2026-12-13
- **対象プラグイン**: `system-dev-pipeline` V3.1.2 (Profile A: Cloud Run + Litestream + SQLite WAL + IAP)
- **ステータス**: ワークスペース正本修正・テスト検証・グローバル環境反映完了

---

## 1. 概要・発生事象

Profile A 構成のシステムにおいて、初期構築後や改訂サイクル（`REV-6` 等）で Cloud Run へ本番再デプロイを実行した際、Cloud Run サービスの IAM ポリシーに `allUsers`（`roles/run.invoker`）権限が付与（または再付与）されてしまう問題が発生していた。

IAP（Identity-Aware Proxy）による認証・アクセス制御を前提とする Profile A 環境において `allUsers` が付与されると、IAP を経由しない直接アクセス（`.run.app` URL 直叩き等）を IAM 層で遮断できなくなるため、セキュリティ上の重大なリスクとなる。

---

## 2. 根本原因と発症メカニズム

### 2.1 直接原因: デプロイ手順テンプレートへの `--allow-unauthenticated` ハードコード
- [本番適用作業手順書.md](../../../.agents/plugins/system-dev-pipeline/templates/本番適用作業手順書.md#L266-L289) の `gcloud run deploy app` コマンド例に `--allow-unauthenticated` がハードコードされていた（また非対話ガードレール用の `--quiet` も欠落していた）。
- このテンプレートをコピーして生成された各プロジェクトの `docs/plans/本番適用作業手順書.md` に従って初回デプロイや `REV-6` / `dev-db-overwrite` での再デプロイを行うと、`gcloud run deploy` が毎回 IAM ポリシーへ `member: allUsers` / `role: roles/run.invoker` を自動付与してしまう。

### 2.2 構造的原因: REV-6 プロセスおよび計画スケルトンでの検証欠落
- [システム改訂運用基準書.md](../../../.agents/plugins/system-dev-pipeline/templates/システム改訂運用基準書.md) および [state_revision.py](../../../.agents/plugins/system-dev-pipeline/scripts/state_revision.py) が自動生成する改訂計画書の `REV-6` 工程に、Cloud Run 再デプロイ時の `--no-allow-unauthenticated` 強制と、デプロイ直後の `gcloud run services get-iam-policy` による `allUsers` ゼロ確認がチェック項目として定義されていなかった。

### 2.3 防御層の欠落: 物理フックおよび監査・リリーススキルの抜け
- PreToolUse フック [cli_safety_guard.py](../../../.agents/plugins/system-dev-pipeline/hooks/cli_safety_guard.py) は `2>/dev/null` のみをブロック対象としており、`gcloud run deploy --allow-unauthenticated` や `gcloud run ... add-iam-policy-binding ... --member=allUsers` を実行直前に物理遮断できていなかった。
- `dev-phase7-release`、`dev-db-overwrite`、`dev-review-system` の各スキルにも、`--allow-unauthenticated` の厳格禁止と `--no-allow-unauthenticated` の必須指定が明記されていなかった。

---

## 3. 実施した修正内容（多層防御）

再発をテンプレート・プロセス・実行時フック・監査・テストの多層で防止するため、以下の修正を実施した。

1. **本番適用作業手順書テンプレートの是正**
   - [本番適用作業手順書.md](../../../.agents/plugins/system-dev-pipeline/templates/本番適用作業手順書.md#L266-L300)
   - `gcloud run deploy app` の `--allow-unauthenticated` を **`--no-allow-unauthenticated --quiet`** に変更し、`--allow-unauthenticated` 厳格禁止の注記を追加。
   - デプロイ直後に `gcloud run services get-iam-policy` で `allUsers` 非付与を検証する手順と、万一残存していた場合に `remove-iam-policy-binding` で即時剥奪する手順を追記。
   - セクション 5.5（GCP Cloud Run IAP 設定）に、初回・改訂再デプロイ（REV-6 等）を問わず `--no-allow-unauthenticated` を指定する旨を明記。

2. **PreToolUse 物理ガードレール (`cli_safety_guard.py`) の強化**
   - [cli_safety_guard.py](../../../.agents/plugins/system-dev-pipeline/hooks/cli_safety_guard.py#L7-L59)
   - `gcloud ... run deploy` に `--allow-unauthenticated` が含まれる場合、および `gcloud ... run ... add-iam-policy-binding` に `--member=allUsers` が含まれる場合を `[INV-06]` 違反として `decision: "deny"` で物理遮断。
   - 誤爆防止のため、`--no-allow-unauthenticated` の指定および `remove-iam-policy-binding ... --member="allUsers"`（権限削除）は `allow` するよう境界条件を配慮。

3. **改訂運用基準書および `state_revision.py`（正本・スケルトン）の更新**
   - [システム改訂運用基準書.md](../../../.agents/plugins/system-dev-pipeline/templates/システム改訂運用基準書.md#L90-L103): `REV-5` に `--no-allow-unauthenticated` 設定確認を、`REV-6` に `--no-allow-unauthenticated --quiet` 厳守と `get-iam-policy` による `allUsers` 0 件検証を追記。
   - [state_revision.py](../../../.agents/plugins/system-dev-pipeline/scripts/state_revision.py#L72-L74) および [skeletons/common/scripts/state_revision.py](../../../.agents/plugins/system-dev-pipeline/skeletons/common/scripts/state_revision.py#L72-L74): `REV-6` チェックリストに `(Profile A) Cloud Run 本番デプロイ時 --no-allow-unauthenticated --quiet 厳守 & get-iam-policy で allUsers 非付与確認` を追加し、両ファイルを完全同期。

4. **リリース・DB上書き・システム総合レビュースキルおよび報告書テンプレートの更新**
   - [dev-phase7-release/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase7-release/SKILL.md#L44-L55): `--allow-unauthenticated` 厳格禁止、`--no-allow-unauthenticated --quiet` 必須、`get-iam-policy` による `allUsers` 0 件確認と残存時剥奪を明記。
   - [dev-db-overwrite/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-db-overwrite/SKILL.md#L40-L50): Cloud Run デプロイ時の `--no-allow-unauthenticated --quiet` 必須と `get-iam-policy` による `AllUsers` 除外検証を明記。
   - [dev-review-system/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-review-system/SKILL.md#L55-L56): Profile A 監査項目に `--allow-unauthenticated` 排除・`--no-allow-unauthenticated` 明示の確認を追加。
   - [システム総合レビュー結果報告書.md.template](../../../.agents/plugins/system-dev-pipeline/templates/システム総合レビュー結果報告書.md.template#L23): セキュリティ・権限欄に `--no-allow-unauthenticated` 徹底・`AllUsers` 排除確認を明記。

5. **自動テストの追加**
   - [test_hooks.py](../../../tests/test_hooks.py#L143-L176): `cli_safety_guard.py` の Cloud Run `allUsers` 遮断／許可判定テスト、および `本番適用作業手順書.md` のフラグ検証テストを追加。

---

## 4. 検証およびグローバル反映結果

- **単体テスト (`tests/test_hooks.py`, `tests/test_v312_harness_and_notations.py`, `tests/test_v312_workflows_and_metrics.py`)**: **19 tests OK**
- **スケルトン同期検証**:
  - `diff -u`（`scripts/state_revision.py` vs `skeletons/common/scripts/state_revision.py`）: **差分 0 (exit 0)**
  - `test_req_nf_312_04_state_compat_v311_and_skeleton_sync`: **1 test OK**
- **規約ゲート (`harness_guard.py --file`)**: `cli_safety_guard.py` および `本番適用作業手順書.md` いずれも **規約違反 0 件 (exit 0)**
- **グローバル環境への反映 (`sync_pipeline.sh --deploy`)**: 実行完了、再診断レポート **`🎉 判定結果: [SYNCED]`**（ドリフト・残骸 0 件）を確認済み。

---

## 5. 既存プロジェクト向けの留意事項

- すでに旧テンプレートから生成された個別プロジェクトの `docs/plans/本番適用作業手順書.md` 内に `--allow-unauthenticated` が残存している場合は、次回デプロイ（`REV-6` 等）前に `--no-allow-unauthenticated --quiet` へ更新すること。
- 万一手順書が未更新のままコマンドが実行されそうになった場合でも、グローバル反映済みの `cli_safety_guard.py` が PreToolUse 段階で実行を物理ブロックする。
