# Antigravity ハーネス整合性及びパイプライン内部矛盾調査レポート

- 作成日: 2026-12-08
- 対象: `system-dev-pipeline` V3.1.1（[plugin.json](../../../.agents/plugins/system-dev-pipeline/plugin.json)） vs Antigravity 最新ハーネス・組み込みスキル群
- 関連文書: [Antigravity新機能導入評価レポート.md](./Antigravity新機能導入評価レポート.md)

本レポートは、Antigravity の最新 AI ハーネス機能および組み込みスキル群と `system-dev-pipeline`（V3.1.1）の定義を比較し、**①相互干渉（バッティング・上書き/サイレント失効・重複）**、**② Antigravity 側へ譲渡すべき機能**、および **③ `system-dev-pipeline` 内部の定義矛盾・冗長化** を網羅的に調査した結果をまとめたものである。

---

## 1. エグゼクティブサマリ

調査の結果、Antigravity との間に **バッティング 4件・サイレント失効/上書き 6件・重複 7領域**、および `system-dev-pipeline` 内部に **仕様矛盾 7件・冗長化 3領域** が確認された。特に優先対処が必要な最重大リスク TOP 5 は以下の通りである。

| 優先度 | ID | 区分 | 事象の概要 | 主な影響 |
| :---: | :---: | :--- | :--- | :--- |
| **1** | `O-01` / `O-02` | サイレント失効 | `LOCAL_FEEDBACK_RULES.md`、`CORE_INVARIANTS.md`、プロジェクト `./rules/AGENTS.md` が Antigravity 自動探索パス外にあり未読込 | ナレッジ還元（Overlay）や不変原則が実行時に機能していない |
| **2** | `C-01` | バッティング | `AGENTS.md` §8.5 の `enter_plan_mode` / `exit_plan_mode` 反復禁止が Antigravity 標準の `<plan_execute_protocol>` と正面衝突 | Orchestrator（Plan-Execute）運用時にルール違反またはキャッシュ劣化を誘発 |
| **3** | `O-03` | 上限迫近 | `rules/AGENTS.md` が **20,565 bytes** に達し、Antigravity 単一ルール上限 **24,000 bytes** の **85.7%** を消費 | 行数のみ監視（220行上限）しているため、バイト超過時の末尾自動切り捨てを防げない |
| **4** | `I-01` / `I-02` | 内部矛盾 | `dev-review-code` 内の 250行/350行 自己矛盾、および `dev-phase6-testing` で `qa-engineer` に禁止対象の `docker compose` 実行を指示 | レビュー判定の揺れと `INV-02`（権限分離）の形骸化 |
| **5** | — | 機能譲渡 | ガードレール強制（`hooks.json`）、進捗UI（`update_steps`）、並列制御（`run_workflow`）、ブラウザ検証（`browser` / `chrome-devtools-plugin`）を未譲渡 | プロンプト肥大化・トークン浪費・保守負荷の増大 |

---

## 2. Antigravity ハーネス・組み込みスキル vs `system-dev-pipeline` の相互関係調査

### 2.1 バッティングして互いに打ち消し合う項目（Conflicts）

| ID | 重要度 | Antigravity 側仕様 | `system-dev-pipeline` 側定義 | 衝突の内容と実害 |
| :--- | :---: | :--- | :--- | :--- |
| **`C-01`** | **重大** | `<plan_execute_protocol>`（Plan-Execute Orchestrator）が `enter_plan_mode` / `exit_plan_mode` による計画モデル・実行モデル間のハンドオフと定期レビュー（`[plan review due]`）を標準制御 | [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) §8.5（L127）および [conductor.md](../../../.agents/plugins/system-dev-pipeline/agents/conductor.md) §1.1（L25）が、コンテキスト 10 万トークン超または `REV-2` 以降での `enter_plan_mode` / `exit_plan_mode` 呼び出しを禁止 | ハーネス側が要求する `[plan review due]` での `enter_plan_mode` 即時呼び出しと、パイプライン規約の禁止条項が真っ向から衝突する。結果として実行モデルが規約違反に陥るか、Orchestrator の安全停止機構が阻害される。 |
| **`C-02`** | **中** | `<communication_style>` がチャット応答での全ファイル参照に `file:///` スキームのクリック可能リンクを必須化 | `INV-10`（[CORE_INVARIANTS.md](../../../.agents/plugins/system-dev-pipeline/rules/CORE_INVARIANTS.md) L20）、[AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) §1（L15）、[harness_guard.py](../../../.agents/plugins/system-dev-pipeline/scripts/harness_guard.py)（L30 `ABSOLUTE_PATH_PATTERN`）が `file:///` および OS 絶対パスを全面禁止 | 本来 `INV-10` は設計書・仕様書等の Markdown ファイル内のリンク規約であるが、一部表現が「Markdown 内の絶対パス禁止」と広く解釈されやすく、チャット応答の `file:///` 必須規約と混同・衝突する。適用境界（チャット応答＝`file:///`、リポジトリ内 `.md`＝相対パス）の明文化が必要。 |
| **`C-03`** | **中** | `<subagents>` の `browser` 説明が、Web UI の操作・確認・検証タスクを `browser` サブエージェントへ即時委譲するよう規定 | [dev-phase5-walkthrough/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase5-walkthrough/SKILL.md) §0（L21-25）、[ui-designer.md](../../../.agents/plugins/system-dev-pipeline/agents/ui-designer.md)（L30）、[qa-engineer.md](../../../.agents/plugins/system-dev-pipeline/agents/qa-engineer.md)（L36）が Chrome DevTools MCP ツール（`navigate_page`, `list_console_messages`, `evaluate_script`, `take_snapshot`）の直接呼び出しを指示 | 「`browser` サブエージェントへ委譲すべきか」「エージェント自身が Chrome DevTools MCP を直接叩くべきか」で指示が割れ、コンダクターやサブエージェントの動作が一定しない。 |
| **`C-04`** | **中** | `<subagents>` にプラグインの `agents/` 配下が自動登録される。ワークスペース指定の正規値は `inherit` / `branch` / `share` | メインエージェントである `conductor` が [conductor.md](../../../.agents/plugins/system-dev-pipeline/agents/conductor.md)（L8 `default_workspace: main`）として定義され、[plugin.json](../../../.agents/plugins/system-dev-pipeline/plugin.json)（L7）の `agents` 配列にも登録されている | ①メインエージェント自身が `<subagents>` 一覧に露出して自己再帰呼び出しのリスクを生む。②`default_workspace: main` は Antigravity 仕様外の値であり、意図したワークスペース制御と不整合を起こす。 |

---

### 2.2 機能を上書き・無効化・サイレント失効させている項目（Overwrites / Silent Disabling）

| ID | 重要度 | 対象ファイル・機構 | 発生している無効化・サイレント失効の内容 |
| :--- | :---: | :--- | :--- |
| **`O-01`** | **重大** | `LOCAL_FEEDBACK_RULES.md`<br>([reconciler_core.py](../../../.agents/plugins/system-dev-pipeline/scripts/reconciler_core.py), [dev-phase1-setup](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase1-setup/SKILL.md), [dev-phase8-rules](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase8-rules/SKILL.md)) | Knowledge Hub が生成する `LOCAL_FEEDBACK_RULES.md` の出力先は `~/.gemini/knowledge-hub/overlay/LOCAL_FEEDBACK_RULES.md` である。しかし Antigravity のルール自動探索パスは **ワークスペース内の `.agents/` / `AGENTS.md` / `GEMINI.md`** および **グローバル `~/.gemini/config/`** のみであり、`~/.gemini/knowledge-hub/` への探索・symlink 参照は行われないため、承認・再生成された知見が次案件のプロンプトへ一切ロードされない。 |
| **`O-02`** | **重大** | [CORE_INVARIANTS.md](../../../.agents/plugins/system-dev-pipeline/rules/CORE_INVARIANTS.md) (4,898 bytes)<br>及び `./rules/AGENTS.md` (2,568 bytes) | ① Antigravity 公式プラグイン仕様（`plugins.md`）はプラグイン内 `rules/` への統合 `AGENTS.md`（または `GEMINI.md`）配置を推奨しており、別名ファイル `CORE_INVARIANTS.md` の読込保証は弱い。② [dev-phase1-setup/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase1-setup/SKILL.md) §5.3（L75）が配置するプロジェクト側 `./rules/AGENTS.md` は Antigravity の探索対象（ルート直下 `AGENTS.md` または `.agents/rules/*.md`）から外れており、生成されても自動で有効化されない。 |
| **`O-03`** | **高** | [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) バイト上限超過リスク | Antigravity のルール仕様（`rules.md`）は **単一ルールファイル 24,000 bytes 上限**（超過時は行境界で自動切り捨て）および **総ルール予算 20,000 tokens** を定めている。現行の `rules/AGENTS.md` は **20,565 bytes（145行）** に達しており、上限の **85.7%** を消費している。一方、`reconciler_core.py` の `audit_budget` は「220行」という行数のみを検査しているため、1行が長い日本語ルールが追加されると行数制限内でも Antigravity 側で末尾がサイレント切り捨てられる。 |
| **`O-04`** | **高** | [architect.md](../../../.agents/plugins/system-dev-pipeline/agents/architect.md) / [qa-engineer.md](../../../.agents/plugins/system-dev-pipeline/agents/qa-engineer.md) の権限設定 | 両エージェントともフロントマターで `enable_write_tools: true` が指定されている。そのためツール実行層では `architect` に `run_command` 権限が付与され、`qa-engineer` にもアプリ本体コードの編集権限が付与される。結果として `INV-02` のツール制限はプロンプト上の紳士協定に留まり、機能的な上書き（保護の無力化）が起きている。 |
| **`O-05`** | **中** | [dev-phase1-setup/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase1-setup/SKILL.md) §6（L82）の旧世代設定キー | 案内されている `AGENT_SETTING_POLICY_ASK`, `CASCADE_COMMANDS_AUTO_EXECUTION_EAGER`, `ARTIFACT_REVIEW_MODE_ALWAYS` は旧世代の設定キー名であり、現行 Antigravity 2.0（`app.md`: `always-proceed` / `request-review` / `strict` / `proceed-in-sandbox`、`allow` / `ask` / `deny`）と乖離している。 |
| **`O-06`** | **低** | [plugin.json](../../../.agents/plugins/system-dev-pipeline/plugin.json) の非標準マニフェストキー | `plugin.json` に記述された `"version"`, `"description"`, `"agents": [...]`, `"skills": [...]` は Antigravity 公式スキーマ（`plugins.md`: `name`, `author`, `homepage`, `repository`, `disabled`）にない独自キーであり、ディレクトリ自動探索と二重管理になっている（`PIPELINE_MANIFEST.json` の `3.1.0` と `plugin.json` の `3.1.1` で版数も乖離）。 |

---

### 2.3 重複した機能定義（Redundant / Overlapping Features）

| ID | 機能領域 | Antigravity 側機能 | `system-dev-pipeline` 側機能 | 重複の実態・問題点 |
| :--- | :--- | :--- | :--- | :--- |
| **`R-01`** | 進捗・状態表示 | `update_steps` / `update_focus` | `project_state.json` / `PROJECT_STATE.md` / `state_manager.py` | フェーズやタスクの進捗をユーザーにライブ表示する役割が重複。ただし `project_state.json` は改訂ゲート・機械監査（Invariants Gate）用の永続台帳であるため、UI表示と永続台帳の役割分離が未整理。 |
| **`R-02`** | ブラウザ・UI・A11y監査 | `chrome-devtools-plugin`（`chrome-devtools`, `a11y-debugging`, `debug-optimize-lcp`, `cookie-debugging`）、`modern-web-guidance`、`browser` サブエージェント | `dev-phase5-walkthrough` §0、`ui-designer`（WCAG AA / A11y / モダンUI指針）、`qa-engineer`（感覚センサー検証） | Web 標準ベストプラクティスや DevTools による A11y・LCP・コンソール監査の手順をパイプライン側でも独自定義しており、知見が二重化・陳腐化しやすい。 |
| **`R-03`** | 定期・遅延実行 | `schedule` ツール、`/schedule`、`automation` スキル（`sidecar.json`） | `dev-phase7-release` / `dev-phase8-rules` L42（`/schedule` 定期起動分岐）、`AGENTS.md` §8.5 | タイマー保護（`schedule`）は標準ツールと一致しているが、定期実行（`/schedule` vs `automation` の `sidecar.json` 方式）の連携方法が旧式のまま残っている。 |
| **`R-04`** | 知見蓄積・ルール学習 | `/learn` スラッシュコマンド、スキル/ルール自動探索 | `wiki-maintainer`、`wiki-proposer`、`wiki-compactor`、`pipeline-reconciler.sh` | プロジェクト内で得た教訓の永続化という目的が重複。ただし Knowledge Hub 側は 4分類監査や Tier 1/2 分離を持つため、棲み分け定義が必要。 |
| **`R-05`** | 並列オーケストレーション | `run_workflow`（`parallel`, `pipeline`, `phase`）、`/swarm`、`/teamwork` | `conductor` による手動 `invoke_subagent` ループと `Target Brief` 集約 | BE/FE 並行実装や並列監査の制御フローを `conductor` が毎回 LLM 推論で手動管理しており、コンテキスト肥大と高コストを招いている。 |
| **`R-06`** | ガードレール・静的検証 | `hooks.json`（`PreToolUse`, `PostToolUse`, `Stop`） | `AGENTS.md` の長文禁止規約 ＋ 手動実行 `harness_guard.py` | 禁止事項をプロンプトで毎回読み込ませた上で手動スクリプトを叩く運用になっており、ライフサイクルフックによるゼロ・トークン自動遮断と重複・逆行している。 |
| **`R-07`** | メトリクス計測 | OpenTelemetry (OTel) 出力、`trajectory()` | `dev-metrics-collector`（`transcript.jsonl` 独自パーサー） | トークン・時間・エラーの計測基盤が独自実装のまま残っており、`run_workflow` / `/swarm` 等の独立会話ログを取りこぼすリスクがある。 |

---

## 3. Antigravity 側へ譲渡（委譲・移行）すべき機能の評価

`system-dev-pipeline` の肥大化を抑え、Antigravity ハーネスの進化（ゼロ・トークン強制・モデル最適化・公式UI統合）を最大限活かすため、以下の **7領域** を Antigravity 側へ段階的に譲渡・移行することを推奨する。

| 優先度 | 領域 | 譲渡先（Antigravity 機能） | 譲渡すべき範囲 | `system-dev-pipeline` 側に残すべき独自価値 |
| :---: | :--- | :--- | :--- | :--- |
| **★★★** | **1. 実行時ガードレール・権限強制** | `hooks.json`<br>(`PreToolUse` / `PostToolUse` / `Stop`) | `conductor` の本体コード直接編集ブロック、`architect` の `run_command` 物理遮断、`qa-engineer` の本体コード編集遮断、`HG-011`（非開発モード時の編集検知による自動昇格）、`2>/dev/null` 禁止、編集直後の `harness_guard.py` 軽量チェック | ドメイン固有の静的検査ロジック（2段階行数制限、空実装 `HG-010`、RTM、AST適応度）本体。**「規約をプロンプトで言い聞かせる責務」を削り、フックからスクリプトを呼ぶ構成へ移行する。** |
| **★★★** | **2. 並列・反復ワークフロー制御** | `run_workflow`<br>(`agent`, `parallel`, `pipeline`, `phase`) | `PHASE 4 / REV-2` の BE/FE 並列実装、`PHASE 5.5` の並列コード監査、`dev-doc-reviewer` 等の自律修復ループ（最大5回）のフロー制御 | 各エージェントの専門ロール定義（`architect`, `backend-engineer`, `ui-designer`, `qa-engineer`）、JSON Schema 契約、RTM/Hard Gate 合格基準。 |
| **★★★** | **3. ブラウザ・A11y・Web標準検証** | `browser` サブエージェント / `chrome-devtools-plugin` / `modern-web-guidance` | 実ブラウザ操作（`browser`）、A11y・LCP・Cookie 詳細診断（`a11y-debugging`, `debug-optimize-lcp`）、HTML/CSS/DOM モダン標準（`modern-web-guidance`） | プロジェクト固有の合格基準（`console.error` 0件、WCAG AA 4.5:1、`metrics/qa_runtime_evidence.json` への証跡永続化、Profile D の 2段階切替規約）。 |
| **★★☆** | **4. リアルタイム進捗UI表示** | `update_steps` / `update_focus` | ユーザー向けのライブ作業チェックリスト・現在進行中フェーズの視認性提供 | `state_manager.py` による `project_state.json` 永続化・承認記録・5大 Invariants Gate（機械正本としての状態管理）。 |
| **★★☆** | **5. 計画と定型実行のモデル分離** | Orchestrator (Plan-Execute) | 要件判断・設計判断（Planner）と、決定済みコマンド列・ファイル同期（Executor）のモデル自動切替 | フェーズ境界（`REV-3` 完了等）での `/compact`・セッション分割判断、および `docs/plans/` への成果物記録。 |
| **★☆☆** | **6. 定期実行・バッチ監査** | `automation` (`sidecar.json`) / `schedule` | Knowledge Hub 未処理原票の定期監査や定期メトリクス集計のスケジューリング基盤 | `pipeline-reconciler.sh` による 3段階意味的整合性監査ロジックと `pending_approval/REVIEW-*.md` 出力。 |
| **★☆☆** | **7. トークン・レイテンシ計測基盤** | OpenTelemetry (OTel) / `trajectory()` | サブエージェント・Workflow・Swarm 横断の生テレメトリ収集 | Grade S〜Critical 判定、`PROJECT_STATE.md` への定量サマリ同期、`development_phase_report.md` 生成。 |

---

## 4. `system-dev-pipeline` 内部の定義矛盾・上書き・冗長化調査

Antigravity との外部関係とは独立して、`system-dev-pipeline` 自体のファイル群にも過去のバージョンアップ（V2.x ➔ V3.0.0 ➔ V3.1.1）に伴う取り残しや内部矛盾が多数検出された。

### 4.1 内部矛盾・バッティング（Internal Contradictions）

| ID | 重要度 | 矛盾する箇所 A | 矛盾する箇所 B | 矛盾の詳細と影響 |
| :--- | :---: | :--- | :--- | :--- |
| **`I-01`** | **重大** | [dev-review-code/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-review-code/SKILL.md) §3.1（L38-39）<br>`251〜350行: WARN` / `351行以上: BLOCK` | 同ファイル §4（L86-88）<br>`CLEAN: 250行超過なし` / `BLOCKED: フロント250行超過の放置` | **同一ファイル内で合否基準が自己矛盾している。** V3.0.0 で導入された 2段階緩衝帯（250 WARN / 350 BLOCK）と旧 V2 基準（250行即 BLOCK）が混在。[dev-phase5-walkthrough/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase5-walkthrough/SKILL.md)（L56）にも「1ファイル最大250行制限」の旧表現が残存。 |
| **`I-02`** | **重大** | [dev-phase6-testing/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase6-testing/SKILL.md)（L8, L54）<br>主担当 `qa-engineer` に対し「必ず `docker compose down` および `docker compose up --build -d` を実行」と指示 | [CORE_INVARIANTS.md](../../../.agents/plugins/system-dev-pipeline/rules/CORE_INVARIANTS.md) (`INV-02`)、[AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) §2、[conductor.md](../../../.agents/plugins/system-dev-pipeline/agents/conductor.md) §1.6<br>「サブエージェントによるコンテナ起動停止禁止・コンダクター専任」 | **`qa-engineer` に権限外かつ `INV-02` 違反の操作を命じている。** 実態に合わせて「コンダクターへコンテナ再構成を要請する」手順へ修正が必要。 |
| **`I-03`** | **高** | [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) §4.1.3（L68-71）<br>**3ステージ体系**:<br>`Stage 1` (Unit/TestClient) ➔ `Stage 2` (Live Probe) ➔ `Stage 3` (Full-Stack E2E) | 同一 [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md)（L42, L85, L141）、[backend-engineer.md](../../../.agents/plugins/system-dev-pipeline/agents/backend-engineer.md)（L27）、[qa-engineer.md](../../../.agents/plugins/system-dev-pipeline/agents/qa-engineer.md)（L25）、[dev-phase4-env-build/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase4-env-build/SKILL.md)（L41）、[dev-phase6-testing/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase6-testing/SKILL.md)（L64）<br>**旧2段体系**: `Stage 1.5` (スモーク) / `Stage 2` (実結合E2E) | `Stage 2` という同じ名称が、文書によって **Live Probe** を指す場合と **実結合E2E** を指す場合に分裂している。また `AGENTS.md` L141 では「`Stage 2 Live Probe`」と「`Stage 3 前提モックOFF実結合E2E`」が併記され、テスト体系の用語が完全に混乱している。 |
| **`I-04`** | **高** | [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) §4.1.10（L79）<br>`/api/health?deep=true` | [dev-review-system/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-review-system/SKILL.md)（L44, L100）<br>`/api/internal/health` | ヘルスチェックエンドポイントのパスが不一致。[state_manager.py](../../../.agents/plugins/system-dev-pipeline/scripts/state_manager.py) の Live Probe は両方の URL を試行することでワークアラウンドしている状態。 |
| **`I-05`** | **中** | [AGENTS.md](../../../.agents/plugins/system-dev-pipeline/rules/AGENTS.md) §4.1（L62-79）<br>定常コア設計規範 **10項目** | [dev-phase3-design/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-phase3-design/SKILL.md)（L38, L60）、[dev-review-arch/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-review-arch/SKILL.md)（L3）、[dev-doc-reviewer/SKILL.md](../../../.agents/plugins/system-dev-pipeline/skills/dev-doc-reviewer/SKILL.md)（L31）<br>「定常コア **9項目**」 | V3.0.0〜V3.1.1 で項目追加（#9 環境適応耐性、#10 Fail-Fast 起動時検証）が行われた際、スキル側の「9項目」表記が更新漏れしている。 |
| **`I-06`** | **中** | プロファイル呼称: `2.5層`（`AGENTS.md` §4.2, `dev-phase2-requirements`） vs `2層`（`architect.md` L3, `qa-engineer.md` L3, `dev-review-system` L21） | バージョン表記: `plugin.json` (`3.1.1`) vs `PIPELINE_MANIFEST.json` (`3.1.0` / `invariants_version: 2.0.0`) vs `CORE_INVARIANTS.md` (`V3.0.0`) | バージョンと層呼称の不統一により、どの定義が最新正本かの判定を難しくしている。 |
| **`I-07`** | **中** | `AGENTS.md` §4.1.1 / `HG-001`（BE 400行 WARN / 550行 BLOCK） | [state_manager.py](../../../.agents/plugins/system-dev-pipeline/scripts/state_manager.py) (**869行**)、[traceability_checker.py](../../../.agents/plugins/system-dev-pipeline/scripts/traceability_checker.py) (**426行**)、[reconciler_core.py](../../../.agents/plugins/system-dev-pipeline/scripts/reconciler_core.py) (**410行**) | パイプライン自身の Python スクリプトが自らの行数規約（550行ハード上限・400行ソフト上限）を超過している。`harness_guard.py` の `IGNORE_DIRS` に `.agents` が含まれるため、Dogfooding チェックがバイパスされている。 |

---

### 4.2 内部の冗長化・多重定義（Internal Redundancy）

| ID | 重要度 | 多重定義されている内容 | 重複箇所 | 弊害 |
| :--- | :---: | :--- | :--- | :--- |
| **`D-01`** | **高** | 禁止事項・行数制限・相対パス強制・Mermaid クォート・Target Brief 義務・文字コード規約 | `AGENTS.md` + `CORE_INVARIANTS.md` + `agents/*.md`（5ファイル） + `skills/*/SKILL.md`（19ファイル） + `templates/*.md` | **4〜5重のコピペ定義**が発生しており、`AGENTS.md`（20.5KB）と各エージェント定義（計27KB）で常時コンテキストを圧迫している。また、一部を更新しても他が更新されず `I-01`〜`I-06` の矛盾を生む温床になっている。 |
| **`D-02`** | **中** | 機械的検証項目（相対パス、Mermaid クォート、タイトル個別バージョン排除、行数制限） | `harness_guard.py` vs `dev-doc-reviewer` vs `dev-review-arch` vs `dev-review-code` | スクリプトで機械検査できる項目が複数スキルのチェックリストに自然言語で重複記載されており、レビューのたびに重複コストが発生。 |
| **`D-03`** | **中** | 知見原票生成・クラスタリング手順 | `dev-phase8-rules/SKILL.md` vs `wiki-proposer/SKILL.md` ＆ `wiki-compactor/SKILL.md` | `dev-phase8-rules` 側に手順の要約が再掲されており、スキル間の単一責任（SSOT）が曖昧。 |

---

## 5. v3.1.2 改訂に向けた優先是正ロードマップ

調査結果に基づき、v3.1.2 改訂では以下の 3 段階で是正を実施することを提案する。

1. **Priority 0（即時修正：サイレント失効と重大矛盾の解消）**
   - `LOCAL_FEEDBACK_RULES.md` の配置／参照経路を Antigravity 探索ルート（`~/.gemini/config/` 配下ルールまたは `.agents/rules/` 同期）へ接続し、`O-01` を解消する。
   - `CORE_INVARIANTS.md` の内容・位置づけを整理（`AGENTS.md` への統合または参照明示）し、`dev-phase1-setup` の `./rules/AGENTS.md` 出力先をルート `AGENTS.md` または `.agents/rules/AGENTS.md` へ是正する（`O-02`）。
   - `reconciler_core.py` の `audit_budget` に **24,000 bytes バイト上限監査** を追加し、切り捨てリスクを防止する（`O-03`）。
   - `dev-review-code/SKILL.md`（`I-01`: 250/350行統一）および `dev-phase6-testing/SKILL.md`（`I-02`: `qa-engineer` の `docker compose` 指示をコンダクター要請へ変更）を修正する。

2. **Priority 1（Antigravity ハーネス統合・機能譲渡）**
   - `.agents/plugins/system-dev-pipeline/hooks.json` を新設し、`PreToolUse` / `PostToolUse` で直接編集禁止・`HG-011` 自律昇格・軽量静的チェックをゼロ・トークン強制化する（`R-06`）。
   - `AGENTS.md` §8.5 を改訂し、`enter_plan_mode` / `exit_plan_mode` 全面禁止を撤廃して Orchestrator（Plan-Execute）＋ フェーズ境界 `/compact` 運用へ適合させる（`C-01`）。
   - `conductor.md` のサブエージェント登録・`default_workspace: main` を是正し、`plugin.json` を Antigravity 公式スキーマへ準拠させる（`C-04`, `O-06`）。
   - ブラウザ検証・A11y 監査の指示を `browser` サブエージェント / `chrome-devtools-plugin` / `modern-web-guidance` 委譲ベースへ統合し、`INV-10`（相対パス）とチャットリンク（`file:///`）の適用境界を明文化する（`C-02`, `C-03`, `R-02`）。

3. **Priority 2（内部体系の統一と SSOT リファクタリング）**
   - テストステージ呼称（`Stage 1 / Stage 2 / Stage 3`）、ヘルスチェック（`/api/health?deep=true`）、定常コア 10項目、`2.5層` 呼称、Manifest バージョンを全ファイルで統一する（`I-03`〜`I-06`）。
   - 多重定義（`D-01`〜`D-03`）を単一正本（SSOT）化して `AGENTS.md` のバイト数を大幅に圧縮し、869行に達した `scripts/state_manager.py` をモジュール分割する（`I-07`）。
