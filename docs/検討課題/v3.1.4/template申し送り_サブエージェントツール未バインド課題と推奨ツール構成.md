# system-dev-pipeline (template) 申し送りレポート：サブエージェントへのファイル編集ツール未バインド課題と推奨ツール構成

- **起票日**: 2026-12-17
- **起票元プロジェクト**: `bicycle-log`（`v2.3.0` 改訂作業 `REV-1` にて検知）
- **対象プラグイン**: `system-dev-pipeline` (`V3.1.3`)
- **関連規範**: `AGENTS.md` §2（5大エージェント責務境界）・`INV-02`（責務分離・ツール制限）
- **参照資料**:
  - [v2.3改訂基本計画書](./改訂計画/v2.3改訂基本計画書.md)
  - [REV1_要件定義と基本設計のv2.3同期](./改訂計画/REV1_要件定義と基本設計のv2.3同期.md)

---

## 1. 背景・発生事象

`bicycle-log` v2.3.0 の `REV-1`（要件定義書および基本設計書群の同期）において、プラグイン定義サブエージェント `architect` を `invoke_subagent` で起動したところ、**ファイル編集ツールが一切バインドされておらず作業がブロック（FAILED）** されました。

### 発生時に観測されたバインドツール一覧（`architect`）
- **利用可能ツール**: `read_file`, `send_message`, `schedule`, `manage_task`, `search_web`, `generate_image`, `call_mcp_tool`, `list_resources`, `read_resource`
- **欠落していたツール**: `write_file`, `edit_file`（ファイル作成・編集手段が皆無）

なお、`system-dev-pipeline/agents/` 配下の全 4 エージェント定義（`architect.md`, `qa-engineer.md`, `backend-engineer.md`, `ui-designer.md`）が同一のフロントマター形式を採用しているため、本事象は `architect` / `qa-engineer` に留まらず **全 4 サブエージェント共通の構造的課題** となっています。

---

## 2. 根本原因分析（フロントマター仕様の乖離）

プラグイン定義エージェントの Markdown フロントマターを確認したところ、現行の `system-dev-pipeline` と、実際にツールバインドが機能している公式プラグイン（例：`firebase` プラグインの `firestore-rules-author.md`）との間で、フロントマターのキー仕様に乖離が認められました。

| 項目 | `system-dev-pipeline/agents/*.md`（現行・未動作） | `firebase/agents/firestore-rules-author.md`（公式プラグイン例） |
| :--- | :--- | :--- |
| **ツール指定キー** | `enable_write_tools: true`<br>`enable_subagent_tools: false`<br>`enable_mcp_tools: false` (※1) | `tools:` 配下にツール名をリストで明示列挙<br>（`view_file`, `write_to_file`, `replace_file_content`, `grep_search`, `find_by_name`, `list_dir`, `run_command` 等） |
| **エージェント種別** | 指定なし | `mainAgent: true` / `subagent: true` |
| **コマンド実行ポリシー** | 指定なし | `commandExecutionPolicy: auto` |

※1 `qa-engineer.md` / `ui-designer.md` では `enable_mcp_tools: true` が指定されているが、同様に `tools:` 配列が存在しない。

**推定される原因**:
`enable_write_tools: true` というフラグ形式は、`define_subagent` ツールのパラメータ名（`EnableWriteTools`, `EnableMCPTools`, `EnableSubagentTools`）には存在するものの、**プラグインの `agents/*.md` フロントマターではランタイムに解釈されず、最小限の読取専用＋汎用ツールセットへフォールバックしている** と考えられます。

---

## 3. ファイル編集ツール未バインドによる弊害

### 3.1 `architect`（設計スペシャリスト）における弊害
- **SSOT 設計書の更新不能**: `docs/設計書/Current/` 配下の 6 設計書（要件定義書、テーブルスキーマ定義書、バックエンドAPI仕様書、ビジネスロジック仕様書、画面仕様書、技術要件定義書）および `tests/fixtures/golden/` の契約定義を直接編集・作成できません。
- **`INV-02` 違反の誘発**: 代替として `architect` に差分テキストを出力させコンダクターが代理編集する運用を採ると、**コンダクターの設計書・本体コード直接編集禁止（`INV-02`）に抵触** するほか、長文差分の往復によるトークン浪費および転記ミス・行番号ズレが発生します。

### 3.2 `qa-engineer`（品質・監査スペシャリスト）における弊害
- **監査成果物の出力不能**: 3 大レビュー報告書（`docs/reports/`・`docs/plans/`）、テストコード（`tests/e2e/`, `scripts/verify_*.py`）、実結合証跡（`metrics/qa_runtime_evidence.json`）、RCA パターン（`wiki/patterns/`）、および昇格原票（`CLAIM-*.md`）を物理ファイルとして出力できません。
- **Active QA / 2 段階監査プロトコルの崩壊**: `qa-engineer` にファイル編集ツールだけでなく `run_command` もバインドされない場合、`traceability_checker.py`、`harness_guard.py`、`pytest`、`vitest` 等の機械検証を自ら実行できず、Red Team としての独立した自動検証・証拠採取が成立しなくなります。

### 3.3 `backend-engineer` / `ui-designer` への波及弊害
- 全 4 ファイルが同一の `enable_write_tools: true` 形式であるため、`PHASE 4` / `REV-2` で `backend-engineer` や `ui-designer` を起動した際も同様にコード実装・Alembic マイグレーション作成・`openapi-typescript` 型同期・MSW ハンドラ更新・テスト作成が全面ブロックされるリスクがあります。

### 3.4 暫定回避策（`self` サブエージェント流用）によるガバナンス後退
- 今回の `bicycle-log` v2.3.0 `REV-1` では、コンダクター直編集や `define_subagent` クローンを避けるため、ビルトインの `self` サブエージェントへロール指示を与えて暫定回避しました。
- しかし `self` は親（コンダクター）の全ツールをそのまま継承するため、**「`architect` には `run_command` を物理的に持たせない」といったツールレベルのハード制限が失われ、プロンプト依存のソフト制約へ後退する** というガバナンス上の弱点が生じます。

---

## 4. サブエージェント別・推奨ツールバインドマトリクス（最小権限設計）

各サブエージェントの責務（`AGENTS.md` §2）とツール権限の最小化原則に基づき、template 側で各エージェントに持たせるべきツールと物理的に除外すべきツールを以下の通り整理します。

### 4.1 ツールバインド設計一覧

| ロール | 必須バインドツール | 物理的に非バインドとすべきツール | MCP ツール | `hooks.json` との役割分担（多層防御） |
| :--- | :--- | :--- | :---: | :--- |
| **`architect`**<br>（設計スペシャリスト） | ・読取: `read_file`<br>・編集: `write_file`, `edit_file`<br>・連携: `send_message` | ・**`run_command`（絶対禁止 / `INV-02`）**<br>・`invoke_subagent` / `define_subagent`<br>・`call_mcp_tool` | **不要** | `single-writer-guard` により `PROJECT_STATE.md` / `project_state.json` 編集を物理遮断。 |
| **`qa-engineer`**<br>（品質・監査スペシャリスト） | ・読取: `read_file`<br>・編集: `write_file`, `edit_file`（※）<br>・検証: `run_command`（※）<br>・連携: `send_message` | ・`invoke_subagent` / `define_subagent` | **必要**<br>（Chrome DevTools MCP による感覚センサー検証用） | ※ **編集はテスト・報告書・`wiki/`・`metrics/` のみ許可**し、`backend/`・`frontend/` 本体コード改変および `docker compose` 実行は `hooks.json` で物理遮断する。 |
| **`backend-engineer`**<br>（バックエンド実装） | ・読取: `read_file`<br>・編集: `write_file`, `edit_file`<br>・実行: `run_command`<br>・連携: `send_message` | ・`invoke_subagent` / `define_subagent`<br>・`call_mcp_tool` | **不要** | `single-writer-guard` による台帳保護、および `post-edit-harness-guard` による行数（400/550）・空実装（`HG-010`）遮断。 |
| **`ui-designer`**<br>（UI/UX・フロントエンド） | ・読取: `read_file`<br>・編集: `write_file`, `edit_file`<br>・実行: `run_command`<br>・連携: `send_message` | ・`invoke_subagent` / `define_subagent` | **必要**<br>（`browser` / Chrome DevTools MCP 確認・`modern-web-guidance` 連携） | `single-writer-guard` による台帳保護、および `post-edit-harness-guard` による行数（250/350）・直書きモック（`HG-002`）遮断。 |

> [!NOTE]
> **ツール名の環境差分に関する確認事項**:
> Antigravity の組み込みツール名は `read_file` / `write_file` / `edit_file` / `run_command` ですが、公式プラグイン（`firebase/agents/firestore-rules-author.md` 等）のフロントマターでは `view_file` / `write_to_file` / `replace_file_content` / `grep_search` / `find_by_name` / `list_dir` / `run_command` が記載されています。template 改修時は、現行 Antigravity ランタイムがプラグイン `agents/*.md` の `tools:` リストでどちらのツール識別子を解決するか、実機スモークで必ず確認してください。

---

## 5. template プロジェクト向け推奨改修アクション

1. **Action 1: `agents/*.md` 4 ファイルのフロントマター刷新**
   - `system-dev-pipeline/agents/` 配下の `architect.md`, `qa-engineer.md`, `backend-engineer.md`, `ui-designer.md` について、未解釈の `enable_write_tools` 等を `tools:` 明示リスト形式へ移行し、`subagent: true` および必要に応じた `commandExecutionPolicy` を設定する（`architect.md` には `run_command` を絶対に含めない）。
2. **Action 2: `qa-engineer` 向け `hooks.json` パス／コマンドガードの強化**
   - `qa-engineer` へ `write_file` / `edit_file` と `run_command` を付与する一方、`INV-02` の「本体コード直接改変禁止・`docker compose` 直接実行禁止」をプロンプトだけでなく `hooks.json`（PreToolUse フック）で物理強制する仕組みを検討する。
3. **Action 3: プラグインリリース前スモークチェックの標準化**
   - `system-dev-pipeline` の更新時、4 エージェントそれぞれを単発起動し「現在バインドされているツール一覧」を出力させて、意図した最小権限ツールがすべて揃っている（かつ禁止ツールが含まれない）ことを機械確認するテスト手順を整備する。
4. **Action 4: 改修完了までの暫定運用ガイド明記**
   - プラグイン側修正が適用されるまでの間、既存プロジェクトでは `define_subagent` クローンを禁止した上で `TypeName: "self"` にロール規範と禁止事項を注入して委譲する暫定運用を許容・明記する。
