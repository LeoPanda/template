# Antigravity AI-Driven System Dev Pipeline V3.1.4 🚀

Google Antigravity のマルチエージェントオーケストレーション、カスタムスキル（Skills）、およびプラグインアーキテクチャを活用し、**新規プロジェクトの環境準備から要件定義、基本設計、環境構築、感覚センサーウォークスルー、自動テスト、本番リリース、そしてマルチプロジェクト・マルチ環境を跨ぐ自己進化・改訂運用に至る全開発ライフサイクルを自律的に統制・自動化する開発基盤テンプレート**です。

---

## 📌 概要

V1.0（単一エージェント）、V2.0（Conductor ＋ 3エージェント分業）、V2.1（5大エージェント協調、3大レビューゲート、WikiSkill自己進化ループ、定量測定機構）、V2.2（Shift-Left 静的スケルトン基盤、2層構造プロファイル体系 Profile A〜E、画面グランドデザイン、MSWモック制御）、V2.3（Central Knowledge Hub、3段階意味的整合性監査、Immutable Core / Local Overlay 二層プラグイン機構）、V2.4（SemVer 2.0.0 完全準拠、DTO/パーサー物理分離・デイライトUI等の知見統合）、V2.5（Hub蓄積知見本流統合、定量測定エンジン4モジュール分割）、V2.6（次世代AIハーネス強化: Hard Gate 物理遮断・RTMトレーサビリティ・ブラウザ感覚センサー・決定論的状態台帳）、V3.0（実行契約駆動パイプライン・2.5層プロファイル・6段階改訂・AST深層RTM・`HG-010`/`HG-011`）を経て、**Version 3.1 (v3.1.0 / v3.1.1)** では環境乖離による偽陽性（「テスト全PASSなのに実機で500エラー」）の根絶と、委譲ガバナンス・トークン最適化を実現しました：

1. **Live Invariant Probe（`verify-review-readiness` サーバー実動検証）**:
   テストフィクスチャでの環境変数マスキングによる偽陽性を根絶するため、`REV-4` 移行前に独立サブプロセスとしてバックエンドサーバーを一時起動し、`/api/health?deep=true` への実 HTTP GET と DB 実クエリ（`SELECT 1`）疎通・`stderr` 例外捕捉を強制検証。
2. **環境適応耐性（Core-Absorbed Resilience）＆ 起動時フェイルファスト**:
   共通スケルトン（Profile A / D）へ `Smart Database URL & Path Resolver` を標準配備し、コンテナとホスト OS のパス差異を本体側で自律吸収。さらに FastAPI `lifespan` での初期 DB 接続疎通検証（Fail-Fast Lifespan Probe）により、設定不備時は起動時に即座に例外停止。
3. **3 ステージテスト体系（Three-Stage Testing Architecture）**:
   テスト体系を **Stage 1（Unit & Contract）➔ Stage 2（Readiness Live Probe）➔ Stage 3（Full-Stack E2E & Sensorial）** へ統合し、Executable Golden Fixtures（`tests/fixtures/golden/`）および SHA-256 署名付き `metrics/qa_runtime_evidence.json` で実動エビデンスを機械検証。
4. **委譲ガバナンス＆トークン最適化（OPT-2 & OPT-3）**:
   サブエージェント委譲時に **Target Brief**（対象要件 ID・対象パス・行範囲・完了条件）の注入を義務化し、設計書全量フルロード禁止・QA 2段階監査プロトコル・`architect` の設計書 Markdown 専任化（RTM 検証はコンダクター統括）・権限回避目的の `define_subagent` クローン禁止・1 サブエージェント＝1 成果物原則を確立。
5. **2.5層プロファイル体系 ＆ 6段階標準改訂パイプライン（`REV-1`〜`REV-6`）**:
   Core Profile（A〜E）＋ Capability Traits（`+trait:*`）、弾力的 2 段階行数ガード（FE 250/350 行、BE 400/550 行）、`REV-4` ユーザー実機レビュー独立フェーズ、改訂クローズ時の 5 大 Invariants Gate、操作パス監視による自律昇格（Scope Guard & Elevation / `HG-011`）を標準装備。

6. **Antigravity 新機能統合・ハーネス整合性確立・SSOT スリム化（Version 3.1.2）**:
   Agent Plugins 1.1.0（`hooks.json` 4フック: `single_writer_guard`, `scope_elevation_guard`, `cli_safety_guard`, `post_edit_harness_guard`）、Dynamic Workflows（`run_workflow` 3本＋`metrics/workflow_runs.jsonl` 統合計測）、Orchestrator (Plan-Execute) 運用3原則、Knowledge Hub 自動探索接続（`~/.gemini/config/rules/LOCAL_FEEDBACK_RULES.md`）、`AGENTS.md` 12,373B 圧縮＆`HG-012`（20KB WARN / 23.5KB BLOCK）バイト上限監査、`state_manager.py` 4分割（全スクリプト 400行以下）を統合。
7. **Profile A セキュリティ・認証堅牢化 & REV-6 文書改訂標準化（Version 3.1.3）**:
   実運用インシデントに基づき、① Cloud Run `allUsers` 権限付与防止の多層防御（`cli_safety_guard.py` 物理遮断・`--no-allow-unauthenticated` 強制・`dev-review-system` 監査）、② Profile A IAP JWT (ES256 / JWK) 検証 401 根治（`PyJWT[crypto]` 依存追加・`certs_url` 指定・`iss` 検証・`test_auth_iap.py`・`ui-designer` 例外握りつぶし禁止/エラーバナー指針）、③ `REV-6` GitHub push 前の `README.md` / `CHANGELOG.md` 改訂ステップ標準化を統合。
8. **サブエージェントツールバインド刷新 & `run_workflow` 成果物保全（Version 3.1.4）**:
   実機観測で判明したサブエージェントツール未バインドおよび並列ビルド成果物消失を根治するため、① 4サブエージェント定義の公式フロントマター `tools:` 刷新・最小権限バインド（`architect` 4ツール、`backend-engineer`/`ui-designer`/`qa-engineer` 6ネイティブツール）、② `wf_parallel_build.py` の `workspace="inherit"` 化・呼び出し側 `model=` 明示・インラインヘルパー化による `run_workflow` 完全互換化、③ `browser` 案A（コンダクター統括・詳細診断専念）＆ `qa-engineer` 事後 `git diff` 境界検証、④ 静的回帰テスト（`tests/test_v314_agents_and_workflows.py`）＆リリース前実機スモークゲートを標準化。

各バージョンの詳細な改訂内容は [CHANGELOG.md](./CHANGELOG.md) を参照してください。

---

## ✨ V3.1.4 の主な新機能と進化ポイント

```mermaid
flowchart TD
    subgraph H1["Hard Gate 物理遮断 (harness_guard.py HG-001〜HG-012)"]
        H1_1["HG-001: 2段階行数制限 (FE 250/350行, BE 400/550行)"]
        H1_2["HG-002: 直書きモック排除 (MSW集約 / hooks・services監査)"]
        H1_3["HG-003: ドキュメント内相対パス強制 (絶対パス遮断)"]
        H1_4["HG-004: 生SQL DDL禁止 (Alembicマイグレーション必須)"]
        H1_5["HG-005: AST適応度 (DTO分離 / レイヤーバイパス / 例外握りつぶし排除)"]
        H1_6["HG-006: デイライト視認性 (明暗ペア指定)"]
        H1_7["HG-007: 平文シークレット / プレースホルダー完全排除"]
        H1_8["HG-008: Mermaid矢印ラベル特殊記号ダブルクォート強制"]
        H1_9["HG-009: 正本設計書タイトル個別バージョン排除"]
        H1_10["HG-010: 空実装・プレースホルダー縮退物理遮断 (pass, ..., 空JSX)"]
        H1_11["HG-011: スコープ境界・パス監視ガード (非開発からの自律昇格)"]
        H1_12["HG-012: ルールファイルバイト上限監査 (20KB WARN / 23.5KB BLOCK)"]
    end

    subgraph H2["3ステージテスト体系 & 深層RTM (traceability_checker.py)"]
        H2_1["有効テスト関数直結バインド (先頭まとめ書き排除)"]
        H2_2["浅いアリバイテスト機械除外 (定数比較・単なる存在確認排除)"]
        H2_3["動的カバレッジ (Branch/Line) 連携 & 異常系比率 20% 以上"]
        H2_4["Stage 1 (Unit) -> Stage 2 (Live Probe) -> Stage 3 (Full-Stack E2E)"]
        H2_5["Executable Golden Fixtures (tests/fixtures/golden/)"]
        H2_6["SHA-256署名付き qa_runtime_evidence.json 検証"]
    end

    subgraph H3["決定論的状態台帳 & Live Invariant Probe (state_manager.py)"]
        H3_1["機械正本 project_state.json ＋ ビュー PROJECT_STATE.md"]
        H3_2["Single Writer 原則: Conductor 専任原子的更新"]
        H3_3["verify-review-readiness: 独立サブプロセス起動・Deep Health検証"]
        H3_4["REV-4: 開発サーバー起動・ユーザー実機レビュー・対話的改修"]
        H3_5["complete-revision: 5大Invariants機械検証ゲート (REV-4承認必須)"]
    end

    subgraph H4["環境適応耐性・委譲ガバナンス & Antigravity統合 (v3.1.2)"]
        H4_1["Core-Absorbed Resilience & Fail-Fast Lifespan Probe"]
        H4_2["Agent Plugins 1.1.0: hooks.json 4フック (5秒以内物理遮断)"]
        H4_3["Dynamic Workflows (run_workflow) & workflow_runs.jsonl 統合計測"]
        H4_4["Orchestrator 運用3原則 / Target Brief / 1サブエージェント1成果物"]
    end

    H1 & H2 & H3 & H4 --> V314["AI駆動システム開発パイプライン V3.1.4"]
```

---

## 👥 エージェント体制と役割分担 (5大エージェント協調モデル V3.1.4)

```
                    ┌────────────────────────────────────────┐
                    │               👤 ユーザー              │
                    │  (要求提示 / 承認ゲート決裁 / 実機検証)│
                    └──────────────────┬─────────────────────┘
                                       │ 対話 / 指示 / 承認
                                       ▼
                    ┌────────────────────────────────────────┐
                    │ 👑 1. プロジェクトコンダクター (Main)    │
                    │      (全体進行 / Single Writer /       │
                    │       標準コマンド統括 / Git・デプロイ │
                    │       REV-4 実機レビュー・改修オーケスト)│
                    │      [Model: pro / Workspace: main]    │
                    │      ※ コード・設計書直接編集原則禁止 │
                    └──────────────────┬─────────────────────┘
                                       │ 委譲 (invoke_subagent)
         ┌───────────────┬─────────────┴─────────────┬───────────────┐
         ▼               ▼                           ▼               ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ 📐 2. 設計立案   │ │ 💻 3. BE実装     │ │ 🎨 4. FE/UI     │ │ 🛡️ 5. 品質監査  │
│    スペシャリスト│ │    スペシャリスト│ │    デザイナー     │ │  & Semantic監査 │
│ (architect)     │ │ (backend-       │ │ (ui-designer)   │ │ (qa-engineer)   │
│                 │ │  engineer)      │ │                 │ │                 │
│ [Model: pro]    │ │ [Model: pro]    │ │ [Model: flash]  │ │ [Model: pro]    │
│ ※ run_command   │ │ ※ コンテナ起動・│ │ ※ UIビルド・   │ │ ※ コード・Core  │
│   完全禁止      │ │   Git操作禁止   │ │   npm限定       │ │   直接改変禁止  │
│                 │ │                 │ │ [MCP Tools 有効]│ │ [MCP Tools 有効]│
└────────┬────────┘ └────────┬────────┘ └────────┬────────┘ └────────┬────────┘
         │                   │                   │                   │
         └───────────────────┴─────────┬─────────┴───────────────────┘
                                       ▼
                         ┌──────────────────────────┐
                         │ ⚙️ 決定論的ツール / スキル │
                         │ ・state_manager.py       │
                         │ ・harness_guard.py       │
                         │ ・traceability_checker.py│
                         │ ・pipeline-reconciler.sh │
                         │ ・reconciler_core.py     │
                         │ ・dev-metrics-collector  │
                         │ ・Git管理 (dev-git-*)    │
                         │ ・デプロイ (dev-db-*)    │
                         └──────────────────────────┘
```

| ロール | 種別 / 推奨モデル | 主な担当スコープ (V3.1.4) | 権限・ガードレール (`rules/AGENTS.md §8`) |
| :--- | :--- | :--- | :--- |
| 👑 **Conductor** | メイン / `pro` | 全体進行管理、`state_manager.py` による状態台帳一元更新（**Single Writer 原則**）、**Target Brief 必須注入**、**Golden Fixture / RTM 検証統括**、**`verify-review-readiness`（Live Invariant Probe）実行義務**、Git・デプロイ専任実行、**`REV-4` 実機レビュー要請・改修統括・承認記録**、PHASE 8 / REV-6 知見・メトリクス統括 | 全ツール利用可能（**コード・設計書直接編集原則禁止、権限回避クローン動的定義原則禁止、1サブエージェント1成果物原則、非対話CLIフラグ強制・`schedule` タイマー保護: `INV-02`/`INV-06`**） |
| 📐 **Architect** | サブ / `pro` | 2.5層プロファイル体系設計（Core Profile A〜E ＋ Capability Traits 選定）、要件定義書での `[REQ-Fxx]` / `[REQ-NFxx]` 採番、4大基本設計書作成、**設計書 Markdown 専任化（Golden Fixtures 契約仕様定義と相対リンク参照）**、外部API二重キャッシュ仕様設計 | `enable_write_tools: true`（**`run_command` は厳格禁止: `INV-02`**） |
| 💻 **Backend Engineer** | サブ / `pro` | バックエンドAPI、SQLAlchemyモデル（2段階行数制限: 400 WARN / 550 BLOCK）、**設計書全量フルロード禁止（部分読込）**、**空実装・縮退実装排除（`HG-010`）**、AST適応度遵守、Alembicマイグレーション、**Fail-Fast Lifespan & Deep Health Probe 実装**、**Stage 1 / 1.5 スモーク＆Golden Fixtures生成受入**、IAP JWT署名二重検証ミドルウェア | 単体テスト・構文検証のみ許可（**生SQL禁止: `INV-05`、Git/デプロイ/DB上書き/コンテナ起動停止は禁止: `INV-02`**） |
| 🎨 **UI Designer** | サブ / `flash` または `pro` | 画面仕様書（グランドデザイン新規格準拠）、モダンフロントエンド画面実装（2段階行数制限: 250 WARN / 350 BLOCK）、**設計書全量フルロード禁止（部分読込）**、**空イベントハンドラ排除（`HG-010`）**、**Contract-First MSW（OpenAPI生成型拘束）**、**動的レンダリング O(1) インメモリキャッシュ配備** | `enable_mcp_tools: true`、UIビルド・パッケージ導入のみ許可（**Git/デプロイ/DB操作禁止: `INV-02`**） |
| 🛡️ **QA Engineer** | サブ / `pro` | **2段階監査プロトコル（機械的キー照合先行＋部分読込）**、ドキュメント多次元整合性監査（`dev-doc-reviewer`）、**3大レビューゲート監査（基本設計 / コード品質 / システム総合）**、**Active QA プロトコル（`tests/e2e/` 永続化 ＆ `qa_runtime_evidence.json` 発行・検証）**、ブラウザ感覚センサー検証、障害RCA記録（`wiki-maintainer`） | `enable_mcp_tools: true`、テスト・静的解析・バジェット監査のみ許可（**アプリ本体コードおよび Immutable Core 直接改変禁止: `INV-02`/`INV-09`**） |

---

## 🏗️ 2.5層構造システムプロファイル体系 ＆ Capability Traits

| レイヤ | 名称 | 概要・対象 |
| :--- | :--- | :--- |
| **第1層** | **定常的コア設計規範**<br>(Universal Core Specifications) | **全システム・全プロファイル共通の普遍的標準規約（非機能要件 `[REQ-NF01]`〜`[REQ-NF09]` 自動バインド）**<br>1. `[REQ-NF01]` 責務分離構造 ＆ Hard Gate 物理遮断 (FE 250/350行, BE 400/550行, 空実装遮断)<br>2. `[REQ-NF02]` 要件トレーサビリティ ＆ 有効テスト関数直結バインド (カバレッジ100%, 異常系20%以上, アリバイ排除)<br>3. `[REQ-NF03]` ブラウザ感覚センサー検証 (Consoleエラー0件, WCAG AA, A11yツリー)<br>4. `[REQ-NF04]` 型定義自動同期パイプライン (OpenAPI ➔ TS Codegen)<br>5. `[REQ-NF05]` シークレット厳格バリデーション ＆ Dual Provisioning (.env.example自動補完)<br>6. `[REQ-NF06]` 統一タイムゾーン運用 (Aware UTC 保存 / JST 表示)<br>7. `[REQ-NF07]` 3ステージテスト体系 (Stage 1 Unit & Contract ➔ Stage 2 Readiness Live Probe ➔ Stage 3 Full-Stack E2E)<br>8. `[REQ-NF08]` 画面グランドデザイン規範 ＆ 動的レンダリング O(1) キャッシュ<br>9. `[REQ-NF09]` 環境適応耐性（Core-Absorbed Resilience）＆ 起動時フェイルファスト検証（Fail-Fast Lifespan Probe）＆ CIディレクトリ非依存 |
| **第2層** | **システム展開プロファイル**<br>(Core Profiles) | **要件・規模・実行環境に応じたアーキテクチャスタック（非機能要件 `[REQ-NF10]`〜`[REQ-NF13]`）**<br>・**Profile A (ゴールデンパス)**: サーバーレス極小コストWeb型 (Cloud Run `max-instances=1` + Litestream + SQLite WAL + Alembic + IAP JWT 二重防御 + React SPA + MSW)<br>・**Profile B**: Web SSR / フルマネージドRDB型 (FastAPI/Next.js + Cloud SQL + Alembic)<br>・**Profile C**: 静的MPA / 超軽量ツール型 (FastAPI + Jinja2 + HTMX / 単一バイナリCLI)<br>・**Profile D**: PCローカルデスクトップアプリ型 (Tauri v2 + Local SQLite WAL + Frameless TitleBar + 二段階ハイブリッド運用)<br>・**Profile E**: AI Agent Skill / PKM 自動化・CLI型 (Zero-Dependency Python 3 + アトミックI/O + 2系統分離設計) |
| **第2.5層** | **Capability Traits**<br>(機能トレイト `+trait:*`) | **複合構成固有の追加物理検証ガード（Gate / Evidence 要件）**<br>・**`+trait:local-api`**: ローカルAPIサーバー同梱（Stage 1.5 実疎通 ＆ Stage 2 実ポート結合E2E必須）<br>・**`+trait:media-export`**: 構造化ファイル・メディア出力（Golden Fixture 配置 ＆ 出力実在・パーサー構造一致検証必須）<br>・**`+trait:frame-render`**: フレーム駆動アニメーション・動的SVG連続描画（描画状態キー O(1) キャッシュ必須: `PAT-SYS-015`）<br>・**`+trait:external-cli`**: 外部プロセス呼出（非対話フラグ・タイムアウト保護・Graceful Degradation必須）<br>・**`+trait:dual-mode-workspace`**: システム開発とコンテンツ制作同居（操作パス監視・Scope Guard自律昇格必須: `PAT-SYS-016`） |

---

## 📂 ディレクトリ構成

### 1. ワークスペースおよびプラグイン領域
```text
.
├── .agents/
│   ├── skills/
│   │   └── template-pipeline-sync/      # 🔄 テンプレート改訂専用 Global⇔Workspace 同期スキル
│   └── plugins/
│       └── system-dev-pipeline/         # 🔒 開発自動化プラグイン正本 (Immutable Core v3.1.1)
│           ├── plugin.json              # プラグインマニフェスト（version: 3.1.1）
│           ├── PIPELINE_MANIFEST.json   # 📜 バージョン・公式吸収済みパターンID（計32件）の機械可読正本
│           ├── FEEDBACK_LEDGER.md       # 📖 人間監査用の知見適合履歴・系譜台帳 (V2.3〜V3.0.0 完全記載)
│           ├── scripts/
│           │   ├── harness_guard.py       # 🛡️ AIハーネス Hard Gate 静的物理遮断エンジン (HG-001〜HG-011)
│           │   ├── state_manager.py       # 📊 決定論的状態台帳管理エンジン (Live Probe / 5大Gate)
│           │   ├── traceability_checker.py # 📋 要件トレーサビリティ検証エンジン (テスト関数直結RTM)
│           │   ├── pipeline-reconciler.sh # ⚙️ 軽量シェルディスパッチャ (--audit-budget / --upgrade)
│           │   └── reconciler_core.py     # ⚙️ Hub管理・Overlay再生成・Upgrade Reconciler コア
│           ├── agents/                  # 👥 エージェント定義（conductor, architect, backend, ui, qa）
│           ├── rules/                   # 📜 開発プロセス標準規約 (AGENTS.md) & コア不変原則 (CORE_INVARIANTS.md)
│           ├── skeletons/               # 🧱 プロファイル別初期コードスケルトン (common, profile-a, profile-d)
│           │   ├── common/.githooks/pre-commit # 🛡️ Hard Gate pre-commit フック
│           │   ├── common/scripts/        # ⚙️ スケルトン同梱スクリプト (harness_guard, state_manager, etc.)
│           │   ├── common/.github/workflows/ci.yml # CI パイプライン (revision対応 / HGステップ)
│           │   ├── profile-a/backend/tests/conftest.py # WAL一時実ファイルDB動的プロビジョニング (UUID分離)
│           │   └── profile-a/docker/entrypoint.sh # 正規 Litestream スーパーバイザー起動シーケンス
│           ├── skills/                  # ⚙️ カスタムスキル群（全19種）
│           │   └── dev-metrics-collector/scripts/ # 📊 定量測定エンジン (4モジュール構成)
│           └── templates/               # 📄 V3.1.1 標準ドキュメント・設定ファイル雛形
│               ├── .env.template
│               ├── rules_AGENTS.md.template # 🛡️ プロジェクト固有規約専用テンプレート (役割分離)
│               ├── Git運用基準書.md
│               ├── システム改訂運用基準書.md # 🔄 REV-1〜6 標準改訂パイプライン規約 (REV-4実機レビュー)
│               ├── 技術要件定義書.md
│               ├── テーブルスキーマ定義書.md
│               ├── ビジネスロジック仕様書.md
│               ├── 画面仕様書.md
│               ├── 要件定義書.md
│               ├── シナリオテスト計画書.md
│               ├── 本番適用作業手順書.md
│               ├── project_state.schema.json
│               └── レビュー結果報告書雛形3種 (*.template)
├── doc_samples/                         # 📚 V3.0+ 最新規格模範ドキュメントサンプル群 (全10文書)
│   ├── AI駆動システム開発フェーズ定義書.md
│   ├── AI駆動ロギングシステム仕様書.md
│   ├── APIキー安全管理・一元化設計書.md
│   ├── 要件定義書.md
│   ├── 技術要件定義書.md
│   ├── テーブルスキーマ定義書.md
│   ├── ビジネスロジック仕様書.md
│   ├── 画面仕様書.md
│   ├── シナリオテスト計画書.md
│   └── 本番適用作業手順書.md
├── docs/                                # 仕様書・設計書・レポート
│   ├── 設計書/
│   │   ├── Current/                     # ★現在の正本（Single Source of Truth: V3.1.1 正本設計書）
│   │   └── v2.6/ v2.5/ v2.4/ v2.3/ ...  # 過去バージョン設計書アーカイブ
│   ├── 検討課題/                        # バージョン別検討課題・評価レポート群 (v3.0.0, v3.1 等)
│   └── plans/                           # RTM、テスト計画、レビュー報告書、改訂計画等の動的成果物
├── metrics/                             # 📊 定量測定成果物・QA実動証跡集約ディレクトリ
├── rules/
│   └── AGENTS.md                        # ワークスペースローカル開発・改訂規約
├── tests/                               # 🧪 パイプライン仕様検証テスト (test_v310_pipeline.py, test_v311_pipeline.py)
├── CHANGELOG.md                         # 📜 バージョン別主要改訂履歴 (v1.0〜v3.1.1)
├── PROJECT_STATE.md                     # 📊 状態管理台帳自動生成ビュー
├── project_state.json                   # 🔒 構造化状態台帳機械正本
└── README.md
```

### 2. PC環境共通 ナレッジハブ領域（`~/.gemini/knowledge-hub/`）
```text
~/.gemini/knowledge-hub/
├── inbox/                               # 📥 全案件から投函された未処理の標準化知見原票 (CLAIM-*.md)
├── pending_approval/                    # 🗂️ バックグラウンド監査時の承認待ちステージング
├── overlay/                             # 🧩 Immutable Core を一切汚さず次案件から即時有効化される拡張層
│   └── LOCAL_FEEDBACK_RULES.md          # active_claims からクリーン再生成される追加規約 (上限 80行)
├── active_claims/                       # 現在 overlay/ に反映されている有効原票の実体保管庫
├── archive/                             # 📦 過去原票アーカイブ
│   ├── upstreamed/                      # 新Ver Upgrade Reconciler で Core 吸収済みと判定され退役した原票 (計31件)
│   └── consolidated/                    # クラスタリング・重複統合により退役した原票
├── suspended/                           # ⏸️ 一時保留された原票
├── rejected/                            # 🚫 意味的監査で棄却された原票の永続記録
└── LOCAL_HUB_STATE.json                 # ベースCoreバージョンと適用中Claim IDの状態マニフェスト
```

---

## 🛠 全19スキル（Skills）一覧

| フェーズ / 用途 | スキル名 | 主担当 | 概要・実行内容 (V3.1.1仕様) |
| :--- | :--- | :--- | :--- |
| **PHASE 1** | `dev-phase1-setup` | 👑 Conductor | **Knowledge Hub 検知**、静的スケルトン基盤展開、`rules_AGENTS.md.template` 配備、`.env`、`state_manager.py init` による台帳決定論的初期化。 |
| **PHASE 2** | `dev-phase2-requirements` | 📐 Architect | 要件定義書策定、**2.5層プロファイル選定（Core Profile A〜E ＋ Capability Traits）**、`[REQ-Fxx]` / サブ要件ID `[REQ-Fxx-yy]` / 定常コア `[REQ-NF01]`〜`[REQ-NF09]` 自動バインド。 |
| **PHASE 3** | `dev-phase3-design` | 📐 Architect<br>└ 🎨 UI | **4大基本設計書**策定（要件ID紐付け）。**Golden Fixtures 契約仕様定義・相対リンク参照（設計書Markdown専任）**、グランドデザイン新規格準拠、Alembic前提、二重キャッシュ、動的レンダリング O(1) キャッシュ。 |
| **PHASE 3 ゲート** | `dev-review-arch` | 🛡️ QA | **基本設計レビュー**。**2段階監査プロトコル**＋コンダクター実行 `traceability_checker.py --mode design` PASS確認、定常コア9項目および展開プロファイル・Trait適合監査。 |
| **PHASE 4** | `dev-phase4-env-build` | 👑 Conductor<br>├ 💻 BE<br>└ 🎨 UI | 静的スケルトンを土台にDocker環境構築、**Target Brief注入**のもと 💻 BE ＋ 🎨 UI 並行実装（部分読込・2段階行数制限・`HG-010` 遮断）、**Stage 1 / 1.5 スモークテスト**、標準コマンドシーケンス自動実行、Git初期化。 |
| **PHASE 4** | `dev-git-init` | ⚙️ Conductor | `Git運用基準書.md` 配置、`.gitignore` 設定、**Hard Gate pre-commit フック有効化**、Git初期化（`main`）、`feature` ブランチ作成。 |
| **PHASE 5** | `dev-phase5-walkthrough` | 👑 Conductor<br>└ 🛡️ QA | 画面ウォークスルー動作確認統括、**Chrome DevTools MCP によるブラウザ感覚センサー自動検証**、モック切替検証 (Fail-Fast原則)、API仕様書同期。 |
| **PHASE 5.5 ゲート**| `dev-review-code` | 🛡️ QA | **コード品質・整合性レビュー**。`harness_guard.py --all` PASS必須（2段階行数制限、直書きモック排除、空実装・縮退実装排除 `HG-010`、AST適応度、デイライト視認性、型同期、平文排除）。 |
| **PHASE 6** | `dev-phase6-testing` | 🛡️ QA | シナリオテスト計画書作成、**Active QA プロトコル**、**`traceability_checker.py --mode full` PASS必須（有効テスト関数直結RTM、浅いアリバイ排除、動的カバレッジ連携、異常系比率20%以上、Stage 3 実結合E2E検証、`qa_runtime_evidence.json` 検証）**、自動修復ループ（最大5回）。 |
| **PHASE 6 / RCA** | `wiki-maintainer` | 🛡️ QA | **障害時RCA即時記録**。テスト失敗・手戻り発生時に根本原因を分析しカレントプロジェクト配下の `./wiki/patterns/` へ即時記録。 |
| **PHASE 7 ゲート** | `dev-review-system` | 🛡️ QA | **システム総合レビュー**。**本番モックOFF二重防御 & Fail-Fast 監査**、**Live Invariant Probe 耐性確認**、**IAP JWT署名検証有効化**、**Alembic起動保証**、平文排除（`RELEASE APPROVED` 必須）。 |
| **PHASE 7** | `dev-phase7-release` | 👑 Conductor | システム総合レビュー合格確認、本番適用作業手順書作成、**非対話CLIガードレール（`--quiet` 強制・`schedule` タイマー監視）** による安全デプロイ。 |
| **PHASE 8** | `dev-phase8-rules` | 👑 Conductor<br>└ 🛡️ QA | メトリクス集計、`docs/システム改訂運用基準書.md` への移行確認、**知見原票投函 ➔ 3段階意味的監査 ➔ `ask_question` 承認 ➔ Local Overlay 再生成**、Git本番リリース。 |
| **PHASE 8 / 起案** | `wiki-proposer` | 👑 Conductor | **標準化知見原票起案・投函**。Tier 2 知見から行番号非依存の `CLAIM-*.md` を生成して `~/.gemini/knowledge-hub/inbox/` へ投函。 |
| **PHASE 8 / 整理** | `wiki-compactor` | 👑 Conductor | **Wiki整理・原票クラスタリング・Overlay圧縮**。Hub `inbox/` 重複自動クリーンアップおよび `LOCAL_FEEDBACK_RULES.md` 圧縮。 |
| **定量測定** | `dev-metrics-collector` | 👑 Conductor | **定量メトリクス集計**。`--all` による一括出力、英語・日本語エイリアスキー対応、`--sync-state` による `state_manager.py` 台帳即時同期。 |
| **PHASE 8 / リリース** | `dev-git-release` | ⚙️ Conductor | 先頭サニタイズ処理、Gitタグ付与（`vMAJOR.MINOR.PATCH`）、`main` への Squash Merge、Push、次期 `feature` 切り直し。 |
| **保守** | `dev-db-overwrite` | ⚙️ Conductor | 本番適用後DBのローカル同期、DBを含むコンテナの本番上書きデプロイ（二重防御ガードレール保護）。 |
| **共通監査** | `dev-doc-reviewer` | 🛡️ QA | `docs/` 配下の要件定義・設計書間の矛盾、誤植、相対パスリンク切れを**2段階監査プロトコル**で多次元クロスチェックし自動修復（除外パス保護）。 |

---

## 🚦 開発および改訂の実行フロー

### 1. 新規開発パイプライン (PHASE 1〜8)
```mermaid
flowchart TD
    P1["PHASE 1: プロジェクトの準備<br/>dev-phase1-setup<br/>(state_manager.py init)"] --> P2["PHASE 2: 要件定義<br/>dev-phase2-requirements<br/>(2.5層プロファイル選定 / [REQ-Fxx-yy])"]
    P2 -->|"★ ユーザー承認ゲート"| P3["PHASE 3: 基本設計書の作成<br/>dev-phase3-design<br/>(4大基本設計書 / Golden Fixtures)"]
    P3 --> R3["PHASE 3 ゲート: 基本設計レビュー<br/>dev-review-arch<br/>(RTM design: PASS 必須)"]
    R3 -->|"★ ユーザー承認ゲート"| P4["PHASE 4: 開発環境とシステム構築<br/>dev-phase4-env-build<br/>(Stage 1 スモーク / HG-010 空実装遮断)"]
    P4 --> P5["PHASE 5: ウォークスルー動作確認<br/>dev-phase5-walkthrough<br/>(ブラウザ感覚センサー検証)"]
    P5 -->|"★ ユーザー承認ゲート"| R5["PHASE 5.5 ゲート: コード品質レビュー<br/>dev-review-code<br/>(harness_guard: CLEAN 必須)"]
    R5 --> P6["PHASE 6: スルーテスト環境構築 & 自動テスト<br/>dev-phase6-testing<br/>(Active QA / Stage 3 実結合E2E / evidence検証)"]
    P6 -->|"★ ユーザー承認ゲート"| R7["PHASE 7 ゲート: システム総合レビュー<br/>dev-review-system<br/>(RELEASE APPROVED 必須)"]
    P7["PHASE 7: 本番リリース作業<br/>dev-phase7-release<br/>(非対話CLI / schedule保護)"]
    R7 -->|"★ ユーザー承認ゲート"| P7
    P7 -->|"★ ユーザー承認ゲート"| P8["PHASE 8: ルール化と自己進化<br/>dev-phase8-rules<br/>(知見投函 / Local Overlay 再生成)"]
    P8 -->|"★ ユーザー知見裁定ゲート"| ACTIVE["本番稼働 (PRODUCTION_ACTIVE)"]
```

### 2. 6段階標準改訂パイプライン (`REV-1`〜`REV-6`)
初期リリース完了後の機能追加・保守は、[docs/システム改訂運用基準書.md](./.agents/plugins/system-dev-pipeline/templates/システム改訂運用基準書.md) に規定された6段階改訂パイプラインに厳格に従います：

```mermaid
flowchart LR
    R1["REV-1: 要件・設計精査<br/>start-revision<br/>差分RTM / Fixtures"] --> R2["REV-2: 実装・静的検証<br/>Stage 1 スモーク<br/>HG-010 遮断"]
    R2 --> R3["REV-3: 自動テスト・Live Probe<br/>RTM full / Stage 2 Probe<br/>evidence 発行"]
    R3 --> R4["REV-4: 実機レビュー・改修<br/>開発サーバー起動<br/>★ ユーザー実機承認記録"]
    R4 --> R5["REV-5: 本番総合監査<br/>dev-review-system<br/>本番成果物確定"]
    R5 --> R6["REV-6: メトリクス・知見・リリース<br/>complete-revision<br/>5大 Invariants Gate"]
```

---

## 🛡️ コア不変原則 (Core Invariants: `INV-01` 〜 `INV-10`)

[CORE_INVARIANTS.md](./.agents/plugins/system-dev-pipeline/rules/CORE_INVARIANTS.md) により、いかなる改変や個別案件ルールであっても絶対に緩和・バイパスされない10の不変原則が定義されています。

| ID | 原則名 | 絶対不可侵の制約内容 |
| :--- | :--- | :--- |
| **`INV-01`** | **Single Writer 原則** | 状態管理台帳（`project_state.json` / `PROJECT_STATE.md`）の更新権限は 👑 `conductor` のみが保持し、`state_manager.py` 経由で原子的・決定論的に更新する。サブエージェントによる直接編集や手動改ざんはハッシュ不一致により遮断する。 |
| **`INV-02`** | **責務分離とツール実行制限** | 📐 `architect` の `run_command` 禁止、🛡️ `qa-engineer` のアプリコード直接改変禁止、👑 `conductor` のコード・設計書直接編集原則禁止、サブエージェントの Git/デプロイ/DB上書き/Docker全体起動停止の禁止、**権限回避目的の `define_subagent` クローン動的定義の原則禁止**。 |
| **`INV-03`** | **Anti-God Component / Module 制限** | フロントエンド 1 コンポーネントファイル（250 WARN / 350 BLOCK）、バックエンド 1 モジュールファイル（400 WARN / 550 BLOCK）の厳守（DTO分離必須）。`harness_guard.py`（HG-001）によりコミット前物理遮断。 |
| **`INV-04`** | **本番モックOFF・直書きモック禁止** | コンポーネントおよび hooks/services 内のダミーデータ直書き禁止（MSW 集約必須: HG-002）、および本番ビルド時の `VITE_ENABLE_MOCK=false` 二重防御の厳守。 |
| **`INV-05`** | **Alembic 厳格運用・生SQL禁止** | 手動 DDL（生 SQL: HG-004）によるテーブル作成・変更を禁止し、SQLAlchemy ORM と Alembic マイグレーションによる確定管理を徹底する。 |
| **`INV-06`** | **IAP JWT 検証・平文排除・非対話CLI保護** | 本番認証検証の強制、シークレット平文コミット禁止（HG-007）、外部 CLI 実行時の `--quiet` 等非対話フラグ強制・`2>/dev/null` 禁止・バックグラウンド待機時の `schedule` タイマー保護。 |
| **`INV-07`** | **3大レビューゲート & Invariants Gate 必須通過** | 基本設計（RTM design PASS）・コード品質（CLEAN）・システム総合（RELEASE APPROVED）の合格なしに次フェーズへ進行することを禁じる。改訂クローズ時は `complete-revision` 5大Invariants Gate で機械遮断。 |
| **`INV-08`** | **自律修復ループの上限保護** | テスト失敗や不整合の放置を禁じるとともに、無限ループ防止のため自律修復は最大 5 回上限を維持する。 |
| **`INV-09`** | **Context Isolation とナレッジ境界** | Tier 1（案件固有仕様）の環境共通領域への持ち出し禁止、プロンプトへの生 Wiki 履歴注入禁止、およびルール本文（State）への履歴ID（Lineage）混入禁止。純度・行数バジェットの遵守。 |
| **`INV-10`** | **ドキュメント内相対パス強制** | Markdown 設計文書・仕様書内のファイルリンクに絶対パス（`file:///` 等: HG-003）を使用することを禁止し、必ず対象ファイル間の相対パスを使用する。 |

---

## 📚 正本設計ドキュメント一覧（`docs/設計書/Current/`）

開発・適用の唯一の正（Single Source of Truth）として `docs/設計書/Current/` 配下で管理されている設計書群（全9文書）です。正本設計書タイトルからは個別バージョン番号サフィックスを排除し、システム全体の SemVer（`APP_VERSION`）で一元管理されています。

- [AI駆動システム開発フェーズ定義書.md](./docs/設計書/Current/AI駆動システム開発フェーズ定義書.md) - ライフサイクルフェーズ定義正本
- [AI駆動システム開発手順書.md](./docs/設計書/Current/AI駆動システム開発手順書.md) - ユーザー＆AI協調開発実践手順書
- [エージェント設計書.md](./docs/設計書/Current/エージェント設計書.md) - 5大エージェント協調モデル仕様書
- [レビューシステム設計書.md](./docs/設計書/Current/レビューシステム設計書.md) - 3大レビュー＆3段階意味的監査仕様書
- [状態管理機構設計書.md](./docs/設計書/Current/状態管理機構設計書.md) - 状態管理台帳・インターロック仕様書
- [定量測定・フィードバック設計書.md](./docs/設計書/Current/定量測定・フィードバック設計書.md) - 定量測定エンジン・評価指標仕様書
- [ProfileA詳細設計書.md](./docs/設計書/Current/ProfileA詳細設計書.md) - Profile A (Cloud Run + Litestream + SQLite WAL) 設計仕様書
- [ProfileD詳細設計書.md](./docs/設計書/Current/ProfileD詳細設計書.md) - Profile D (Tauri v2 + Desktop + temp_db) 設計仕様書
- [セマンティックバージョニング仕様書.md](./docs/設計書/Current/セマンティックバージョニング仕様書.md) - バージョニング統一仕様書

※過去バージョンの設計文書は `docs/設計書/v2.6/`, `docs/設計書/v2.5/`, `docs/設計書/v2.4/` 配下等にアーカイブ退避されています。

---

## 📄 ライセンス

MIT License
