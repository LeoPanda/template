# REV-3: テスト・自動検証・Readiness ゲート手順書 (v3.1.3)

- **改訂依頼番号**: `v3.1.3` (`PLAN-V313-001`)
- **フェーズ**: `REV-3` (6段階標準改訂パイプライン 第3段階)
- **親計画書**: [00_v3.1.3改訂基本計画書.md](./00_v3.1.3改訂基本計画書.md)
- **前フェーズ**: [REV-2_実装・静的検証・スモーク手順書.md](./REV-2_実装・静的検証・スモーク手順書.md)

---

## 1. フェーズ目的

`tests/test_v313_bugfixes.py` を新設して `[REQ-F-313-01]`〜`04` および `[REQ-NF-313-01]` を異常系含め自動検証し、既存テスト群・`harness_guard.py --all --self-check`・`verify-review-readiness`（Stage 2 Live Probe）を全件 PASS させる。

---

## 2. 実施タスクリスト

- [ ] **T3-1: `v3.1.3` 統合回帰テストの作成 (`tests/test_v313_bugfixes.py`)**
  - `[REQ-F-313-01]`〜`04` および `[REQ-NF-313-01]` をテスト関数 docstring に直結バインドする。
  - 異常系テスト比率 20% 以上を確保する（`PyJWT` 欠落・`iss` 検証欠落・`--allow-unauthenticated` 拒否など）。

- [ ] **T3-2: 全自動テストおよび Hard Gate 実行**
  - `python3 -m unittest discover -s tests -p "test_*.py" -v` を実行し全件 PASS を確認する。
  - `python3 .agents/plugins/system-dev-pipeline/scripts/harness_guard.py --all --self-check` を実行し違反 0 件を確認する。
  - `wc -c .agents/plugins/system-dev-pipeline/rules/AGENTS.md` が 15,000 bytes 以下であることを確認する。

- [ ] **T3-3: Stage 2 Live Invariant Probe 検証**
  - `python3 .agents/plugins/system-dev-pipeline/scripts/state_manager.py verify-review-readiness` を実行し、`[READINESS ALL PASS]` を確認する。

---

## 3. 完了判定条件（Exit Criteria）

- 全テスト（`tests/test_*.py`）、`harness_guard.py --all --self-check`、および `verify-review-readiness` が PASS していること。
- `state_manager.py set-phase REV_4` が成功すること。
