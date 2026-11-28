# 要件トレーサビリティマトリクス (RTM: Requirements Traceability Matrix)

- **生成ツール**: `scripts/traceability_checker.py` (V3.0.0 Executable Contract)
- **要件総数**: 4 件
- **総テストケース数**: 14 件 (うち異常系・境界値: 7 件, 異常系比率: 50.0%)
- **動的カバレッジ検証**: カバレッジファイル未検出 (スキップ)

| 要件ID | 分類 | 要件概要 | 基本設計反映 | テスト関数直結反映 | 充足ステータス |
| :--- | :---: | :--- | :--- | :--- | :---: |
| REQ-F-311-01 | Functional | `` Target Brief（要件ID・対象パス・行範囲・完了条件明示）と設計書全量フルロード禁止（OPT-2） | エージェント設計書.md | test_v311_pipeline.py:test_req_f_311_01_abnormal_no_legacy_or_abs_links, test_v311_pipeline.py:test_req_f_311_01_target_brief_and_partial_load | ✅ PASS |
| REQ-F-311-02 | Functional | `` `architect` 設計書 Markdown 専任化と Golden Fixture・RTM 検証のコンダクター統括（OPT-3 案A） | エージェント設計書.md | test_v311_pipeline.py:test_req_f_311_02_abnormal_architect_tools_disabled, test_v311_pipeline.py:test_req_f_311_02_architect_specialization_and_conductor_rtm | ✅ PASS |
| REQ-F-311-03 | Functional | `` 権限回避目的の `define_subagent` クローン禁止と「1 サブエージェント＝1 成果物」原則（OPT-3） | エージェント設計書.md | test_v311_pipeline.py:test_req_f_311_03_abnormal_no_clone_tolerance, test_v311_pipeline.py:test_req_f_311_03_no_clone_and_single_deliverable | ✅ PASS |
| REQ-F-311-04 | Functional | `` `.env` (`APP_VERSION=3.1.1`)・`plugin.json`・状態台帳のバージョン同期 | エージェント設計書.md | test_v311_pipeline.py:test_req_f_311_04_abnormal_no_legacy_310_version, test_v311_pipeline.py:test_req_f_311_04_version_311_sync | ✅ PASS |
