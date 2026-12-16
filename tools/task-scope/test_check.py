import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().with_name("check.py")


class GitFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        (self.repo / "allowed.txt").write_text("one", encoding="utf-8")
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def verify(self, head, paths, base=None, cwd=None):
        manifest = json.dumps({"base": self.base if base is None else base,
                               "head": head, "allowed_paths": paths})
        proc = subprocess.run([sys.executable, str(CHECK), "-"], cwd=cwd or self.repo,
                              input=manifest, text=True, capture_output=True, check=False)
        return proc.returncode, json.loads(proc.stdout)

    def test_allowed_change(self):
        (self.repo / "allowed.txt").write_text("two", encoding="utf-8")
        code, receipt = self.verify(self.commit(), ["allowed.txt"])
        self.assertEqual((code, receipt["status"], receipt["changed_paths"]),
                         (0, "PASS", ["allowed.txt"]))

    def test_genuine_empty_diff(self):
        code, receipt = self.verify(self.base, ["allowed.txt"])
        self.assertEqual((code, receipt["status"], receipt["changed_paths"]), (0, "PASS", []))

    def test_rename_preserves_both_endpoints(self):
        self.git("mv", "allowed.txt", "not allowed.txt")
        code, receipt = self.verify(self.commit(), ["allowed.txt"])
        self.assertEqual((code, receipt["status"]), (1, "BLOCK"))
        self.assertEqual(receipt["changed_paths"], ["allowed.txt", "not allowed.txt"])
        self.assertEqual(receipt["outside_paths"], ["not allowed.txt"])

    def test_sibling_is_not_prefix_match(self):
        (self.repo / "allowed.txt.bak").write_text("two", encoding="utf-8")
        code, receipt = self.verify(self.commit(), ["allowed.txt"])
        self.assertEqual((code, receipt["outside_paths"]), (1, ["allowed.txt.bak"]))

    def test_invalid_manifest_or_git_object(self):
        for paths, base in [(["*"], None), (["../allowed.txt"], None),
                            (["allowed.txt", "allowed.txt"], None),
                            (["allowed.txt"], "HEAD"), (["allowed.txt"], "f" * 40)]:
            with self.subTest(paths=paths, base=base):
                code, receipt = self.verify(self.base, paths, base)
                self.assertEqual((code, receipt["status"]), (2, "ERROR"))

    def test_non_repository_is_error_not_empty(self):
        with tempfile.TemporaryDirectory() as outside:
            code, receipt = self.verify(self.base, ["allowed.txt"], cwd=outside)
        self.assertEqual((code, receipt["status"]), (2, "ERROR"))

    @unittest.skipIf(os.name == "nt", "Windows does not permit newline in filenames")
    def test_nul_delimiter_preserves_newline(self):
        name = "two\nlines.txt"
        (self.repo / name).write_text("two", encoding="utf-8")
        code, receipt = self.verify(self.commit(), [name])
        self.assertEqual((code, receipt["changed_paths"]), (0, [name]))


if __name__ == "__main__":
    unittest.main()
