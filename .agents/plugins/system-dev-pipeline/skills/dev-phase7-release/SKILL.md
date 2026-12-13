---
name: dev-phase7-release
description: "PHASE 7 本番リリースフェーズ。システム総合レビュー (dev-review-system) の合格確認、本番適用作業手順書の生成、本番デプロイ実行、Litestream同期監視、セキュリティ設定の検証を行う。"
---

# PHASE 7: 本番環境へのリリースと検証

- **主担当エージェント**: 👑 プロジェクトコンダクター (`conductor`) (Model: `pro`)（デプロイ統括・専任実行）
- **システム総合レビュー担当**: 🛡️ 品質・テスト & 監査・QAスペシャリスト (`qa-engineer`) (Model: `pro`)
- **承認ゲート**: システム総合レビュー合格 (`RELEASE APPROVED`) ＋ ユーザー明示的承認必須
- **【最重要】Stage/Phase 境界の厳格遵守**:
  ユーザーから「終端処理」「クローズ」「テスト完了」等の語句を伴う指示があっても、本フェーズ（PHASE 7 本番デプロイ）および PHASE 8（GitHub push / タグ公開）などの外部影響・不可逆操作をユーザーの明示的指示・承認なしに先走って実行してはなりません。必ず各承認ゲートを順守してください。

完成したシステムを本番環境へ安全にデプロイし、セキュリティ設定および稼働状態を自動検証してください。

---

## 作業手順

### 1. 本番適用作業手順書の作成
- プラグインの `templates/本番適用作業手順書.md` を `docs/plans/本番適用作業手順書.md` にコピー・配置してください。
- 本プロジェクトのプロジェクトID、アプリケーションID、使用するクラウドサービス、リージョン、コンテナ構成を手順書に反映させてください。
- **本番環境変数とモック完全排除**:
  - 本番ビルド環境変数として `VITE_ENABLE_MOCK=false` が確実に注入され、MSWが動作しない構成になっていることを明記してください。
- **ロールバック手順の具体化**:
  障害発生時の切り戻しコマンドを必ず記載してください：
  - クラウドサービスのリビジョンロールバック（例: `gcloud run services update-traffic ...`）
  - Alembic DBマイグレーション切り戻し（`alembic downgrade -1` または特定リビジョンへのダウングレード）
  - Profile Aの場合: LitestreamによるGCS/S3バックアップからのSQLite DB復元手順（`litestream restore -o /data/app.db gs://...`）

### 2. システム総合レビュー (`dev-review-system`) ゲートの通過確認
- 手順書作成後、コンダクターは 🛡️ `qa-engineer` に `dev-review-system` を委譲します。
- 🛡️ `qa-engineer` は平文シークレットゼロ、本番モック排除二重防御 (`VITE_ENABLE_MOCK=false`)、Profile A の正規スーパーバイザー起動保証 (`exec litestream replicate -config ... -exec "<cmd>"` / `litestream run` 排除)、非root実行、起動時Alembic保証、内部ヘルスチェック (`/api/health?deep=true`, `/api/internal/litestream`)、IAM/IAPポリシー、ロールバック手順の完全性を監査し、`docs/plans/システム総合レビュー結果報告書.md` を出力します。
- **進行前提条件**:
  - 判定が **`RELEASE APPROVED`** であることを確認してください。
  - `RELEASE BLOCKED` の場合はデプロイを即時停止し、指摘されたセキュリティ・稼働課題を解消するまで進行してはなりません。

### 3. ユーザーによる本番適用手順書の確認（承認ゲート）
- 本番適用手順書およびシステム総合レビュー結果報告書をユーザーに提示し、最終確認・明示的承認を得てください。
- 判定合格時、コンダクターは `python3 scripts/state_manager.py record-review --type system --verdict "RELEASE APPROVED"` を記録し、ユーザー承認後に `python3 scripts/state_manager.py record-approval --phase PHASE_7` を実行してデプロイへ進みます。

### 4. 本番リリースの実行（コンダクター専任）
- `docs/plans/本番適用作業手順書.md` に従って、コンダクターが責任を持って本番環境へのビルド・デプロイを実行します（サブエージェントへのデプロイ委譲は禁止）。
- **【重要】クラウドCLI実行時の非対話ガードレール**:
  - `gcloud` コマンド（`builds submit`, `run deploy`, `iap`, `storage`, `services proxy` 等）を実行する際は、確認プロンプト待ちによるバックグラウンド・ハングを防ぐため、**必ず `--quiet`（`-q`）フラグを付与**してください。
  - Cloud Run デプロイ（`gcloud run deploy`）時は、`allUsers` (`roles/run.invoker`) の自動付与を防ぐため **`--allow-unauthenticated` を厳格禁止**とし、必ず **`--no-allow-unauthenticated --quiet`** を明示してください。
  - エラー原因やプロンプトが不可視化されるため、**`2>/dev/null` による標準エラー出力の破棄は厳禁**とします。
  - コマンドがバックグラウンドタスクへ移行し、ターンを終了して完了通知（Reactive Wakeup）を待つ場合は、必ず `schedule` ツール（`DurationSeconds=60`, `TimerCondition="<task-id>"`）でタイムアウト監視タイマーを設定してからターンを終了してください。

### 5. 本番環境セキュリティ・稼働設定の検証（🛡️ qa-engineer 連携）
- デプロイ後、セキュリティおよび内部監視エンドポイントを自動検証してください：
  1. 認証の `IAM` および `IAP` が双方有効化されているか（Profile A）。
  2. Context-aware アクセスポリシー画面にて `Principal` 列に対象アクセスユーザー（メールアドレス）が正しく付与されているか。
  3. `AllUsers` アクセス権が適切に削除されているか（`gcloud run services get-iam-policy <SERVICE> --region=<REGION> --format=json` で `allUsers` が 0 件であることを確認し、万一残存している場合は `gcloud run services remove-iam-policy-binding ... --member="allUsers" --role="roles/run.invoker" --quiet` で即時剥奪する）。
  4. 内部監視エンドポイント `/api/health?deep=true` および `/api/internal/litestream` への疎通確認。
  5. Litestream の初回レプリケーション完了および同期ラグの正常性確認。
- 本番公開URLでの画面疎通テストおよび主要機能の動作検証を実施してください。

### 6. 状態更新と報告
- 本番URL、リビジョンID、Litestream同期状態、セキュリティ監査結果を確認し、`python3 scripts/state_manager.py set-phase PHASE_8_EVOLUTION` を実行してユーザーへ本番稼働確認の承認を要請してください。定期監視が必要な場合は `automation`（`sidecar.json` / `schedule`）を設定してください。
