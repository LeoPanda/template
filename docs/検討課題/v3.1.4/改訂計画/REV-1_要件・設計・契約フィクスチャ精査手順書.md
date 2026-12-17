# REV-1: 要件・設計・契約フィクスチャ精査手順書 (v3.1.4)

- **改訂依頼番号**: `v3.1.4` (`PLAN-V314-001`)
- **フェーズ**: `REV-1` (6段階標準改訂パイプライン 第1段階)
- **親計画書**: [00_v3.1.4改訂基本計画書.md](./00_v3.1.4改訂基本計画書.md)
- **親検討文書**:
  - [template申し送り_サブエージェントツール未バインド課題と推奨ツール構成.md](../template申し送り_サブエージェントツール未バインド課題と推奨ツール構成.md)
  - [サブエージェントツール未バインド課題_判定と対策レポート.md](../サブエージェントツール未バインド課題_判定と対策レポート.md)
  - [サブエージェントツール未バインド課題_発生経緯と横展開影響検証レポート.md](../サブエージェントツール未バインド課題_発生経緯と横展開影響検証レポート.md)

---

## 1. フェーズ目的

`v3.1.4` 改訂を正式起票し、3本の検討レポートで特定された課題を差分要件 `[REQ-F-314-01]`〜`04`・`[REQ-NF-314-01]` として確定する。併せて、4サブエージェントの最終フロントマター仕様、`wf_parallel_build.py` の成果物保全方式、および契約検証テスト仕様を決定する。

---

## 2. 実施タスクリスト

- [ ] **T1-1: バージョン更新と改訂起票**
  - `.env` の `APP_VERSION` を `3.1.4` へ更新する。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py start-revision --id PLAN-V314-001 --title "サブエージェントツール未バインド修正およびrun_workflow成果物消失バグ是正"` を実行し、`revision/PLAN-V314-001` ブランチおよび `REV_1` 状態へ遷移する。

- [ ] **T1-2: 差分要件および詳細設計仕様の確定**
  - 4エージェント（`architect`, `backend-engineer`, `ui-designer`, `qa-engineer`）の `tools:` リスト、`subagent: true`、`mainAgent` フラグ初期方針（`REV-3` スモーク結果で調整可能な前提）を確定する。
  - `workflows/wf_parallel_build.py` の成果物保全方式（ディレクトリ分離前提の `workspace="inherit"` 化 vs パッチ返却／ブランチマージ方式）を決定する。
  - `qa-engineer.md` / `ui-designer.md` の `browser` 記述を「`browser` 起動はコンダクター統括、両ロールは Chrome DevTools MCP 診断専念（案A）」に統一する方針を確定する。

- [ ] **T1-3: 契約テスト仕様の確定**
  - 新設予定の `tests/test_v314_agents_and_workflows.py` で検証すべきアサーション項目（`tools:` 必須、`enable_*` / `default_*` 禁止、`architect` への `run_command` 禁止、`wf_parallel_build.py` のエフェメラル成果物消失パターン禁止等）を定義する。

---

## 3. 完了判定条件（Exit Criteria）

- `.env` が `APP_VERSION=3.1.4` であること。
- `project_state.json` が `ACTIVE` (`PLAN-V314-001`) であること。
- 4エージェントのフロントマター仕様、`wf_parallel_build.py` 修正方針、およびテスト仕様が確定し、`REV-2` 着手可能な状態であること。
