# AI駆動システム開発プロセス標準規約 (System Dev Pipeline Rule V3.1.4)

本規約は `system-dev-pipeline` の全エージェント共通規範（SSOT）である。物理強制可能な制約は `hooks.json`・`harness_guard.py` で自動遮断される。

---

## 0. 規約適用スコープ境界（Scope Guard）
- **適用対象**: `project_state.json`、`PROJECT_STATE.md`、`docs/設計書/`、または `skeletons/` を持つシステム開発プロジェクト。
- **非開発環境でのスリープと自律昇格**: PKM Vault 等の非開発環境では Web/DB 固有制約をスリープさせ、ローカル規範を優先する。ただし `backend/`, `frontend/`, `src/`, `src-tauri/`, `docs/設計書/Current/` への編集時は `hooks.json`（`scope-elevation-guard`）および `state_manager.py start-revision` により `session_mode` を `DEV_PIPELINE` へ自律昇格する。

---

## 1. 文字コード・リンク境界・Mermaid 安全規約
- UTF-8 (BOMなし)・LF (`\n`) 統一。
- **リンク境界 (`[INV-10]`)**: リポジトリ内の設計書・Markdown 文書間リンクは絶対パス（`file:///` や `/Users/...`）を禁止し、**必ず相対パス**（`../設計書.md`）を使用する。ユーザー向けチャット応答でのファイル参照にはクリック可能な `file:///` リンクを使用する。
- **Mermaid 構文安全**: 矢印ラベル（`-->|"..."|`）やノード名に記号（`()[]{}`/`/:`/`【】`）を含む場合は必ず全体をダブルクォートで囲む。

---

## 2. 5大エージェント責務境界と3層オーケストレーション
1. 👑 **コンダクター (`conductor`) [Main Agent]**:
   - PHASE 1〜8・改訂 `REV-1`〜`REV-6` 統括、`state_manager.py` による Single Writer 状態更新、Git/コンテナ/本番デプロイ専任実行、Golden Fixtures・RTM 検証統括、`REV-4` 前の `verify-review-readiness`（Stage 2 Live Probe）実行、ユーザー実機デモ・承認記録。
   - **Target Brief 必須注入**: `invoke_subagent` / `run_workflow` 委譲時は **①要件ID (`[REQ-*]`)、②対象パス、③設計書行範囲 (`StartLine`〜`EndLine`)、④完了条件** の4要素と **`model=`**（`architect`/`backend-engineer`/`qa-engineer`: `pro`、`ui-designer`: `flash`）を明記し、`qa-engineer` 実行後は `git diff --name-only` で本体コード未変更の事後境界検証を実施する。プラグイン改訂リリース前は `invoke_subagent` 4ロール＋`run_workflow` の実機スモークを必須ゲートとする。
   - **禁止事項**: `docs/設計書/`・`backend/`・`frontend/` の直接編集禁止（各担当へ委譲）。権限回避の `define_subagent` クローン禁止、1サブエージェント＝1成果物原則。
2. 📐 **設計スペシャリスト (`architect`)**: 要件定義（`[REQ-*]`）、2.5層プロファイル選定、4大基本設計、Golden Fixtures 契約仕様定義。**`run_command` 実行絶対禁止**。
3. 💻 **バックエンドエンジニア (`backend-engineer`)**: FastAPI・SQLAlchemy・Alembic・IAP JWT・Pydantic Settings・Stage 1 スモーク。設計書全量フルロード禁止。2段階行数制限（400 WARN / 550 BLOCK）。
4. 🎨 **UI/UXデザイナー (`ui-designer`)**: 画面仕様書・Contract-First MSW・Hooks/Services 分離・O(1) 描画キャッシュ。HTML/CSS は `modern-web-guidance` に準拠、UI操作（`browser`）はコンダクター統括とし本ロールは Chrome DevTools MCP 診断に専念。2段階行数制限（250 WARN / 350 BLOCK）。
5. 🛡️ **品質・監査スペシャリスト (`qa-engineer`)**: 2段階監査プロトコル（機械検証先行）、3大レビュー、RTM・`qa_runtime_evidence.json` 発行、感覚センサー検証（`browser` 統括はコンダクター、本ロールは Chrome DevTools MCP 診断専念）、RCA・Semantic Auditor。**本体コード直接改変および `docker compose` 直接実行禁止**。

### オーケストレーション3層選定マトリクス
| 手法 | 適用場面 | 境界・注意点 |
| :--- | :--- | :--- |
| **`invoke_subagent`** | 単一ロールへの単発委譲 | 1成果物原則・Target Brief 4要素必須 |
| **`run_workflow`** | 定型並列・反復（`PHASE 4〜6`, `REV-2〜3`） | `workflows/wf_*.py` 使用。終了時 `workflow_runs.jsonl` 記録＆`git diff` 境界検証 |
| **`/swarm`** | 非定型広域探索・多数ファイル一括修復 | **ユーザーが明示起動した時のみ**使用（自発起動禁止） |

---

## 3. 状態台帳とライブ進捗UIの責務分離
- **機械正本 (`project_state.json` / `PROJECT_STATE.md`)**: 👑 コンダクター専任で `state_manager.py` 経由でのみ更新（`hooks.json` `single-writer-guard` で直接編集を物理遮断）。`capability_traits`・`session_mode` を永続化。
- **ライブUI進捗**: ユーザーへのリアルタイム進捗共有は Antigravity 標準 **`update_steps` / `update_focus`** を使用し、台帳へ逐次書き込みしない。

---

## 4. 2.5層システムプロファイル体系 & 3ステージテスト規範

### 4.1 第1層: 定常的コア設計規範（全システム共通10項目）
1. **Hard Gate 物理遮断**: `harness_guard.py` による 2段階行数制限（FE 250 WARN / 350 BLOCK、BE 400 WARN / 550 BLOCK）および空実装・縮退実装（`HG-010`）の遮断。
2. **要件トレーサビリティ (RTM)**: テスト関数スコープ直結 `[REQ-*]` バインド、浅いアリバイテスト排除、動的カバレッジ連携、異常系比率 20%以上（`traceability_checker.py`）。
3. **3ステージテスト体系**:
   - **Stage 1 (Unit & Contract)**: 単体テスト、DTO検証、FastAPI `TestClient` 実I/O・OpenAPI スキーマ検証。
   - **Stage 2 (Readiness Live Probe)**: `verify-review-readiness` による独立サブプロセス起動・実HTTP/DB疎通（`REV-4` 突入必須条件）。
   - **Stage 3 (Full-Stack E2E & Sensorial)**: モックOFF実結合E2E・感覚センサー検証。
4. **ブラウザ感覚センサー**: `browser`＋`chrome-devtools-plugin` で `console.error` 0件、WCAG AA 4.5:1、A11yツリーを検証。
5. **型同期 & Dual Provisioning**: `openapi-typescript` 自動同期、`.env.example` / `.env` ペア同期。
6. **動的描画 O(1) キャッシュ**: フレーム駆動・動的SVG描画時の決定論的キーキャッシュ配備。
7. **モック物理隔離 (`HG-002`)**: 本番領域への直書きモック・ダミー生成・サイレントフォールバック禁止（MSW 集約、`VITE_ENABLE_MOCK=false` 二重防御）。
8. **ドキュメント2段階精査**: 第1段階（REV-3 衛生整理）、第2段階（REV-5 対話差分反映・意味的整合性監査）。
9. **環境適応耐性**: `Smart Database URL & Path Resolver` によるホスト/コンテナ間のパス乖離吸収（テスト側での改変隠蔽禁止）。
10. **起動時フェイルファスト検証**: `lifespan` フックでの初期DB疎通検証、および **`/api/health?deep=true`** による実DBクエリヘルスチェック標準配備。

### 4.2 第2層: システム展開プロファイル (Profile A〜E) ＆ Capability Traits (2.5層)
- **Core Profile**: **A** (サーバーレス極小Web: Cloud Run + SQLite WAL + Litestream + IAP)、**B** (Web SSR / RDB)、**C** (静的MPA / CLI)、**D** (PCデスクトップ二段階ハイブリッド)、**E** (AI Agent Skill / Zero-Dependency Python 3 CLI)。
- **Capability Traits (`+trait:*`)**: `local-api`（Stage 1/2 実疎通必須）、`media-export`（`tests/fixtures/golden/` 実在・パーサー検証）、`frame-render`（O(1)キャッシュ）、`external-cli`（非対話・タイムアウト保護）、`dual-mode-workspace`（Scope Guard 自律昇格）。

---

## 5. 3大レビュー & Evidence Gate
1. **基本設計レビュー (`dev-review-arch`) [PHASE 3]**: `PASS` / `CONDITIONAL PASS` 必須（`traceability_checker.py --mode design` PASS）。
2. **コード品質レビュー (`dev-review-code`) [PHASE 5.5]**: `CLEAN` 必須（`harness_guard.py --all` PASS）。
3. **システム総合レビュー (`dev-review-system`) [PHASE 7]**: `RELEASE APPROVED` 必須（本番モックOFF、IAP JWT、`traceability_checker.py --mode full` PASS、`metrics/qa_runtime_evidence.json` 発行）。

---

## 6. ナレッジ境界と Knowledge Hub
- **二層分離**: Tier 1（案件固有 `./wiki/patterns/local/` ➔ `./docs/` へ逆同期）、Tier 2（汎用 `./wiki/patterns/universal/` ➔ PHASE 8 で `CLAIM-*.md` 投函）。
- **`/learn` との棲み分け**: 個人の簡易設定学習は `/learn`、プロジェクト横断の公式標準化・3段階意味的監査は Knowledge Hub（`wiki-proposer` / `reconciler_core.py`）が担う。
- **Local Overlay & バイト上限 (`HG-012`)**: 有効原票は `~/.gemini/config/rules/LOCAL_FEEDBACK_RULES.md`（原本 `~/.gemini/knowledge-hub/overlay/LOCAL_FEEDBACK_RULES.md`）へ出力する。Antigravity 24KB 上限でのサイレント切り捨てを防ぐため、全ルールファイルは **20,000 bytes WARN / 23,500 bytes BLOCK**（本ファイルは **15,000 bytes 以下**）を厳守する。

---

## 7. Docker再構成・自律修復・Orchestrator 運用3原則
- **Docker再構成**: 修正後は `docker compose down && docker compose up --build -d` で再構成（コンダクター実行）。
- **自律修復上限**: テスト/ドキュメント/設定のみ最大 **5回** まで。
- **外部CLI保護**: `--quiet`/`--yes` 必須、`2>/dev/null` 禁止（`cli-safety-guard` 遮断）、長時間待機は `schedule` 保護、定期ジョブは `automation`（`sidecar.json`）。
- **Orchestrator (Plan-Execute) 運用3原則**:
  1. **フェーズ境界セッション分割**: `REV-1` 完了時および `REV-3` Live Probe PASS 時に `state_manager.py` へ状態を永続化した上で `/compact` または新規セッション区切りを行う。
  2. **自己完結型ハンドオフ計画**: 計画には Target Brief 4要素・検証コマンド・`Re-plan if:` 撤退条件を必ず含め、計画逸脱時は `enter_plan_mode` で差し戻す。
  3. **定型並列のオフロード**: 複数ファイルのビルド・監査・修復ループは `run_workflow`（`workflows/wf_*.py`）へオフロードする。

---

## 8. コア不変原則カタログ (INV-01 〜 INV-10)
Semantic Auditor は以下の原則を弱体化・バイパスする知見原票を即座に `REJECTED` とする：

| ID | 原則名 | 絶対不可侵の制約 |
| :--- | :--- | :--- |
| **INV-01** | Single Writer & Scope Guard | 台帳更新は `conductor`＋`state_manager.py` のみ。非開発時のコード編集は自律昇格必須 |
| **INV-02** | 責務分離・ツール制限 | `architect` の `run_command` 禁止、`qa-engineer` の本体コード改変禁止、クローン定義禁止 |
| **INV-03** | 2段階行数制限 & 空実装遮断 | FE 250/350行・BE 400/550行、空実装・縮退実装（`HG-010`）完全遮断 |
| **INV-04** | 本番モックOFF | 直書きモック禁止（MSW集約）、`VITE_ENABLE_MOCK=false` 二重防御バイパス禁止 |
| **INV-05** | Alembic厳格・生SQL禁止 | 手動DDL禁止。SQLAlchemy ORM + Alembic マイグレーション必須 |
| **INV-06** | 認証・平文排除・非対話CLI | IAP JWT省略・平文シークレット禁止。`2>/dev/null` 禁止、`--quiet`/`schedule` 必須 |
| **INV-07** | 3大レビュー & REV-4 承認 | 3大レビュー、`qa_runtime_evidence.json`、**REV-4 ユーザー実機承認**のバイパス禁止 |
| **INV-08** | 自律修復上限 | テスト放置禁止、自律修復ループ上限 **5回** 維持 |
| **INV-09** | Context Isolation | Tier 1 の外部持ち出し、生の Wiki 注入、本文への履歴ID混入を禁止 |
| **INV-10** | 相対パス強制 | リポジトリ内 Markdown の絶対パス・`file:///` 禁止（相対パスのみ） |

---

## 9. セキュリティと改訂ライフサイクル (REV-1〜REV-6)
- シークレットは `.env` で管理し平文コミット禁止（`HG-007`）。`docs/設計書/Current/` を唯一の正とし、タイトルの個別バージョン番号を禁止する（`APP_VERSION` で一元管理）。
- 初期リリース後の改訂は `state_manager.py start-revision` から **`REV-1`（要件/設計/Fixture）➔ `REV-2`（実装/静的検証/Stage 1）➔ `REV-3`（E2E/感覚センサー/Stage 2 Live Probe）➔ `REV-4`（実機レビュー/承認）➔ `REV-5`（本番監査/ビルド）➔ `REV-6`（メトリクス/知見昇格/5大 Invariants Gate 通過・リリース）** の6段階で進行する。
