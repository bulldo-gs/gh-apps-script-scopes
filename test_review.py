import json
from pathlib import Path
import subprocess
import tempfile
import unittest

CLI = Path(__file__).with_name("gh-apps-script-scopes").resolve()
SHEETS = "https://www.googleapis.com/auth/spreadsheets"
MAIL = "https://www.googleapis.com/auth/script.send_mail"


class ScopeReview(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Fixture")

    def git(self, *args):
        subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def manifest(self, name, **fields):
        path = self.repo / name / "appsscript.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(fields), encoding="utf-8")
        return path

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")

    def test_multi_project_release(self):
        self.manifest("sheets", oauthScopes=[SHEETS + ".readonly"])
        self.manifest("mail", oauthScopes=[MAIL])
        self.manifest("stable", oauthScopes=[MAIL, SHEETS])
        removed = self.manifest("retired", oauthScopes=[])
        self.commit()
        self.manifest("sheets", oauthScopes=[SHEETS])
        self.manifest("mail", timeZone="UTC")
        self.manifest("stable", oauthScopes=[SHEETS, MAIL, MAIL])
        self.manifest("empty", oauthScopes=[])
        removed.unlink()
        self.commit()
        raw = subprocess.check_output([CLI, "HEAD^", "--repo", self.repo, "--json"])
        result = json.loads(raw)
        changes = {row["path"].split("/")[0]: row for row in result["changes"]}
        self.assertEqual((result["compared_paths"], result["unchanged_paths"]), (5, 1))
        self.assertTrue(changes["sheets"]["sheets_readonly_to_readwrite"])
        self.assertEqual(changes["sheets"]["removed_declarations"], [SHEETS + ".readonly"])
        self.assertEqual(changes["mail"]["after"], "inferred or unknown")
        self.assertEqual(changes["empty"]["before"], "manifest absent")
        self.assertEqual(changes["retired"]["after"], "manifest absent")

    def test_malformed_manifest_stops_review(self):
        path = self.manifest("sheet", oauthScopes=[])
        self.commit()
        path.write_text('{"oauthScopes":null}', encoding="utf-8")
        self.commit()
        result = subprocess.run([CLI, "HEAD^", "--repo", self.repo], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"oauthScopes must be a list", result.stderr)
        self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
