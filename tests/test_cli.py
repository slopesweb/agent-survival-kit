import json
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

    def test_upgrade(self):
        self.save()
        old = json.loads(self.record.read_text())
        old.pop("decisions")
        old["version"] = 1
        self.record.write_text(json.dumps(old))
        self.cli("recover")
        self.cli("checkpoint", "--next", "Second")
        key = self.cli("history").splitlines()[1].split()[1]
        self.assertIn("Run tests", self.cli("recover", "--id", key))
        self.assertIn("Second", self.cli("recover"))

    def test_decision(self):
        self.cli("checkpoint", "--next", "Test", "--decision", "Keep SQLite")
        for agent, rule in [("codex", "AGENTS.md"), ("claude", "CLAUDE.md")]:
            doc = self.cli("handoff", "--agent", agent)
            self.assertIn(rule, doc)
            self.assertIn("Keep SQLite", doc)

    def test_clone(self):
        self.save()
        with tempfile.TemporaryDirectory() as tmp:
            packet = Path(tmp) / "portable.json"
            packet.write_text(self.cli("export"))
            clone = Path(tmp) / "copy"
            self.git("clone", "-q", str(self.root), str(clone))
            cmd = [sys.executable, CLI, "recover", "--from-file", packet]
            self.assertIn(b"MATCH", subprocess.check_output(cmd, cwd=clone))
            (clone / "sample.txt").write_text("changed")
            self.assertEqual(subprocess.run(cmd, cwd=clone, capture_output=True).returncode, 2)
            self.assertFalse((clone / ".git/agent-survival").exists())

    def test_secret(self):
        self.save()
        before = self.record.read_bytes()
        self.cli("checkpoint", "--next", "Test", "--decision", "password=example", code=1)
        self.assertEqual(self.record.read_bytes(), before)

    def test_untrusted_packet(self):
        self.save()
        data = json.loads(self.record.read_text())
        data["next"] = "token=example"
        self.record.write_text(json.dumps(data))
        self.cli("export", code=1)

    def test_doctor_instructions(self):
        (self.root / "AGENTS.md").write_text("- Test\n- Test\napi_key=example")
        out = self.cli("doctor", "--instructions", code=2)
        self.assertIn("findings: 2", out)
        self.assertNotIn("example", out)

    def test_dashboard(self):
        self.cli("checkpoint", "--next", "<script>alert(1)</script>")
        page = self.cli("dashboard")
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)
        self.file.write_text("changed")
        self.assertIn("DRIFT", self.cli("dashboard", code=2))

    def test_path_escape(self):
        self.save()
        self.cli("recover", "--id", "../latest", code=1)

    def test_corrupt_record_preserved(self):
        self.save()
        self.record.write_text("broken")
        self.cli("checkpoint", "--next", "Check", code=1)
        self.assertEqual(self.record.read_text(), "broken")
