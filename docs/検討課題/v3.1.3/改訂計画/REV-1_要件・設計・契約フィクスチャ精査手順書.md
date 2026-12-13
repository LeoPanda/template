# REV-1: 要件・設計・契約フィクスチャ精査手順書 (v3.1.3)

- **改訂依頼番号**: `v3.1.3` (`PLAN-V313-001`)
- **フェーズ**: `REV-1` (6段階標準改訂パイプライン 第1段階)
- **親計画書**: [00_v3.1.3改訂基本計画書.md](./00_v3.1.3改訂基本計画書.md)
- **親検討文書**:
  - [rev6_cloud_run_allusers_incident_and_fix_report.md](../rev6_cloud_run_allusers_incident_and_fix_report.md)
  - [v2.1.1_iap_jwt_incident_and_pipeline_fix_report.md](../v2.1.1_iap_jwt_incident_and_pipeline_fix_report.md)

---

## 1. フェーズ目的

`v3.1.3` バグ対応改訂を起票し、`.env` の `APP_VERSION=3.1.3` 更新、既適用済みの `allUsers` 権限付与防止措置の改訂記録統合、IAP JWT (ES256 / JWK) 検証 401 障害の是正要件、FE エラー表示指針、および `REV-6` 文書改訂標準化要件（`[REQ-F-313-01]`〜`04`, `[REQ-NF-313-01]`）を確定する。

---

## 2. 実施タスクリスト

- [x] **T1-1: バージョン更新と改訂起票**
  - `.env` の `APP_VERSION` を `3.1.3` へ更新する。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py start-revision --id PLAN-V313-001 --title "..."` を実行し、`revision/PLAN-V313-001` ブランチおよび `REV_1` 状態へ遷移する。

- [x] **T1-2: インシデントレポート精査と差分要件確定**
  - `rev6_cloud_run_allusers_incident_and_fix_report.md` の既適用内容（9ファイル＋`tests/test_hooks.py`）を `[REQ-F-313-01]` として整理する。
  - `v2.1.1_iap_jwt_incident_and_pipeline_fix_report.md` の推奨是正4項目を `[REQ-F-313-02]`・`[REQ-F-313-03]` として確定する。
  - `REV-6` GitHub push 前の `README.md` / `CHANGELOG.md` 改訂手順標準化を `[REQ-F-313-04]` として確定する。

- [x] **T1-3: 改訂計画ドキュメント一式の配置**
  - `docs/検討課題/v3.1.3/改訂計画/` 配下に `00_v3.1.3改訂基本計画書.md` および `REV-1`〜`REV-6` 手順書を配置する。

---

## 3. 完了判定条件（Exit Criteria）

- `.env` が `APP_VERSION=3.1.3` であること。
- `project_state.json` が `ACTIVE` (`PLAN-V313-001`) であること。
- `docs/検討課題/v3.1.3/改訂計画/` 配下に全7ファイルが相対パス規約・Mermaid 安全規約準拠で配置されていること。
