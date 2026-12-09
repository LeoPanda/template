# REV-2: 実装・静的検証・スモーク手順書 (v3.1.2)

- **改訂依頼番号**: `v3.1.2` (`PLAN-V312-001`)
- **フェーズ**: `REV-2` (6段階標準改訂パイプライン 第2段階)
- **親計画書**: [00_v3.1.2改訂基本計画書.md](./00_v3.1.2改訂基本計画書.md)
- **前フェーズ**: [REV-1_要件・設計・契約フィクスチャ精査手順書.md](./REV-1_要件・設計・契約フィクスチャ精査手順書.md)

---

## 1. フェーズ目的

REV-1 で確定した設計仕様に基づき、**Wave 1（P0: サイレント失効・重大矛盾解消）➔ Wave 2（P1: Plugins 1.1.0 & `hooks.json`・Orchestrator・ハーネス整合）➔ Wave 3（P2: Dynamic Workflows・メトリクス拡張・4分割・SSOT圧縮）** の順に実装・リファクタリング・スケルトン同期を完了し、`harness_guard.py --all --self-check` を通過させる。

---

## 2. 実施タスクリスト

- [ ] **T2-1 [Wave 1 / P0]: サイレント失効・重大矛盾の即時解消 (`[REQ-F-312-05]`, `[REQ-F-312-07]`, `[REQ-NF-312-01]`)**
  - `reconciler_core.py`, `dev-phase1-setup/SKILL.md`, `dev-phase8-rules/SKILL.md` を修正し、`LOCAL_FEEDBACK_RULES.md` を Antigravity 自動探索パス（`~/.gemini/config/rules/LOCAL_FEEDBACK_RULES.md` 等）へ接続する（`O-01`）。
  - `dev-phase1-setup/SKILL.md` のプロジェクト固有ルール出力先をルート `AGENTS.md` または `.agents/rules/project-rules.md` へ是正する（`O-02`）。
  - `reconciler_core.py`（`audit_budget`）および `harness_guard.py` に **20,000 bytes WARN / 23,500 bytes BLOCK** のバイト上限監査を実装する（`O-03`）。
  - `dev-review-code/SKILL.md` / `dev-phase5-walkthrough/SKILL.md` の 2段階行数制限統一（`I-01`）、`dev-phase6-testing/SKILL.md` の `qa-engineer` 向け `docker compose` 指示のコンダクター要請化（`I-02`）、全ファイルの `Stage 1 / 2 / 3` 統一（`I-03`）、`/api/health?deep=true` 統一（`I-04`）を実施する。

- [ ] **T2-2 [Wave 2 / P1]: Plugins 1.1.0 & `hooks.json` 実装・マニフェスト準拠化 (`[REQ-F-312-01]`, `[REQ-NF-312-03]`)**
  - プラグインルート直下に `.agents/plugins/system-dev-pipeline/hooks.json` を新設し、`hooks/` 配下に 4フック（`single-writer-guard`, `scope-elevation-guard`, `cli-safety-guard`, `post-edit-harness-guard`）を実装する。
  - `plugin.json` から非標準配列（`agents`, `skills`）を削除して公式スキーマへ準拠させ、`version` を `"3.1.2"` へ更新する（`O-06`）。
  - `agents/conductor.md` を `agents/` から除外（`rules/` 側へ統合整理）し、非標準の `default_workspace: main` を削除する（`C-04`）。

- [ ] **T2-3 [Wave 2 / P1]: Orchestrator 統合とハーネス整合・機能譲渡 (`[REQ-F-312-03]`, `[REQ-F-312-06]`)**
  - `rules/AGENTS.md` §8.5 の `plan_mode` 全面禁止を撤廃し、Orchestrator 運用3原則へ刷新する（`C-01`, `S-03`）。
  - リポジトリ `.md`＝相対パス、`file:///`＝チャット応答の適用境界明文化（`C-02`）、UI操作＝`browser` / 詳細診断＝`chrome-devtools-plugin` 分離（`C-03`, `R-02`）、Antigravity 2.0 設定キー更新（`O-05`）、`update_steps` / `automation` / `/learn` との責務境界（`R-01`, `R-03`, `R-04`）、および 3層選定マトリクス（`S-02`）を反映する。

- [ ] **T2-4 [Wave 3 / P2]: Dynamic Workflows & メトリクス統合実装 (`[REQ-F-312-02]`, `[REQ-F-312-04]`)**
  - `.agents/plugins/system-dev-pipeline/workflows/` を新設し、`wf_parallel_build.py`, `wf_parallel_audit.py`, `wf_self_heal_loop.py`, `_metrics_helper.py` を実装する（Fail-Fast 正常JSON返却、事後変更パス検証、承認ゲート分割を実装）。
  - `skills/dev-metrics-collector/scripts/metrics_collector.py` を拡張し、親 `transcript.jsonl` と `metrics/workflow_runs.jsonl` を統合集計できるようにする（将来 OTel 向け抽象化含む）。

- [ ] **T2-5 [Wave 3 / P2]: スクリプト4分割・Dogfooding モード・スケルトン同期 (`[REQ-NF-312-02]`, `[REQ-NF-312-04]`)**
  - `scripts/state_manager.py`（869行）を `state_core.py`, `state_revision.py`, `state_probe.py`, `state_manager.py`（各 400行以下）へ分割し、`traceability_checker.py`（426行）と `reconciler_core.py`（410行）も 400行以下へ整理する（`I-07`）。
  - `harness_guard.py` に `--file <path>` 軽量モードと `--self-check` Dogfooding モードを追加する。
  - `scripts/` 配下の変更を `skeletons/common/scripts/` へ完全同期する。

- [ ] **T2-6 [Wave 3 / P2]: SSOT スリム化・全表記統一・静的検証スモーク (`[REQ-F-312-07]`, `[REQ-NF-312-01]`, `[REQ-NF-312-02]`)**
  - `CORE_INVARIANTS.md` の必須原則を `rules/AGENTS.md` へ統合し、`D-01`〜`D-03` の多重定義を排除して `rules/AGENTS.md` を **15,000 bytes 以下** に圧縮する。
  - 定常コア10項目 SSOT 参照化（`I-05`）、`2.5層`・版数 `3.1.2`（`I-06`）を全ファイルで統一する。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/harness_guard.py --all --self-check` を実行し、PASS を確認する。

---

## 3. 完了判定条件（Exit Criteria）

- Wave 1〜3 のすべての実装・リファクタリング・スケルトン同期が完了していること。
- `rules/AGENTS.md` のファイルサイズが **15,000 bytes 以下** であること。
- `harness_guard.py --all --self-check` が違反 0 件で PASS すること。
