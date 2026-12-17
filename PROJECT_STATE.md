# プロジェクト進行状態管理票 (PROJECT_STATE)

- **プロジェクト名**: system-dev-pipeline
- **現在のステータス**: REV_6
- **システム展開プロファイル (2.5層)**:
  - 第1層 (定常コア): AGENTS.md §4.1 準拠 (2段階行数制限 FE 250/350・BE 400/550 / 型同期 / Pydantic Settings / Aware UTC / CI / モック制御)
  - 第2層 (展開プロファイル): Profile E
- **モック動作モード (MOCK_MODE)**: DISABLED
- **セッション動作モード (SESSION_MODE)**: DEV_PIPELINE
- **現行バージョン**: v3.1.4
- **EXECUTION_MODE**: GLOBAL_PLUGIN
- **TEMPLATE_SOURCE**: ~/.gemini/config/plugins/system-dev-pipeline
- **Knowledge Hub 連携状態**: SYNCED (Immutable Core v3.0.0 + Local Overlay)
- **現在の作業ブランチ**: revision/PLAN-V314-001
- **最終更新日時**: 2026-12-17T17:12:55.169839+09:00
- **最終更新者**: 👑 プロジェクトコンダクター (conductor)

---

## 1. 開発フェーズ進捗一覧

- [ ] **PHASE_1: プロジェクトの準備**
  - [x] ディレクトリ・環境設定展開 (dev-phase1-setup)
  - [x] Central Knowledge Hub 初期化 & 未処理原票確認
  - [x] 静的スケルトン基盤展開
  - [x] 環境変数初期化 (.env)
- [ ] **PHASE_2: 要件定義**
  - [ ] 要件定義書作成・精査 (REQ-ID付与)
- [ ] **PHASE_3: 基本設計書の作成と整合性チェック**
  - [ ] 4大基本設計書作成
  - [ ] 基本設計レビュー (dev-review-arch) PASS
- [ ] **PHASE_4: 開発環境とシステム構築**
  - [ ] Docker/環境構築 & BE/FE実装
  - [ ] Git初期化 (dev-git-init)
  - [ ] Hard Gate (harness_guard.py) & CI検証 PASS
- [ ] **PHASE_5: ウォークスルー動作確認とデバッグ**
  - [ ] ブラウザ感覚センサー検証 (Chrome DevTools MCP)
  - [ ] モック切替検証 & API仕様書同期
- [ ] **PHASE_5_5: コード品質・整合性レビュー**
  - [ ] dev-review-code (CLEAN判定)
- [ ] **PHASE_6: スルーテスト環境の構築と実施**
  - [ ] シナリオテスト & RTM検証 (traceability_checker.py)
- [ ] **PHASE_7: 本番リリース**
  - [ ] dev-review-system (RELEASE APPROVED)
  - [ ] 本番デプロイ & セキュリティ検証
- [ ] **PHASE_8: 知見自己進化・メトリクス集計**
  - [ ] メトリクス集計 & 知見原票投函 (CLAIM-*)
  - [ ] 本番リリース (dev-git-release)

---

## 2. プロジェクト定量メトリクスサマリ (最新集計)
- **総合健全性スコア**: 66.5 点
- **総合品質グレード**: C (改善推奨 / Needs Improvement)
- **カテゴリ別スコア**:
  - リソース効率: 13.69 / 25.0 点
  - 品質・堅牢性: 34.86 / 35.0 点
  - ナレッジ進化: 0.0 / 15.0 点
  - ガバナンス  : 18.0 / 25.0 点
- **通算トークン消費**: 42643290 tokens
- **通算ツール呼出数**: 7197 回
- **正味開発規模(LOC)**: 60164 行
- **成果物リンク**:
  - [総合健全性診断レポート](./metrics/system_health_report.md)
  - [開発フェーズ推移レポート](./metrics/development_phase_report.md)
  - [定量メトリクス集計JSON](./metrics/development-metrics-summary.json)

---

## 3. システム改訂管理 (PHASE 8完了以降)
- **現在の改訂ステータス**: IDLE
- **進行中の改訂依頼番号**: None
- **現行改訂ターン番号**: None

### 改訂履歴テーブル
| 改訂依頼番号 | 対象バージョン | ターン | ステータス | 主担当 | 概要 | 完了日 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PLAN-V310-001 | 3.1.0 | 1 | COMPLETED | conductor | Live Invariant Probe・環境適応耐性の標準化と3ステージ体系統合 | 2026-11-13T11:55:19.697516+09:00 |
| PLAN-V311-001 | 3.1.1 | 1 | COMPLETED | conductor | Target Brief導入・architect専任化・権限回避クローン禁止 (OPT-2 & OPT-3) | 2026-11-28T16:17:56.501723+09:00 |
| PLAN-V312-001 | 3.1.2 | 1 | COMPLETED | conductor | Antigravity新機能統合・ハーネス整合性確立・SSOTスリム化 | 2026-12-09T12:59:39.873792+09:00 |
| PLAN-V313-001 | 3.1.3 | 1 | COMPLETED | conductor | Profile A セキュリティ・認証バグ是正（allUsers付与防止・IAP JWT検証401防止）およびREV-6リリース文書改訂標準化 | 2026-12-13T17:06:11.119850+09:00 |
| PLAN-V314-001 | 3.1.4 | 1 | COMPLETED | conductor | サブエージェントツール未バインド修正・wf_parallel_build成果物消失バグ是正およびスモークゲート標準化 | 2026-12-17T17:12:55.169072+09:00 |

---

## 4. 未決事項 (Open Questions) & 決定事項 (Decisions)
