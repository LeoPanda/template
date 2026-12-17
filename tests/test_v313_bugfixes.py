import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / ".agents" / "plugins" / "system-dev-pipeline"


def _validate_profile_a_iap_config(req_text: str, auth_text: str) -> bool:
    """Profile A の IAP JWT 検証必須要件（PyJWT[crypto], certs_url, iss検証）を検査する"""
    if "PyJWT[crypto]" not in req_text:
        return False
    if "https://www.gstatic.com/iap/verify/public_key-jwk" not in auth_text:
        return False
    if 'payload.get("iss") != "https://cloud.google.com/iap"' not in auth_text:
        return False
    return True


class TestV313Bugfixes(unittest.TestCase):
    def test_req_f_313_01_allusers_defense_in_depth(self):
        """[REQ-F-313-01] Cloud Run allUsers 付与防止の多層防御が各テンプレート・スキル・台帳に反映されていること"""
        deploy_doc = (PLUGIN_DIR / "templates" / "本番適用作業手順書.md").read_text(encoding="utf-8")
        self.assertIn("--no-allow-unauthenticated", deploy_doc)
        self.assertIn("--quiet", deploy_doc)
        self.assertIn("get-iam-policy", deploy_doc)

        rev_doc = (PLUGIN_DIR / "templates" / "システム改訂運用基準書.md").read_text(encoding="utf-8")
        self.assertIn("--no-allow-unauthenticated --quiet", rev_doc)
        self.assertIn("allUsers", rev_doc)

        for skill_name in ("dev-phase7-release", "dev-db-overwrite", "dev-review-system"):
            skill_text = (PLUGIN_DIR / "skills" / skill_name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("--no-allow-unauthenticated", skill_text, msg=f"{skill_name} missing flag")

        state_rev = (PLUGIN_DIR / "scripts" / "state_revision.py").read_text(encoding="utf-8")
        self.assertIn("allUsers 非付与確認", state_rev)

    def test_req_f_313_02_iap_jwt_jwk_and_pyjwt_fix(self):
        """[REQ-F-313-02] Profile A スケルトンに PyJWT[crypto]・JWK certs_url・iss 検証・ES256 テスト・監査項目が揃っていること"""
        req_text = (PLUGIN_DIR / "skeletons" / "profile-a" / "backend" / "requirements.txt").read_text(encoding="utf-8")
        auth_text = (PLUGIN_DIR / "skeletons" / "profile-a" / "backend" / "core" / "auth.py").read_text(encoding="utf-8")
        self.assertTrue(_validate_profile_a_iap_config(req_text, auth_text))

        iap_test = PLUGIN_DIR / "skeletons" / "profile-a" / "backend" / "tests" / "test_auth_iap.py"
        self.assertTrue(iap_test.is_file())
        iap_test_text = iap_test.read_text(encoding="utf-8")
        self.assertIn("test_iap_jwt_es256_jwk_valid_token", iap_test_text)
        self.assertIn("test_iap_jwt_invalid_issuer_rejected", iap_test_text)

        review_skill = (PLUGIN_DIR / "skills" / "dev-review-system" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("PyJWT[crypto]", review_skill)
        self.assertIn("ES256", review_skill)

        report_tpl = (PLUGIN_DIR / "templates" / "システム総合レビュー結果報告書.md.template").read_text(encoding="utf-8")
        self.assertIn("PyJWT[crypto]", report_tpl)

    def test_req_f_313_03_ui_designer_error_handling_guideline(self):
        """[REQ-F-313-03] ui-designer.md に API エラー握りつぶし禁止と明示的エラーバナー/リトライ UI 指針が含まれること"""
        ui_md = (PLUGIN_DIR / "agents" / "ui-designer.md").read_text(encoding="utf-8")
        self.assertIn(".catch(console.error)", ui_md)
        self.assertIn("エラーバナー", ui_md)

    def test_req_f_313_04_rev6_readme_changelog_standardization(self):
        """[REQ-F-313-04] REV-6 GitHub push 前の README.md / CHANGELOG.md 更新手順が基準書・state_revision.py・dev-git-release に組み込まれていること"""
        rev_doc = (PLUGIN_DIR / "templates" / "システム改訂運用基準書.md").read_text(encoding="utf-8")
        self.assertIn("README.md", rev_doc)
        self.assertIn("CHANGELOG.md", rev_doc)

        git_rel = (PLUGIN_DIR / "skills" / "dev-git-release" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("README.md", git_rel)
        self.assertIn("CHANGELOG.md", git_rel)

        state_rev = (PLUGIN_DIR / "scripts" / "state_revision.py").read_text(encoding="utf-8")
        self.assertIn("README.md` および `CHANGELOG.md", state_rev)

    def test_req_nf_313_01_version_sync_and_skeleton_parity(self):
        """[REQ-NF-313-01] .env / plugin.json / PIPELINE_MANIFEST.json のバージョン一致 (>=3.1.3)、state_revision.py 完全同期、AGENTS.md 15KB 以下を検証する"""
        env_text = (ROOT / ".env").read_text(encoding="utf-8")
        app_ver = ""
        for line in env_text.splitlines():
            if line.startswith("APP_VERSION="):
                app_ver = line.split("=", 1)[1].strip()
                break
        self.assertTrue(app_ver, "APP_VERSION not found in .env")
        ver_tuple = tuple(int(p) for p in app_ver.split("."))
        self.assertGreaterEqual(ver_tuple, (3, 1, 3))

        plugin_json = json.loads((PLUGIN_DIR / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin_json["version"], app_ver)

        manifest_json = json.loads((PLUGIN_DIR / "PIPELINE_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest_json["version"], app_ver)

        main_rev = (PLUGIN_DIR / "scripts" / "state_revision.py").read_text(encoding="utf-8")
        skel_rev = (PLUGIN_DIR / "skeletons" / "common" / "scripts" / "state_revision.py").read_text(encoding="utf-8")
        self.assertEqual(main_rev, skel_rev)

        agents_bytes = len((PLUGIN_DIR / "rules" / "AGENTS.md").read_bytes())
        self.assertLessEqual(agents_bytes, 15000)

    def test_negative_missing_pyjwt_or_issuer_check_fails(self):
        """[REQ-F-313-02] 異常系: PyJWT[crypto] または iss 検証が欠落している場合に検証関数が False を返すこと"""
        self.assertFalse(
            _validate_profile_a_iap_config(
                "google-auth>=2.28.1\n",
                'certs_url="https://www.gstatic.com/iap/verify/public_key-jwk"\npayload.get("iss") != "https://cloud.google.com/iap"',
            )
        )
        self.assertFalse(
            _validate_profile_a_iap_config(
                "google-auth>=2.28.1\nPyJWT[crypto]>=2.8.0\n",
                'certs_url="https://www.gstatic.com/iap/verify/public_key-jwk"\n',
            )
        )

    def test_negative_cli_safety_guard_blocks_allow_unauthenticated(self):
        """[REQ-F-313-01] 異常系: cli_safety_guard.py が --allow-unauthenticated を含む gcloud run deploy を deny すること"""
        hook_script = PLUGIN_DIR / "hooks" / "cli_safety_guard.py"
        payload = json.dumps({
            "toolCall": {
                "args": {"CommandLine": "gcloud run deploy app --allow-unauthenticated --region asia-northeast1"}
            }
        })
        proc = subprocess.run(
            [sys.executable, str(hook_script)],
            input=payload,
            text=True,
            capture_output=True,
            check=True,
        )
        result = json.loads(proc.stdout)
        self.assertEqual(result.get("decision"), "deny")


if __name__ == "__main__":
    unittest.main()
