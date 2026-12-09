---
name: dev-phase8-rules
description: "PHASE 8 メトリクス集計、標準化知見原票 (CLAIM-*.md) の Knowledge Hub 投函、3段階意味的整合性監査、ask_question 承認による Local Overlay 即時再生成、Git本番リリース、および改訂運用ルールの適用を行うスキル。"
---

# PHASE 8: メトリクス集計・Knowledge Hub 知見昇格と改訂管理体制への移行

- **主担当エージェント**: 👑 プロジェクトコンダクター (`conductor`) (Model: `pro`)
- **連携スキル / ツール**:
  - 📊 `dev-metrics-collector` (定量測定・総合健全性レポート)
  - 🧹 `wiki-compactor` (Wiki枝刈り・原票クラスタリング・Overlay圧縮)
  - 💡 `wiki-proposer` (標準化知見原票 `CLAIM-*.md` 起案・Knowledge Hub 投函)
  - 🛡️ `qa-engineer` (Semantic Auditor: 3段階意味的整合性監査・新4大関門)
  - 🔄 `scripts/pipeline-reconciler.sh` (Local Overlay クリーン再生成・状態管理)
  - ⚙️ `dev-git-release` (GitHub本番リリース・ブランチ刷新)
- **承認ゲート**: 👤 `ask_question` モーダルによる知見昇格・競合裁定の明示的承認必須

本番リリースが完了したシステムに対し、メトリクス集計、Central Knowledge Hub を介した知見昇格、GitHub本番リリース、および改訂作業ルールを適用してください。

---

## 作業手順

### 1. 定量メトリクス集計と総合健全性診断 (`dev-metrics-collector`)
- 以下のコマンドを実行して定量メトリクスを機械集計し、`metrics/development-metrics-summary.json` および `metrics/system_health_report.md` を生成してプロジェクト総合グレード (Grade S〜Critical) を報告します：
  ```bash
  PLUGIN_DIR="$([ -d "./.agents/plugins/system-dev-pipeline" ] && echo "./.agents/plugins/system-dev-pipeline" || echo "${HOME}/.gemini/config/plugins/system-dev-pipeline")"
  python3 "${PLUGIN_DIR}/skills/dev-metrics-collector/scripts/metrics_collector.py" --all --sync-state
  ```

### 2. Wiki整理と標準化知見原票の起案・Inbox投函 (`wiki-compactor` & `wiki-proposer`)
1. `wiki-compactor` を実行し、`./wiki/patterns/` の重複統合・アーカイブ、および `~/.gemini/knowledge-hub/inbox/` の事前原票クラスタリングを行います。
2. `wiki-proposer` を実行し、`./wiki/patterns/universal/` の Tier 2 知見から固有名詞と履歴IDを排除した **標準化知見原票（`CLAIM-{YYYYMMDD}-{SLUG}-{PAT_ID}.md`）** を生成し、`./promotions/` および `~/.gemini/knowledge-hub/inbox/` へ投函します（`.patch` や個別 `PURPOSE.md` は生成しません）。
3. 提案一覧を `./TEMPLATE_PROMOTIONS.md` に記録します。

### 3. 3段階意味的整合性監査（新・複合検証ゲート）の実行
🛡️ `qa-engineer`（Semantic Auditor）へ投函された原票の3段階監査（4大関門）を委譲します：
- **New Gate 1 (Invariants)**: `rules/AGENTS.md` のコア不変原則（`INV-01`〜`INV-10`）への違反が 0 件であること（違反時は即座に `pipeline-reconciler.sh --reject-claim` で `rejected/` へ移動）。
- **New Gate 2 (4分類相互矛盾監査)**: 既存 Core / Overlay / 他原票との関係を `EQUIVALENT`（重複）、`SUBSUMPTION`（包含統合）、`SCOPED_BRANCH`（条件分岐）、`TRUE_CONTRADICTION`（真の矛盾）で判定。
- **New Gate 3 (過剰適合排除 & アンカー実在)**: 固有名詞混入ゼロ、統合先ファイル・セクション見出しの実在確認。
- **New Gate 4 (純度 & 絶対行数・バイトバジェット)**: `pipeline-reconciler.sh --audit-budget` による履歴ID混入ゼロ・行数および 20KB/23.5KB バイト上限遵守確認。
- ※ なお、`automation`（`sidecar.json` / `schedule`）によるバックグラウンド定期起動時は人間入力待ちを行わず、`pending_approval/REVIEW-*.md` に監査結果を出力して通知終了します。

### 4. `ask_question` モーダル承認ゲートと Local Overlay クリーン再生成
対話セッション中（インライン起動時）、コンダクターは `./TEMPLATE_PROMOTIONS.md` と統合プレビューを提示し、**`ask_question` ツール（選択式UIモーダル）** でユーザーの決裁を仰ぎます：
1. **通常の監査 PASS 時**:
   - `(Recommended) 承認して Local Overlay へ即時反映する` / `今回は保留する` / `棄却（rejected へ移動）する`
2. **矛盾・重複検出時（`TRUE_CONTRADICTION` 等）**:
   - `(Recommended) 適用スコープ条件（対象Profile等）を分岐させて両立させる` / `新知見で上書きする` / `既存ルールを維持し棄却する`
3. **承認後の反映ルーティング（Immutable Core 保護）**:
   - **`GLOBAL_PLUGIN` モード（通常案件）**: 公式プラグイン（Immutable Core）は1バイトも書き換えず、`pipeline-reconciler.sh --activate-claim <CLAIM>` を実行して `active_claims/` へ登録し、`~/.gemini/config/rules/LOCAL_FEEDBACK_RULES.md`（原本: `~/.gemini/knowledge-hub/overlay/LOCAL_FEEDBACK_RULES.md`、上限80行 / 23.5KB）をクリーン再生成します。これにより次案件から即座に知見が有効化されます。
   - **`LOCAL_STANDALONE` モード（パイプライン正本改訂時）**: ローカルの `.agents/plugins/system-dev-pipeline/` へインプレース統合し、`PIPELINE_MANIFEST.json` と `FEEDBACK_LEDGER.md` を更新します。

### 5. GitHub本番リリースおよび開発ブランチ刷新 (`dev-git-release`)
- コンダクター専任で `dev-git-release` を実行し、`main` ブランチへの Squash Merge、バージョンタグ付与、Push、および新規 `feature` ブランチの再作成を行います。

### 6. システム改訂運用基準書の確認と改訂管理体制への移行
- `docs/システム改訂運用基準書.md` を確認し、標準改訂フェーズ（`REV-1`〜`REV-6`）に基づく運用体制へ移行します。
- **操作パス監視と自律昇格 (Elevation)**:
  コンテンツ制作等の非開発モード運用時であっても、システム本体コード領域のファイル変更が試行された場合は `start-revision` を自律実行し、改訂パイプラインへ自動昇格します。
- **改訂サイクル完了時の 5大 Invariants Gate**:
  以降の機能改訂完了時（`complete-revision` 実行時）、コンダクターは `state_manager.py complete-revision` の Invariants Gate（成果物実在、メトリクス算出済み、未処理知見ゼロ、**REV-4 ユーザー実機レビュー承認**、**qa_runtime_evidence.json 検証**）を機械検証し、未達時は自動遮断されます。
- `python3 scripts/state_manager.py set-phase PRODUCTION_ACTIVE` を実行してステータスを本番稼働中へ更新し、改訂管理体制への移行を完了してください。
