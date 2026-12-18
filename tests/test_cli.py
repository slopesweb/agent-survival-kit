import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "survival.py"


class Worktree(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / "sample.txt"
        self.record = self.root / ".git/agent-survival/latest.json"
        self.git("init", "-b", "main")
        self.file.write_text("one")
        self.git("add", ".")
        self.git("commit", "-m", "base")

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Test", "-c",
            "user.email=test@example.org", *args], cwd=self.root)

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, CLI, *args], cwd=self.root,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout

    def save(self):
        self.cli("checkpoint", "--next", "Run tests")

    def test_resume(self):
        self.cli("init")
        self.save()
        self.cli("init")
        self.assertIn("MATCH", self.cli("recover"))
        self.assertIn("Run tests", self.cli("handoff"))
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_dirty_edit(self):
        self.file.write_text("two")
        self.save()
        self.file.write_text("six")
        self.assertIn("DRIFT", self.cli("recover", code=2))
        self.assertEqual(self.file.read_text(), "six")

    def test_index(self):
        self.file.write_text("edited")
        self.save()
        self.git("add", ".")
        self.cli("handoff", code=2)

    def test_branch(self):
        self.save()
        self.git("branch", "other")
        self.git("switch", "-q", "other")
        self.cli("recover", code=2)

    def test_untracked(self):
        f = self.root / "private file"
        f.write_text("fake-secret")
        self.save()
        for value in ["fake-secret", f.name]:
            self.assertNotIn(value, self.record.read_text())
        f.write_text("different")
        self.cli("recover", code=2)

    def test_deleted(self):
        self.file.unlink()
        self.save()
        self.cli("recover")

    def test_errors(self):
        self.cli("recover", code=1)
        self.save()
        self.record.write_text("broken")
        self.cli("recover", code=1)

    def test_doctor(self):
        self.assertIn("0 changed", self.cli("doctor"))
        self.assertFalse(self.record.exists())

    def test_ignored(self):
        (self.root / ".gitignore").write_text("cache\n")
        self.save()
        (self.root / "cache").write_text("ignored")
        self.cli("recover")

    def test_overwrite(self):
        self.save()
        self.cli("checkpoint", "--next", "Review")
        self.assertIn("Review", self.cli("handoff"))
