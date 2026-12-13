# REV-4: 実機検証・ユーザーレビュー・改修手順書 (v3.1.3)

- **改訂依頼番号**: `v3.1.3` (`PLAN-V313-001`)
- **フェーズ**: `REV-4` (6段階標準改訂パイプライン 第4段階)
- **親計画書**: [00_v3.1.3改訂基本計画書.md](./00_v3.1.3改訂基本計画書.md)
- **前フェーズ**: [REV-3_テスト・自動検証・Readinessゲート手順書.md](./REV-3_テスト・自動検証・Readinessゲート手順書.md)

---

## 1. フェーズ目的

`REV-1`〜`REV-3` で策定・実装・自動検証した `v3.1.3` の改訂内容（既適用の `allUsers` 是正、IAP JWT 401 根治、FE エラー表示指針、REV-6 文書改訂標準化）について、ユーザーの実機・内容確認および承認（`record-approval --phase REV_4`）を取得する。

---

## 2. 実施タスクリスト

- [ ] **T4-1: 変更内容・検証結果サマリの提示**
  - 作成した改訂計画書一式、変更ファイル一覧、自動テスト・Hard Gate・Live Probe 結果をユーザーへ提示する。

- [ ] **T4-2: 対話的改修ループ（指摘時のみ）**
  - ユーザーからの修正要望・追加指摘があれば即座に反映し、回帰テストを再実行する。

- [ ] **T4-3: ユーザー実機レビュー承認の記録**
  - ユーザー承認取得後、`python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py record-approval --phase REV_4` を実行する。

---

## 3. 完了判定条件（Exit Criteria）

- `project_state.json` の `revisions.rev_phases.REV_4.approved` が `true` であること。
