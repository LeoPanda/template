# Promotion Video Maker 向け対応指示書：巨大生成ファイル・メディア・ログの全文読込禁止とトークン消費最適化（OPT-5 / OPT-4 適用）

- **文書ID**: `GUIDE-PVM-V310-TOKEN-OPT`
- **作成日**: 2026-11-24
- **対象プロジェクト**: `promotion-video-maker`
- **親検討文書**: [トークン消費量解析とスリム化方策・弊害評価レポート.md](./トークン消費量解析とスリム化方策・弊害評価レポート.md) (`REPORT-V310-TOKEN-ANALYSIS`)

---

## 1. 背景と目的

Antigravity 全 500 セッションのトークン消費量解析（`REPORT-V310-TOKEN-ANALYSIS`）の結果、全プロジェクト通算トークンの **35.7%（約 11.57 億トークン）** が `promotion-video-maker` 1 プロジェクトで消費されていることが判明した。

その主要因の一つとして、同プロジェクト特有の以下の**大容量ファイル・自動生成コード・ログに対する無制限な全文 `read_file`（および切り詰め出力 `output.txt` の連続ページング読み込み）**がコンテキストを 40万〜52万トークンへ急膨張させている実態が特定された。

| 対象ファイル種別 | 実測ファイルサイズ | ログ上の読込実績・問題挙動 |
| :--- | :---: | :--- |
| `slide_template/assets/catalog-bundle.js` | **996.2 KB** | バンドル済みJSの直接 `read_file` により 1 回で上限 46KB（約 1.5 万 Token）を消費 |
| `remotion-studio/src/templates/templateMetadata.generated.ts` | **151.9 KB** | 自動生成メタデータの全文読込（計 911 KB 投入）により 1 回で 3〜4 万 Token 急増 |
| `workspace/*/assets/slides/*_preview.png` | **1.21〜1.70 MB** | 高解像度 PNG の直接 `read_file`（計 5,829 KB 投入）によるマルチモーダル負荷 |
| `docs/plans/要件トレーサビリティマトリクス(RTM).md` | **100.1 KB** | 機械生成テーブルの全文読込（16 回 = 1,601 KB 投入） |
| `.system_generated/steps/*/output.txt` | **16〜100+ KB** | 134 個の `slide_template/*.tsx` 全量ダンプ等の切り詰め出力を **26 回連続 `read_file`**（1セッションで 1.8万 ➔ 40.9万 Token へ垂直跳躍） |
| `.system_generated/logs/transcript*.jsonl` / `tasks/*.log` | **100 KB〜2.7 MB** | トランスクリプトや Remotion レンダリングログ（754 KB）の直接 `read_file` |

本指示書は、`promotion-video-maker` ワークスペース側において **推薦アクションプラン 2（OPT-5：巨大生成ファイル・ログの全文 `read_file` 禁止と部分読込・CLIサマライザ徹底）** および **アクションプラン 1（OPT-4：コンテキスト肥大化防止・キャッシュ保護）** を適用するための具体的な作業手順を定義する。

---

## 2. `promotion-video-maker` での実施タスク一覧

`promotion-video-maker` ワークスペースを開き、以下の **3 つのステップ** を順次実施してください。

### Step 1: `rules/AGENTS.md` の V3.1.0 同期と「PVM 固有 Context Read Ignore 規約（OPT-5）」の追記

現在、`promotion-video-maker/rules/AGENTS.md` は `V2.6.1` ベースのままとなっています。グローバル規約（`V3.1.0`）の「セクション 8.5 トークン効率・コンテキストキャッシュ保護規約 (OPT-4)」を取り込むとともに、**Profile F（`promotion-video-maker`）固有のコンテキスト保護ルール（OPT-5）** を `rules/AGENTS.md`（または `docs/設計書/Current/プロジェクト開発規範.md`）へ明記します。

#### 追記すべき規約テキスト（`rules/AGENTS.md` セクション 8.5 末尾、および `docs/設計書/Current/プロジェクト開発規範.md` セクション 8 末尾）

```markdown
### トークン効率・大容量ファイル Read Ignore 規約 (OPT-4 / OPT-5)

1. **大容量自動生成ファイル・バンドル・ログの全文 `read_file` 禁止 (Context Read Ignore)**:
   コンテキストの急膨張（キャッシュ読込爆発およびキャッシュミス時の大量新規Input発生）を防ぐため、以下のファイル群に対して `StartLine` / `EndLine` を指定しない**全文 `read_file`（または `cat` 全量出力）を行うことを厳禁**とする：
   - **自動生成コード・バンドル類**:
     - `remotion-studio/src/templates/templateMetadata.generated.ts` (150KB+)
     - `slide_template/assets/catalog-bundle.js` (990KB+)
     - `remotion-studio/src/types/manifest.d.ts`、`openapi.json`、`manifest.schema.json`
   - **機械生成レポート・巨大ログ類**:
     - `docs/plans/要件トレーサビリティマトリクス(RTM).md` (100KB+ ※確認は `traceability_checker.py` の CLI 出力で行うこと)
     - `.system_generated/logs/transcript*.jsonl`（集計は必ず `metrics_collector.py` 経由で行うこと）
     - `.system_generated/tasks/task-*.log`（`tail -n 50` または `grep -n -C 5` で末尾・エラー箇所のみ抽出すること）
     - `.system_generated/steps/*/output.txt`（コマンド出力が切り詰められた場合、`output.txt` を連続 `read_file` でページング読込することを禁止する。必ず元のコマンド側を `head` / `grep` / Python 要約スクリプトで絞り込んで再実行すること）
   - **大容量ワークスペースアセット**:
     - `workspace/*/assets/**/*.png` / `*.mov` / `*.mp4` / `*.wav`（1MB超の高解像度プレビューPNGを無制限に `read_file` しない。視覚検証は必要な代表1枚または Stage 3 `browser` サブエージェントに限定すること）
     - `workspace/*/manifest.json`（30KB+：特定シーン確認時は `jq` または `grep -n` で行範囲を特定し、`StartLine` / `EndLine` 80行以内で部分読込すること）

2. **部分読込（Targeted Line-Range Read）の徹底**:
   - 上記の生成ファイルや 300 行を超える設計書（`要件定義書.md`, `画面仕様書.md`, `技術要件定義書.md` 等）を参照する際は、事前に `grep -n`（または `rg -n`）で対象セクション・識別子の行番号を特定し、**必ず `read_file` の `StartLine` と `EndLine` を指定して 100 行以内の必要範囲のみを読み込むこと**。

3. **134 個の `slide_template/**/*.tsx` 調査時のバルク読込禁止**:
   - `slide_template/` 配下の多数の TSX ファイルを調査する際、`read_file` や `cat` で多数のファイルを連続してコンテキストに流し込んではならない。必ず `python3 scripts/inspect_templates.py`（または Python/Node ワンライナー）を用いて必要なメタデータ（ID・Props・行数・FPS設定等）のみを表形式で要約出力させること。

4. **ハーネススクリプト本体の `read_file` 抑制**:
   - `scripts/harness_guard.py`、`scripts/traceability_checker.py`、`scripts/state_manager.py` の検査仕様を確認するために Python ソースコード全文を毎回 `read_file` することを禁ずる。必ず `--help` または実行時の標準出力エラーメッセージに従うこと。

5. **フェーズ境界での会話分割 (`/compact`) と高コンテキスト時の `plan_mode` 出入り禁止 (OPT-4)**:
   - `REV-1`〜`REV-6` を単一チャットセッションで無制限に通し実行せず、少なくとも `REV-3` 完了（`verify-review-readiness` PASS）時点で `/compact` または新規セッションへの区切りを入れること。
   - コンテキストが 10 万トークンを超えた状態（または `REV-2` 以降）での `enter_plan_mode` / `exit_plan_mode` の反復呼び出しは、プレフィックスキャッシュ消失（1回で20万〜47万トークンの Uncached Input 発生）を招くため厳禁とする。
```

---

### Step 2: スライドテンプレート・マニフェスト軽量インスペクタ（`scripts/inspect_templates.py`）の配備

エージェントが `slide_template/`（134ファイル・42,183行）、`templateMetadata.generated.ts`（152KB）、および `workspace/*/manifest.json`（30KB+）を全文 `read_file` せずに一瞬で構造把握できるよう、Zero-Dependency（Python 3 標準ライブラリのみ）の軽量サマライザ `scripts/inspect_templates.py` を配置します。

#### 配置先: `promotion-video-maker/scripts/inspect_templates.py`

```python
#!/usr/bin/env python3
"""
PVM Lightweight Inspector for Slide Templates & Manifests (OPT-5 Token Saver)
Profile E / F: Zero-Dependency Python 3 CLI
大容量の templateMetadata.generated.ts (152KB) や manifest.json (30KB+)、
134個の slide_template/**/*.tsx を全文 read_file せずにコンパクトな要約を取得する。
"""

import argparse
import glob
import json
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def summarize_manifest(manifest_path: Path) -> None:
    if not manifest_path.is_file():
        print(f"[ERROR] Manifest not found: {manifest_path}")
        return
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    proj_id = data.get("project_id") or data.get("id") or manifest_path.parent.name
    scenes = data.get("scenes", [])
    print(f"=== Manifest Summary: {manifest_path.relative_to(ROOT_DIR)} ===")
    print(f"Project ID : {proj_id} | Top-level keys: {list(data.keys())}")
    print(f"Total Scenes: {len(scenes)}")
    for idx, sc in enumerate(scenes):
        sid = sc.get("scene_id") or sc.get("id") or f"#{idx}"
        stype = sc.get("scene_type") or sc.get("type") or "-"
        tpl = (
            sc.get("slide_template_id")
            or sc.get("template_id")
            or (sc.get("slide_template") or {}).get("template_id")
            or "-"
        )
        dur = sc.get("target_duration_sec") or sc.get("duration_sec") or "-"
        props_keys = list((sc.get("template_props") or sc.get("slide_props") or {}).keys())
        print(f"  [{idx:02d}] id={sid} | type={stype} | template={tpl} | dur={dur}s | props={props_keys}")


def summarize_templates(category: str = "", search: str = "") -> None:
    tpl_dir = ROOT_DIR / "slide_template"
    files = sorted(tpl_dir.glob("**/*.tsx"))
    print(f"=== Slide Templates Summary (total TSX files: {len(files)}) ===")
    matched = 0
    for f in files:
        rel = str(f.relative_to(ROOT_DIR))
        if category and category.lower() not in rel.lower():
            continue
        if search and search.lower() not in rel.lower():
            continue
        lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
        text = "\n".join(lines[:80])
        ifaces = re.findall(r"(?:interface|type)\s+([A-Za-z0-9_]*Props[A-Za-z0-9_]*)", text)
        exports = re.findall(r"export\s+(?:const|function|default\s+function)\s+([A-Za-z0-9_]+)", "\n".join(lines))
        print(f"  {rel:58s} | {len(lines):4d}L | props:{ifaces[:2]} | exports:{exports[:2]}")
        matched += 1
    print(f"Matched: {matched} files.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lightweight PVM Inspector (Avoids full read_file on large files)")
    parser.add_argument("--manifest", type=str, help="Path to manifest.json to summarize")
    parser.add_argument("--templates", action="store_true", help="List summary of slide_template/*.tsx")
    parser.add_argument("--category", type=str, default="", help="Filter templates by category/folder substring")
    parser.add_argument("--search", type=str, default="", help="Filter templates by filename substring")
    args = parser.parse_args()

    if args.manifest:
        p = Path(args.manifest)
        if not p.is_absolute():
            p = ROOT_DIR / p
        summarize_manifest(p)
    elif args.templates or args.category or args.search:
        summarize_templates(args.category, args.search)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
```

---

### Step 3: サブエージェント委譲時の「対象行範囲（Line-Range）指定」の運用徹底

`promotion-video-maker` の `docs/設計書/Current/` は合計 **381.1 KB（3,586 行）** あるため、コンダクターがサブエージェント（`architect`, `backend-engineer`, `ui-designer`, `qa-engineer`）を呼び出す際は、`invoke_subagent` の `Prompt` に以下のルールを必ず含めてください：

1. **「`docs/設計書/Current/` の全ファイルを先頭から全文 `read_file` してはならない」**
2. **「指定された対象ファイルおよび行範囲（または `grep -n` でヒットした要件ID周辺 100 行以内）のみを `StartLine` / `EndLine` 指定で読み込むこと」**
3. **「マニフェスト確認時は `python3 scripts/inspect_templates.py --manifest workspace/<project>/manifest.json`、テンプレート一覧確認時は `python3 scripts/inspect_templates.py --templates` を使用すること」**

---

## 3. 完了確認チェックリスト（PVM プロジェクト実施用）

- [ ] `promotion-video-maker/rules/AGENTS.md` に OPT-4（フェーズ分割・高コンテキスト時の `plan_mode` 出入り禁止）および OPT-5（Context Read Ignore リスト・部分読込徹底）を追記したか
- [ ] `promotion-video-maker/docs/設計書/Current/プロジェクト開発規範.md` に OPT-5 の Read Ignore 規約を同期追記したか
- [ ] `promotion-video-maker/scripts/inspect_templates.py` を作成し、`python3 scripts/inspect_templates.py --templates` および `--manifest` が正常動作することを確認したか
- [ ] `python3 scripts/harness_guard.py --all` が PASS することを確認したか
