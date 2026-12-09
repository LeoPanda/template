# Antigravity 新機能導入評価レポート

- 作成日: 2026-12-08
- 対象: `system-dev-pipeline` V3.1.1 ➔ v3.1.2 検討用
- 参照:
  - [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md)
  - [plugin.json](../../../.agents/plugins/system-dev-pipeline/plugin.json)
  - [エージェント設計書.md](../../設計書/Current/エージェント設計書.md)

本プロジェクト（`system-dev-pipeline` V3.1.1）の現状アーキテクチャ（5大エージェント協調モデル・Hard Gate・Target Brief・OPT-2/3/4）および Antigravity 最新リリース（v2.31〜v2.39）の公式仕様を踏まえ、**トークン抑制・精度向上・開発効率化**の3軸で取り入れるべき新機能と Pros / Cons を評価する。

---

## 1. エグゼクティブサマリ（推奨採用マトリクス）

結論として、話題の **Swarm モード** は「局所的な並列作業向けの条件付き採用」に留め、本パイプラインの中核には **Dynamic Workflows（`run_workflow`）** と **Portable `hooks.json`（Plugins 1.1.0）**、および **Orchestrator（マルチモデル Plan-Execute）** を優先導入するのが最も合理的である。

| Antigravity 新機能 | 推奨度 | トークン抑制 | 精度向上 | 効率化 | 本プロジェクトでの主な適用先 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **① Dynamic Workflows (`run_workflow`)** | ★★★ 最優先 | ◎ | ◎ | ◎ | `PHASE 4 / REV-2` 並列実装、`PHASE 5.5 / 6` 並列監査・修正ループ |
| **② Plugins 1.1.0 & `hooks.json`** | ★★★ 最優先 | ◎ | ◎ | ○ | `harness_guard.py`・`HG-011` 自律昇格・直接編集禁止の**物理強制** |
| **③ Orchestrator (Plan-Execute)** | ★★☆ 推奨 | ◎ | ○ | ◎ | `conductor` の計画（上位モデル）と定型実行（軽量モデル）の分離 |
| **④ Swarm モード & 共通ボード (`/swarm`)** | ★☆☆ 条件付き | △〜× | ○ | ◎ | 大規模マルチパッケージ修復・BE/FE 密結合探索など**局所利用限定** |
| **⑤ OpenTelemetry / Fork+Worktree** | ★☆☆ 中期 | ○ | ○ | ○ | `metrics_collector.py` の計測高度化、設計A/B検証・リスク分離 |

---

## 2. 機能別詳細評価（Pros / Cons と適合性）

### ① Dynamic Workflows（`run_workflow` / `/run-workflow`）【最優先推奨】
Python スクリプトで `agent()`, `parallel()`, `pipeline()`, `phase()`, `call_tool()`, `trajectory()` を記述し、マルチエージェントの制御フローをコード駆動で実行する機能である。

- **本プロジェクトとの親和性**:
  - `agent(type_name="backend-engineer", ...)` のように**既存の5大カスタムエージェント定義をそのまま呼び出せる**ため、V3.1.1 の最小権限原則（`INV-02`）と完全に両立する。
  - `schema={...}`（JSON Schema）で返却形式を強制できるため、Target Brief による委譲・結果集約が機械的に安定する。
- **Pros**:
  - **トークン消費の大幅削減**: 各エージェントは独立した会話で動き、調査ログやファイル読込内容はメイン（`conductor`）のコンテキストを一切汚染しない。さらに単純タスクは `model="flash"` / `"flash_lite"` に逃がせる。
  - **決定論的な品質制御**: 「RTM 欠損抽出 ➔ 要件単位で `parallel()` 実装 ➔ `qa-engineer` で検証 ➔ NG 項目のみ修正」といったパイプラインを LLM の判断揺れに頼らず Python コードで再現可能。
  - **再利用性**: 検証済みのワークフローを `ScriptPath` としてプラグイン内に保存し、全プロジェクトで共通利用可能。
- **Cons**:
  - **Fail-Fast による巻き添えキャンセル**: `parallel()` 内で1エージェントが失敗すると他の並列エージェントもキャンセルされる仕様のため、部分失敗を許容したい場合はスクリプト側で丁寧なエラー設計が必要。
  - **対話承認の不可**: ワークフロー内のエージェントからユーザー承認（`ask_question` 等）を求められないため、`REV-4` や `PHASE 8` の承認ゲート前後でワークフローを分割する必要がある。
  - **スクリプト承認のひと手間**: 権限プリセットが Turbo 以外の場合、実行前に毎回スクリプト承認プロンプトが入る。

---

### ② Agent Plugins 1.1.0 & ポータブル `hooks.json`（v2.38〜v2.39）【最優先推奨】
プラグイン内に `hooks.json` を同梱し、`PreToolUse` / `PostToolUse` / `PreInvocation` のタイミングでシェルスクリプトを自動インターセプト実行できる機能である。

- **本プロジェクトとの親和性**:
  - 現在 [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) で「プロンプト上の規約」として記載している禁止事項やガードレールを、**LLM のトークンを消費せずに機械強制**できる。
- **Pros**:
  - **ゼロ・トークンでの Hard Gate 物理強制**: `conductor` の `backend/` 直接編集遮断、`HG-011`（非開発モード時のコード編集検知による自律昇格）、`2>/dev/null` 禁止、ファイル編集直後の軽量 Linter / 行数チェック（`harness_guard.py`）を確実に実行可能。
  - **プロンプト圧縮効果**: 「やってはいけないこと」の長い注意書きをプロンプトからフックへ逃がすことで、毎ターンの入力トークン削減と遵守率 100% を両立。
  - **高い配布性**: [plugin.json](../../../.agents/plugins/system-dev-pipeline/plugin.json) と同じプラグインパッケージ内に同梱でき、各開発プロジェクトへそのまま展開可能。
- **Cons**:
  - **ツール実行レイテンシ増加**: フック内で重い処理（全量テスト等）を走らせると全アクションが鈍化する（対象パス・ツールを `matcher` で厳密に絞り、数秒以内のタイムアウト設定が必須）。
  - **誤検知時のブロッキングリスク**: `PreToolUse` の判定ロジックにバグがあると正当な作業まで遮断されるため、フック自体のユニットテストが不可欠。

---

### ③ Orchestrator（マルチモデル Plan-Execute 二層アーキテクチャ）【推奨】
高推論な計画モデル（Planner）が調査・設計判断・計画策定を行い、`exit_plan_mode` で高速・低コストな実行モデル（Executor）へ自動ハンドオフする仕組みである（判断が必要な時のみ `[plan review]` で Planner へ差し戻し）。

- **本プロジェクトとの親和性**:
  - 現状 [エージェント設計書.md](../../設計書/Current/エージェント設計書.md) では `conductor` を全ターン `pro` モデルで回しているが、定型的なコマンド実行・ファイル同期・`state_manager.py` 更新まで上位モデルを使うコストを大幅に圧縮できる。
- **Pros**:
  - **コスト・トークン効率と設計精度の両立**: 難しい意思決定は上位モデル、決定済み手順の遂行は高速モデルに自動分離され、レイテンシも短縮。
  - **既存 Target Brief 思想との好相性**: Planner がファイル・シンボル・検証コマンドを明記して渡す設計は、V3.1.1 の OPT-2（Target Brief）と方向性が完全一致。
- **Cons**:
  - **V3.1.1 規約（8.5節「高コンテキスト時の Plan Mode 切替抑制」）との衝突**: V3.1.1 ではコンテキスト 10 万トークン超での Plan Mode 切替によるプロンプトキャッシュ無効化（Cache Miss）を警戒して禁止している。Orchestrator を常用する場合、**フェーズ境界での `/compact` やセッション分割を前提としたキャッシュ運用ルールへの改訂**が必要。
  - **計画の曖昧さによる往復コスト**: Planner の指示が粗いと Executor が頻繁に `[plan review]` で差し戻し、かえってトークンと時間が増える。

---

### ④ Swarm モード & 共通メッセージボード（`/swarm`）【条件付き推奨】
Coordinator が名前付きワーカー群・`@verifier`・`@monitor` を起動し、共通メッセージボード上で `@mention` により自律協調させる機能である。待機中メンバーはトークン消費ゼロ（Sleep）、`workspace: "share"` / `"branch"` による作業コピー分離、`model` 動的切替に対応する。

- **本プロジェクトとの親和性**:
  - 複数パッケージにまたがるテスト一括修復（`PHASE 6`）や、フロント・バックエンド・DB の複数モジュールを同時探索・並列改修する局面では、Coordinator が全発言を中継するボトルネックを解消できる。
- **Pros**:
  - **自律的な並列協調と検証ループ**: ワーカー同士や `@verifier` がボード上で直接指摘・修正を回せるため、大規模な分割可能タスクのスループットが高い。
  - **優れた可視性と耐障害性**: Swarm UI の Overview / Graph パネルで進捗や依存関係が俯瞰でき、`@monitor` がデッドロック（Stall）を自動検知。クォータ枯渇時もワーカーを殺さず `model` 切替で継続可能。
- **Cons（本プロジェクトにとっての重大なリスク）**:
  - **トークン／クォータ消費が極めて激しい**: 公式ドキュメントでも *"Every worker is its own agent, so a swarm uses quota much faster than a single conversation"* と警告されており、公開ボードの履歴を複数エージェントが読む構造上、**トークン抑制という観点では逆行しやすい**。
  - **5大エージェントの権限分離（`INV-02`）との摩擦**: `swarm` で追加されるワーカーは汎用エージェントとして起動するため、`architect`（`run_command` 禁止）や `qa-engineer`（コード編集禁止）のようなツール制約を構造的に強制しにくい。
  - **Single Writer 原則・マージ負荷**: 複数ワーカーが並列に動くと `project_state.json` 競合リスクがあり、`workspace: "share"` を使うと最終的なブランチ統合・コンフリクト解消の責務が Coordinator に乗る。
  - **起動制約・プレビュー段階**: ユーザーによる明示的な `/swarm` 起動（またはスキルでの明示指定）が必要であり、日常的な小〜中規模改訂（`REV-1`〜`REV-6`）に常用すると過剰装備になる。

---

### ⑤ その他の注目アップデート（中期検討）
- **OpenTelemetry (OTel) トレース・ログ出力（v2.39.0）**:
  - **Pros**: トークン使用量・レイテンシ・エラーを標準形式で外部出力可能。現在 `transcript.jsonl` を独自解析している `metrics_collector.py` の精度・保守性を抜本改善できる。
  - **Cons**: 受け皿となるローカルコレクター／ログ保存先のセットアップが必要。
- **Conversation Forking + Git Worktree 分岐（v2.39.0）**:
  - **Pros**: 任意のターンから会話と Git Worktree を同時に分岐し、設計案の比較や破壊的リファクタリングを安全に試行できる。
  - **Cons**: Worktree のマージ・削除運用を誤るとディレクトリが散らかるため、`dev-git-*` スキル側での整理手順が必要。

---

## 3. 本プロジェクト（V3.1.1）への統合時に注意すべき構造的論点

1. **メトリクス計測（`metrics_collector.py`）の死角対策**:
   `run_workflow` や `/swarm` で起動されたエージェントは独立した会話として実行されるため、現行の `transcript.jsonl` 集計が子エージェントのトークン消費を取りこぼさないよう、集計対象の拡張（または OTel 連携）が必要である。
2. **「制御の再現性」は `run_workflow`、「探索・大規模並列修復」は `/swarm` と使い分ける**:
   定型化された `PHASE 1〜8` / `REV-1〜6` のパイプライン実行は **`run_workflow`（決定論的＋カスタムエージェント権限維持＋低トークン）** を標準とし、`/swarm` は「障害原因の多角的調査」「数十ファイルのテスト一括修復」など非定型・広域タスク向けのオプションスキルとして位置づけるのが最も安全である。
3. **V3.1.1 のキャッシュ保護規約（8.5節）のアップデート**:
   Orchestrator モードを正式サポートする場合、「Plan Mode 切替全面禁止」ではなく、「Orchestrator 利用時はフェーズ境界での `/compact` を必須とし、長大セッションのまま反復しない」という実態に即した規約へ見直す必要がある。

---

## 4. 推奨導入ロードマップ（次期改訂に向けた提案）

1. **Step 1（即効性・低リスク・効果最大）**:
   - `hooks.json` を `.agents/plugins/system-dev-pipeline/` に導入し、`PreToolUse` / `PostToolUse` で直接編集禁止・`HG-011` 自律昇格検知・`harness_guard.py` 軽量チェックをゼロ・トークン強制化。
   - `dev-review-code` / `dev-doc-reviewer` などの並列監査フェーズに **`run_workflow` スクリプト** を試験導入（既存 `qa-engineer` を `type_name` 指定し JSON Schema で結果集約）。
2. **Step 2（トークン最適化と計測基盤の整備）**:
   - `PHASE 4 / REV-2` の BE/FE 並行実装を `run_workflow` の `parallel()` + `workspace="share"` ベースへ拡張し、`conductor` のコンテキスト肥大化を構造的に解消。
   - Orchestrator 運用時のガイドライン整備と、`metrics_collector.py` の Workflow / OTel 対応。
3. **Step 3（選択的拡張）**:
   - `/swarm` を安全に使うための専用ガイド・スキル（`project_state.json` 編集禁止のブリーフ雛形、検証用 `@verifier` の `harness_guard.py` 実行指定）を整備し、大規模改修時のオプションとして提供。
