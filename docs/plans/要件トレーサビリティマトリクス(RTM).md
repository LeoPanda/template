# 要件トレーサビリティマトリクス (RTM: Requirements Traceability Matrix)

- **生成ツール**: `scripts/traceability_checker.py` (V3.0.0 Executable Contract)
- **要件総数**: 5 件
- **総テストケース数**: 43 件 (うち異常系・境界値: 25 件, 異常系比率: 58.1%)
- **動的カバレッジ検証**: カバレッジファイル未検出 (スキップ)

| 要件ID | 分類 | 要件概要 | 基本設計反映 | テスト関数直結反映 | 充足ステータス |
| :--- | :---: | :--- | :--- | :--- | :---: |
| REQ-F-314-01 | Functional | [x] 差分要件定義書起草・精査 (``, `[REQ-F-314-02]`, `[REQ-F-314-03]`, `[REQ-F-314-04]`, `[REQ-NF-314-01]`) | エージェント設計書.md | test_v314_agents_and_workflows.py:test_req_f_314_01_agents_frontmatter_tools_and_no_legacy_keys, test_v314_agents_and_workflows.py:test_req_f_314_01_negative_architect_no_run_command_and_validator_rejects | ✅ PASS |
| REQ-F-314-02 | Functional | [x] 差分要件定義書起草・精査 (`[REQ-F-314-01]`, ``, `[REQ-F-314-03]`, `[REQ-F-314-04]`, `[REQ-NF-314-01]`) | AI駆動システム開発フェーズ定義書.md | test_v314_agents_and_workflows.py:test_req_f_314_02_workflows_inherit_workspace_and_explicit_models | ✅ PASS |
| REQ-F-314-03 | Functional | [x] 差分要件定義書起草・精査 (`[REQ-F-314-01]`, `[REQ-F-314-02]`, ``, `[REQ-F-314-04]`, `[REQ-NF-314-01]`) | エージェント設計書.md | test_v314_agents_and_workflows.py:test_req_f_314_03_browser_delegation_and_qa_boundary_guard | ✅ PASS |
| REQ-F-314-04 | Functional | [x] 差分要件定義書起草・精査 (`[REQ-F-314-01]`, `[REQ-F-314-02]`, `[REQ-F-314-03]`, ``, `[REQ-NF-314-01]`) | エージェント設計書.md | test_v314_agents_and_workflows.py:test_req_nf_314_01_version_314_sync_and_agents_md_budget | ✅ PASS |
| REQ-NF-314-01 | Non-Functional | [x] 差分要件定義書起草・精査 (`[REQ-F-314-01]`, `[REQ-F-314-02]`, `[REQ-F-314-03]`, `[REQ-F-314-04]`, ``) | エージェント設計書.md | test_v314_agents_and_workflows.py:test_req_nf_314_01_version_314_sync_and_agents_md_budget | ✅ PASS |
