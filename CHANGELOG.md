# 改訂履歴 (CHANGELOG)

本ドキュメントは、`system-dev-pipeline` テンプレートリポジトリにおける初回リリース（`v1.0`）から現在（`v3.1.4`）までのバージョンごとの主要改訂履歴をまとめたものです。  
詳細な適合知見の系譜は [FEEDBACK_LEDGER.md](./.agents/plugins/system-dev-pipeline/FEEDBACK_LEDGER.md) を、全体アーキテクチャは [README.md](./README.md) を参照してください。

---

## バージョン一覧サマリ

| バージョン | リリース日 | コミット | 主要テーマ |
| :--- | :--- | :--- | :--- |
| **v3.1.4** | 2026-12-17 | `リリース確定` | サブエージェントツール未バインド修正・`wf_parallel_build.py` 成果物消失バグ是正およびスモークゲート標準化 |
| **v3.1.3** | 2026-12-13 | `c2144fc` | Profile A セキュリティ・認証バグ是正（`allUsers`付与防止・IAP JWT検証401防止）およびREV-6リリース文書改訂標準化 |
| **v3.1.2** | 2026-12-09 | `87fc3a4` | Antigravity新機能統合（Plugins 1.1.0 & Hooks / Dynamic Workflows / Orchestrator）・ハーネス整合性確立・SSOTスリム化 |
| **v3.1.1** | 2026-11-28 | `80104e7` | Target Brief 導入・`architect` 専任化・権限回避クローン禁止（OPT-2 & OPT-3） |
| **v3.1.0** | 2026-11-13 | `ae23698` | Live Invariant Probe・環境適応耐性（Core-Absorbed Resilience）・3 ステージ体系統合 |
| **v3.0.1** | 2026-11-10 | `693943b` | ハーネス死角克服・SHA-256 署名証跡生成・Pre-Review Readiness Gate 新設 |
| **v3.0.0** | 2026-11-10 | `3d75cd2` | 実行契約駆動パイプライン・2.5 層プロファイル・`REV-1`〜`REV-6` & 5 大 Invariants Gate |
| **v2.6.2** | 2026-11-05 | `deb6ffa` | `complete-revision` 4 大 Invariants Gate・機能等価性監査・AST トートロジーテスト遮断 |
| **v2.6.1** | 2026-10-31 | `0a2fe1d` | Stage/Phase 境界承認ゲート・責務分離厳格化・相対パス/Mermaid 機械遮断 |
| **v2.6.0** | 2026-10-26 | `0927881` | 次世代 AI ハーネス導入（`harness_guard.py`, `traceability_checker.py`, `state_manager.py`, ブラウザ感覚センサー） |
| **v2.5.0** | 2026-10-25 | `d91ecf5` | 定量測定エンジン 4 モジュール分割・パイプライン全域総点検・Hub 知見 5 件統合 |
| **v2.4.2** | 2026-10-24 | `5247b03` | 定量測定・メトリクス集計スクリプト（`metrics_collector.py`）実装 |
| **v2.4.1** | 2026-10-23 | `565953a` | V2.4 導入手順書・要件定義書の補足および `PIPELINE_MANIFEST.json` 整合修正 |
| **v2.4.0** | 2026-10-23 | `33b2e31` | SemVer 2.0.0 完全準拠・決定論/セマンティック 2 系統分離・Hub 知見統合 |
| **v2.3** | 2026-10-18 | `d529591` | Central Knowledge Hub・3 段階意味的整合性監査・Immutable Core / Local Overlay |
| **v2.2** | 2026-10-15 | `0f486e4` | Shift-Left 静的スケルトン基盤・2 層プロファイル体系（Profile A〜E）・画面グランドデザイン |
| **v2.1** | 2026-10-11 | `f41467b` | 5 大エージェント協調モデル完成・3 大レビューゲート・WikiSkill・定量測定機構導入 |
| **v2.0** | 2026-10-04 | `11938d1` | マルチエージェント体制刷新（`architect`, `ui-designer`, `qa-engineer`）・状態管理テンプレート導入 |
| **v1.1** | 2026-09-30 | `f24b96a` | Git 運用自動化スキル（`dev-git-init`, `dev-git-release`）・Git 運用基準書・`README.md` 追加 |
| **v1.0** | 2026-09-25 | `dc1a85d` | 初版リリース（PHASE 1〜8 スキル・基本開発規約・設計書テンプレート一式） |

---

## 詳細改訂履歴

### v3.1.4 (2026-12-17)
- **4サブエージェント定義の公式フロントマター `tools:` 刷新・最小権限バインド回復 (`[REQ-F-314-01]`)**:
  - `.agents/plugins/system-dev-pipeline/agents/*.md` の非対応キー（`enable_write_tools`, `enable_subagent_tools`, `enable_mcp_tools`, `default_model`, `default_workspace`）およびランタイム未登録MCPツール名を排除し、`subagent: true`, `mainAgent: false`, `tools:` 配列へ刷新。
  - `architect` は 4ツール（`read_file, write_file, edit_file, send_message`）で `run_command` を物理除外し、`backend-engineer` / `ui-designer` / `qa-engineer` は 6ネイティブツール（`read_file, write_file, edit_file, run_command, manage_task, send_message`）をバインド。推奨モデルは呼び出し側 `model=` 明示へ統一。
- **`wf_parallel_build.py` 成果物消失バグ是正 & `run_workflow` 完全互換化 (`[REQ-F-314-02]`)**:
  - `wf_parallel_build.py` の `workspace="share"` を `workspace="inherit"` へ変更し、親ワークスペースへの成果物永続化を回復。
  - `wf_parallel_build.py` / `wf_parallel_audit.py` / `wf_self_heal_loop.py` に呼び出し側 `model=` 明示指定と `WORKSPACES[0]` ベースのインラインヘルパーを実装し、`__file__` 未定義・`_metrics_helper` import 不可問題を解消。
- **`browser` 責務整合（案A） & 事後境界検証強化 (`[REQ-F-314-03]`)**:
  - `ui-designer.md` / `qa-engineer.md` / `rules/AGENTS.md` を案A（`browser` 操作はコンダクター統括、両ロールは Chrome DevTools MCP 診断に専念）へ統一し、`qa-engineer` 実行後の `git diff --name-only` 境界検証を規範化。
- **静的回帰テスト・リリース前実機スモーク標準化 & バージョン同期 (`[REQ-F-314-04]`, `[REQ-NF-314-01]`)**:
  - `tests/test_v314_agents_and_workflows.py` を新設し、プラグイン改訂リリース前の 4ロール＋`run_workflow` 3本の実機スモークを必須ゲート化。`.env` / `plugin.json` / `PIPELINE_MANIFEST.json` / `docs/設計書/Current/` を `3.1.4` へ同期（`rules/AGENTS.md` 12,806 bytes）。

### v3.1.3 (2026-12-13)
- **Cloud Run `allUsers` 権限付与防止の多層防御 (`[REQ-F-313-01]`)**:
  - `hooks/cli_safety_guard.py` を強化し、Cloud Run への `--allow-unauthenticated` および `allUsers` に対する `roles/run.invoker` 付与コマンドを物理遮断（`--no-allow-unauthenticated` や `remove-iam-policy-binding` は許可）。
  - `本番適用作業手順書.md`、`dev-phase7-release/SKILL.md`、`dev-db-overwrite/SKILL.md`、`dev-review-system/SKILL.md`、`システム総合レビュー結果報告書.md.template` へ `--no-allow-unauthenticated` 強制と `allUsers` 禁止監査を統合（事前適用済みの修正を本改訂記録へ正式統合）。
- **Profile A IAP JWT (ES256 / JWK) 検証 401 根治 & FE例外可視化 (`[REQ-F-313-02]`, `[REQ-F-313-03]`)**:
  - `skeletons/profile-a/backend/requirements.txt` に `PyJWT[crypto]>=2.8.0` を追加し、`core/auth.py` で `certs_url="https://www.gstatic.com/iap/verify/public_key-jwk"` および `payload.get("iss") == "https://cloud.google.com/iap"` 検証を実装。
  - `skeletons/profile-a/backend/tests/test_auth_iap.py`（ES256/JWK 署名正常系・不正 `iss` 401・ヘッダー欠如 401）を新設し、`dev-review-system/SKILL.md` 等へ監査項目を追加。
  - `agents/ui-designer.md` に `.catch(console.error)` 等の例外握りつぶし・API失敗時の空リスト描画を禁止し、明示的なエラーバナー／リトライUIを必須化する規範を追記。
- **REV-6 リリース文書改訂手順の標準化 & バージョン同期 (`[REQ-F-313-04]`, `[REQ-NF-313-01]`)**:
  - `システム改訂運用基準書.md`、`scripts/state_revision.py`（`skeletons/common/scripts/` 同期）、および `skills/dev-git-release/SKILL.md` に GitHub push 前の `README.md`・`CHANGELOG.md` 改訂必須ステップを組み込み。
  - `.env`、`plugin.json`、`PIPELINE_MANIFEST.json`、および `docs/設計書/Current/`（[ProfileA詳細設計書.md](./docs/設計書/Current/ProfileA詳細設計書.md), [レビューシステム設計書.md](./docs/設計書/Current/レビューシステム設計書.md), [エージェント設計書.md](./docs/設計書/Current/エージェント設計書.md)）を `3.1.3` へ同期し、検証テスト（`tests/test_v313_bugfixes.py`）を追加。

### v3.1.2 (2026-12-09)
- **Agent Plugins 1.1.0 & `hooks.json` 4フック導入 (`[REQ-F-312-01]`, `[REQ-NF-312-03]`)**:
  - `hooks.json` を新設し、決定論的ガード 4本（`single_writer_guard.py`, `scope_elevation_guard.py`, `cli_safety_guard.py`, `post_edit_harness_guard.py`）を `timeout: 5` 秒以内で配備（`project_state.json` 不在環境では即 `allow`）。
  - `plugin.json` を Antigravity 公式スキーマ準拠（`version: "3.1.2"`, `displayName`, 非公式配列除外）へ刷新し、重複ロール定義 `agents/conductor.md` を整理。
- **Dynamic Workflows (`run_workflow`) & メトリクス計測死角解消 (`[REQ-F-312-02]`, `[REQ-F-312-04]`)**:
  - 定型並列ワークフロー 3本（`wf_parallel_build.py`, `wf_parallel_audit.py`, `wf_self_heal_loop.py`）および `_metrics_helper.py` を新設し、`metrics/workflow_runs.jsonl` へ稼働実績を記録・`metrics_collector.py`（`WorkflowRunsParser`）へ統合集計。
- **Orchestrator (Plan-Execute) 運用3原則とハーネス整合性確立 (`[REQ-F-312-03]`, `[REQ-F-312-06]`, `[REQ-F-312-07]`)**:
  - 旧 `plan_mode` 全面禁止を撤廃し、Orchestrator 運用3原則とオーケストレーション3層選定マトリクス（`invoke_subagent` / `run_workflow` / `/swarm`）を標準化。
  - `file:///` vs 相対パス境界、`browser` vs `chrome-devtools-plugin`、`update_steps`/`automation`/`/learn` 境界を明確化し、2段階行数制限（250/350・400/550）・`Stage 1/2/3`・`/api/health?deep=true`・`2.5層` 表記を全ドキュメントで統一。
- **Knowledge Hub 探索接続 & SSOT スリム化 (`[REQ-F-312-05]`, `[REQ-NF-312-01]`, `[REQ-NF-312-02]`, `[REQ-NF-312-04]`)**:
  - `reconciler_core.py` の `LOCAL_FEEDBACK_RULES.md` 自動探索同期パス（`~/.gemini/config/rules/`）と `dev-phase1-setup` 出力先を是正。
  - `CORE_INVARIANTS.md` を `rules/AGENTS.md` へ統合して 12,373 bytes へ圧縮し、`HG-012`（20,000B WARN / 23,500B BLOCK）を `harness_guard.py` および `reconciler_core.py` に実装。
  - `state_manager.py` を 4モジュール（`state_manager.py`, `state_core.py`, `state_probe.py`, `state_revision.py`）へ分割し全スクリプトを 400行以下へ統一（`skeletons/common/scripts/` 同期＆`v3.1.1` 以前台帳の後方互換維持）。

### v3.1.1 (2026-11-28)
- **OPT-2（コンテキスト肥大化・間接トークン増幅の抑制）**:
  - サブエージェント委譲時の **Target Brief**（対象要件 ID・対象ファイルパス・設計書行範囲・完了条件）の注入を必須化。
  - `backend-engineer` / `ui-designer` における設計書全量フルロードを禁止し、`StartLine`/`EndLine` 指定による部分読込を徹底。
  - `qa-engineer` に機械的キー照合を先行させる **2 段階監査プロトコル** を導入。
- **OPT-3（最小権限原則 `INV-02` 維持と委譲ガバナンス強化）**:
  - `architect` を設計書 Markdown 専任とし、Golden Fixture 生成・構文検証および RTM 検証（`traceability_checker.py --mode design`）の統括責務をコンダクターへ集約。
  - 権限回避を目的とした `define_subagent` によるクローンエージェントの動的定義を `CORE_INVARIANTS.md`（`INV-02`）等で原則禁止とし、「1 サブエージェント＝1 成果物」原則を明文化。
- **バージョン同期と検証**:
  - `.env`（`APP_VERSION=3.1.1`）、`plugin.json`、状態台帳（`project_state.json` / `PROJECT_STATE.md`）、[エージェント設計書.md](./docs/設計書/Current/エージェント設計書.md) を `3.1.1` に同期し、自動検証テスト（`tests/test_v311_pipeline.py`）を追加。

### v3.1.0 (2026-11-13)
- **Live Invariant Probe への昇格**:
  - `state_manager.py verify-review-readiness` を静的検査から **実プロセス一時起動＋Deep Health 実 DB クエリ疎通（`/api/health?deep=true`）＋stderr 例外捕捉** を行うサーバー実動検証エンジンへ強化。
- **環境適応耐性（Core-Absorbed Resilience）の標準化**:
  - 共通スケルトン（Profile A / Profile D）の `core/config.py` に `Smart Database URL & Path Resolver` を標準配備し、コンテナとホスト OS 間のパス差異をテスト側でマスキングせず本体側で自律吸収する構成へ刷新。
- **起動時フェイルファスト検証（Fail-Fast Lifespan Probe）**:
  - FastAPI `lifespan` フックでの初期 DB 接続疎通検証と `/api/internal/health` による実 DB クエリ検証を義務化。
- **3 ステージテスト体系への統合**:
  - Stage 1（Unit & Contract）➔ Stage 2（Readiness Live Probe）➔ Stage 3（Full-Stack E2E & Sensorial）の 3 段階体系へ統合整理。

### v3.0.1 (2026-11-10)
- **ハーネス死角克服強化**:
  - `harness_guard.py`、`state_manager.py`、`traceability_checker.py` および共通スケルトン配下のスクリプト群を同報同期・強化。
- **証跡・Pre-Review ゲートの整備**:
  - SHA-256 署名チェックサム付き `metrics/qa_runtime_evidence.json` の機械生成、モック管理の厳格化、および `REV-4` 実機レビュー前の Pre-Review Readiness Gate を新設。
- **ドキュメント精査の 2 段階分離**:
  - 文書衛生整理（一時ファイル・バージョン番号付きファイル排除）と対話的改修差分反映・相互整合性監査の 2 段階へ責務分離。

### v3.0.0 (2026-11-10)
- **軽量・実行契約駆動パイプライン（Executable Contract-Driven Pipeline）**:
  - Stage 1.5 インプロセス実 I/O・物理ファイル生成スモーク、Executable Golden Fixtures（`tests/fixtures/golden/`）、`qa_runtime_evidence.json` を導入。
- **2.5 層プロファイル体系**:
  - 実証済み Core Profile（A〜E）に複合構成固有の物理検証ガードを付与する Capability Traits（`+trait:local-api`, `+trait:media-export`, `+trait:frame-render`, `+trait:external-cli`, `+trait:dual-mode-workspace`）を導入。
- **AI ハーネス V3 & 弾力的行数ガード**:
  - 2 段階行数緩衝帯（FE 250 WARN / 350 BLOCK、BE 400 WARN / 550 BLOCK）へ移行し、空実装・縮退実装（`pass`, `...`, `NotImplementedError`, 空 JSX ハンドラ）を物理遮断する `HG-010` を配備。
  - AST 解析による「有効テスト関数直結バインド」RTM と浅いアリバイテスト機械除外、動的カバレッジ連携・異常系比率 20% 以上を機械検証。
- **6 段階標準改訂パイプライン（`REV-1`〜`REV-6`）**:
  - `REV-4`（開発サーバー起動・ユーザー実機レビュー・改修）を独立新設し、`complete-revision` 時に **5 大 Invariants Gate**（成果物実在、メトリクス算出、未処理知見ゼロ、`REV-4` ユーザー承認、`qa_runtime_evidence.json` 検証）を強制。
- **スコープ境界自律昇格 & Hub 知見本流統合**:
  - 操作パス監視による自律昇格ガード（`HG-011`）と O(1) 動的レンダリングキャッシュ規約（`PAT-SYS-015`, `PAT-SYS-016`）を含む累計 32 件の Hub 知見を本流統合し、`LOCAL_FEEDBACK_RULES.md` をクリーンリセット。正本設計書タイトルの個別バージョン表記を廃止し SemVer 一元化を確立。

### v2.6.2 (2026-11-05)
- **改訂終端 Invariants Hard Gate 実装**:
  - `state_manager.py complete-revision` に 4 大 Invariants（成果物実在・メトリクス算出・未処理 Promotion 原票ゼロ・状態台帳整合）の機械検証を実装（`PAT-SYS-013`）。
- **品質・監査・テスト機構の抜本強化（計 9 件の知見統合）**:
  - 機能等価性マトリクス監査による縮退リファクタリング遮断（`PAT-CODE-002`）、5 大適合性診断＋2 択プロファイル提案フォーマット（`PAT-SYS-012`）、Profile D 本番 IPC モック二重防御（`PAT-SYS-014`）。
  - サブ要件 ID（`[REQ-Fxx-xx]`）採番体系（`PAT-TEST-002`）、AST 解析によるトートロジーテスト排除（`PAT-TEST-003`）、モック OFF 実データ E2E ジャーニー必須化（`PAT-TEST-004`）、UUID 分離一時実ファイル DB テスト（`PAT-QA-003`）、メトリクス同期 JSON エイリアスキー対応（`PAT-METRICS-001`）。

### v2.6.1 (2026-10-31)
- **ガバナンス・責務分離の厳格化（計 8 件の知見統合）**:
  - Stage/Phase 境界の厳格遵守（GitHub push・本番デプロイ等の不可逆操作前の明示承認、`PAT-SYS-008`）。
  - コンダクターによるコード・設計書直接編集の原則禁止（`PAT-SYS-009`）、QA エージェントのコード直接改変禁止（`PAT-QA-001`）。
- **ドキュメント・テスト・インフラ規約の機械化**:
  - ドキュメント内リンクの相対パス強制（`PAT-DOC-002`）および Mermaid 特殊記号ラベルのダブルクォート強制（`PAT-DOC-003`）を `harness_guard.py` へ実装。
  - 設計書 SemVer 一元管理（`PAT-SYS-007`）、3 階層深層アサーション規範（`PAT-SYS-010`）、Litestream 正規起動構文標準化（`PAT-SYS-011`）。

### v2.6.0 (2026-10-26)
- **次世代 AI ハーネス基盤の導入**:
  - `harness_guard.py` による Hard Gate 物理遮断、`traceability_checker.py` による要件トレーサビリティ（RTM）機械検証を導入。
  - Chrome DevTools MCP を用いた **ブラウザ感覚センサー**（コンソールエラー 0 件、WCAG AA コントラスト比 4.5:1、A11y ツリー計測）を導入。
  - `state_manager.py` による構造化状態台帳（機械正本 `project_state.json` ＋自動生成ビュー `PROJECT_STATE.md`）と **Single Writer 原則** を確立。

### v2.5.0 (2026-10-25)
- **定量測定エンジンのリファクタリングと全域総点検**:
  - `metrics_collector.py` を 4 モジュール構成へ分割整理し、パイプライン全コード総合レビューおよび全域多次元総点検の結果を反映。
- **Hub 蓄積知見 5 件の本流統合**:
  - FastAPI 標準イディオムと Ruff 設定の競合抑止（`PAT-SYS-002`）、`.gitignore` の `!package-lock.json` ホワイトリスト保護（`PAT-SYS-003`）、カレントディレクトリ非依存の E2E パス解決（`PAT-SYS-004`）、`.env.example` からの Dual Provisioning 自己修復（`PAT-SYS-005`）、Profile D 二段階ハイブリッド検証規約（`PAT-SYS-006`）。

### v2.4.2 (2026-10-24)
- **定量測定・メトリクス集計スクリプト実装**:
  - 会話ログおよび成果物から開発健全性スコア（リソース効率・品質堅牢性・ナレッジ進化・ガバナンス）を算出する `metrics_collector.py` を実装し、`dev-metrics-collector` スキルと `dev-phase8-rules` を連携強化。

### v2.4.1 (2026-10-23)
- **V2.4 導入ドキュメント・マニフェスト補正**:
  - V2.4 導入手順書・要件定義書の補足整理と `PIPELINE_MANIFEST.json` のバージョン整合を修正。

### v2.4.0 (2026-10-23)
- **セマンティックバージョニング（SemVer 2.0.0）完全準拠**。
- **2 系統物理分離と実運用知見の本流統合**:
  - 決定論的バグ（Linter/テストコードへ直接吸収）とセマンティック知見（Wiki 起票）の 2 系統分離（`PAT-002`）。
  - サイレントモックフォールバック禁止（`PAT-MOCK-001`）、デイライト視認性確保の明暗ペア指定（`PAT-UI-001`）、`PROJECT_STATE.md` の改訂履歴表対象外化（`PAT-REV-001`）、DTO/パーサー物理分離（`PAT-CODE-001`）、Profile D 実ファイル WAL DB テスト（`PAT-TEST-001`）を統合。

### v2.3 (2026-10-18)
- **Central Knowledge Hub & 二層プラグインアーキテクチャ**:
  - **Immutable Core + Local Overlay** 構造を導入し、`FEEDBACK_LEDGER.md`、`PIPELINE_MANIFEST.json`、`pipeline-reconciler.sh` による知見還流・自動退役機構を構築。
  - 知見原票（`CLAIM-*.md`）に対する **3 段階意味的整合性監査** と `ask_question` モーダル承認ゲートを導入。
- **運用耐性知見の統合**:
  - 外部 CLI 実行時の非対話フラグ強制・`2>/dev/null` 禁止・`schedule` タイムアウト保護（`PAT-SYS-001`）、PHASE 1 初期セットアップ時の静的設計雛形コピー廃止（`PAT-DOC-001`）を統合。

### v2.2 (2026-10-15)
- **Shift-Left 静的スケルトン基盤 & 2 層プロファイル体系**:
  - 定常的コア規範（第 1 層）＋システム展開プロファイル **Profile A〜E**（第 2 層）の 2 層構造を確立し、各プロファイルの静的スケルトン基盤を配備。
  - 画面グランドデザイン準拠の画面仕様書標準化および MSW（Mock Service Worker）によるモック透過切替制御基盤を導入。

### v2.1 (2026-10-11)
- **5 大エージェント協調モデル完成 & 3 大レビューゲート**:
  - `conductor`（統括）と `backend-engineer`（BE 実装）を独立定義し、5 大エージェント協調モデルを確立。
  - 3 大レビューゲート（`dev-review-arch`, `dev-review-code`, `dev-review-system`）を新設。
- **自己進化ループ・定量測定機構の導入**:
  - WikiSkill 群（`wiki-maintainer`, `wiki-proposer`, `wiki-compactor`）および定量測定スキル（`dev-metrics-collector`）を追加。

### v2.0 (2026-10-04)
- **マルチエージェント分業体制への刷新**:
  - 単一エージェント構成から、`architect`、`ui-designer`、`qa-engineer` を含むマルチエージェント体制へ移行。
  - `PROJECT_STATE.md` および `TEMPLATE_PROMOTIONS.md` テンプレート、システム改訂手順書 V2 を導入。

### v1.1 (2026-09-30)
- **Git 運用自動化とドキュメント整備**:
  - `dev-git-init`、`dev-git-release` スキルおよびシステム改訂・Git 運用基準書を追加。
  - リポジトリルートの `README.md` を作成。

### v1.0 (2026-09-25)
- **初版リリース**:
  - `system-dev-pipeline` プラグインの初期構成（PHASE 1〜8 スキル、`dev-doc-reviewer`、`dev-db-overwrite`、基本開発規約、要件定義書・設計書・運用手順書テンプレート一式）を公開。
