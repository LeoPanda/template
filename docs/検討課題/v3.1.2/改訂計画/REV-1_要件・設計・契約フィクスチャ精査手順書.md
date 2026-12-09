# REV-1: 要件・設計・契約フィクスチャ精査手順書 (v3.1.2)

- **改訂依頼番号**: `v3.1.2` (`PLAN-V312-001`)
- **フェーズ**: `REV-1` (6段階標準改訂パイプライン 第1段階)
- **親計画書**: [00_v3.1.2改訂基本計画書.md](./00_v3.1.2改訂基本計画書.md)
- **親検討文書**: [00_v3.1.2改訂案レポート.md](../00_v3.1.2改訂案レポート.md)

---

## 1. フェーズ目的

`v3.1.2` 改訂基本計画書で定義した差分要件（`[REQ-F-312-01]`〜`07`、`[REQ-NF-312-01]`〜`04`）を確定し、新設する `hooks.json` の I/O 契約、Dynamic Workflows 3本の JSON Schema 契約、`state_manager.py` 4分割のモジュール境界、および `rules/AGENTS.md` 15KB 圧縮設計を精査・確定する。

---

## 2. 実施タスクリスト

- [ ] **T1-1: 改訂サイクル開始と差分要件の確定**
  - `python3 scripts/state_manager.py start-revision --id v3.1.2` を実行し、`project_state.json` を `DEV_PIPELINE` / `REV_1` へ遷移させる。
  - `[REQ-F-312-01]`〜`[REQ-F-312-07]` および `[REQ-NF-312-01]`〜`[REQ-NF-312-04]` の全要件が、親検討文書の課題 ID（`C-01`〜`04`, `O-01`〜`06`, `R-01`〜`07`, `I-01`〜`07`, `D-01`〜`03`, `S-01`〜`03`）を漏れなくカバーしていることを確定する。

- [ ] **T1-2: `hooks.json` イベント契約・単一ファイル検査インターフェース設計 (`[REQ-F-312-01]`, `[REQ-NF-312-03]`)**
  - 4フック（`single-writer-guard`, `scope-elevation-guard`, `cli-safety-guard`, `post-edit-harness-guard`）について、stdin camelCase ペイロード解析仕様、`matcher` 正規表現、`timeout: 5` 秒制限、stdout JSON 契約（`decision`, `reason`, `overwriteResult`）を設計する。
  - `project_state.json` 不在環境（非開発モード）で即座に `allow` を返す Scope Guard 条件を明文化する。
  - `harness_guard.py --file <path> --quiet` の単一ファイル軽量検査インターフェースを設計する。

- [ ] **T1-3: Dynamic Workflows 3本の契約・Fail-Fast 耐性・メトリクス記録設計 (`[REQ-F-312-02]`, `[REQ-F-312-04]`)**
  - `wf_parallel_build.py`, `wf_parallel_audit.py`, `wf_self_heal_loop.py` の `Args` 入力スキーマと各エージェントの `finish` 出力 JSON Schema（`status: "ok" | "error"` を含み、`parallel()` 巻き添えキャンセルを防ぐ契約）を定義する。
  - 承認ゲート（`REV-4`, `PHASE 8`）前後でのワークフロー分割境界、および `run_workflow` 完了後の `git diff --name-only` によるロール別編集境界検証仕様を確定する。
  - `workflows/_metrics_helper.py` が出力する `metrics/workflow_runs.jsonl` のレコードスキーマ（`workflow_name`, `started_at`, `duration_sec`, `agents[]`, `status`）と `metrics_collector.py` の統合集計仕様を設計する。

- [ ] **T1-4: モジュール4分割・探索経路接続・SSOT 圧縮設計 (`[REQ-F-312-05]`〜`07`, `[REQ-NF-312-01]`, `[REQ-NF-312-02]`, `[REQ-NF-312-04]`)**
  - `state_manager.py`（869行）を `state_core.py`, `state_revision.py`, `state_probe.py`, `state_manager.py`（各 400行以下）へ分割する関数・CLI 境界を設計する。
  - `reconciler_core.py` の `LOCAL_FEEDBACK_RULES.md` 出力先（`~/.gemini/config/rules/` 連携）および 24,000 bytes バイト上限監査（20,000B WARN / 23,500B BLOCK）仕様を確定する。
  - `conductor.md` の `agents/` 除外・`CORE_INVARIANTS.md` の `rules/AGENTS.md` 統合・4層責務分離による 15,000 bytes 以下圧縮構成を確定する。

- [ ] **T1-5: 基本設計レビュー (Approval Gate)**
  - `qa-engineer` へ設計精査を委譲し（`dev-review-arch`）、`python3 scripts/traceability_checker.py --mode design` が PASS（カバー率 100%）することを確認する。

---

## 3. 完了判定条件（Exit Criteria）

- 全差分要件（`REQ-F-312-01`〜`07`、`REQ-NF-312-01`〜`04`）と契約仕様が確定していること。
- `dev-review-arch` 判定が `PASS` であり、`traceability_checker.py --mode design` が 100% PASS であること。
