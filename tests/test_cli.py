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
                                text=True, encoding="utf-8", capture_output=True)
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

    def test_watch_kill_and_resume(self):
        self.save()
        manual = self.record.read_bytes()
        proc = subprocess.Popen([sys.executable, CLI, "watch", "--interval", "1"],
                                cwd=self.root, stdout=subprocess.PIPE, text=True)
        try:
            self.assertIn("Saved", proc.stdout.readline())
            self.file.write_text("edited")
            self.assertIn("Saved", proc.stdout.readline())
            proc.kill()
            proc.wait(timeout=5)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            proc.stdout.close()
        self.assertIn("MATCH", self.cli("recover", "--auto"))
        self.cli("recover", "--auto", "2", code=2)
        self.file.write_text("edited after crash")
        self.cli("recover", "--auto", code=2)
        self.assertIn("Saved", self.cli("watch", "--once"))
        self.assertEqual(manual, self.record.read_bytes())
        self.assertEqual(self.file.read_text(), "edited after crash")

    def test_rotation_and_dedup(self):
        self.cli("watch", "--once")
        self.assertIn("Unchanged", self.cli("watch", "--once"))
        self.assertEqual(len(self.cli("history").splitlines()), 1)
        for i in range(21):
            self.file.write_text(str(i))
            self.cli("watch", "--once")
        self.assertEqual(len(self.cli("history").splitlines()), 20)

    def test_corrupt_auto_fallback(self):
        self.cli("watch", "--once")
        self.file.write_text("updated")
        self.cli("watch", "--once")
        auto = self.record.with_name("auto.json")
        auto.write_text("{")
        self.assertIn("DRIFT", self.cli("recover", "--auto", code=2))
        self.cli("watch", "--once")
        self.assertIn("MATCH", self.cli("recover", "--auto"))
        self.record.with_name("previous.json").write_text("[]")
        auto.write_text("[]")
        self.cli("watch", "--once", code=1)
        self.assertEqual(auto.read_text(), "[]")

    def test_hook_contract(self):
        import shlex
        config = json.loads(self.cli("hooks"))["hooks"]
        def event(name, actual=None):
            command = config[name][0]["hooks"][0]["command"]
            if sys.platform != "win32":
                command = shlex.split(command)
            payload = dict(hook_event_name=actual or name, last_assistant_message="private text")
            return subprocess.run(command, input=json.dumps(payload), text=True, cwd=self.root, capture_output=True)
        self.assertEqual(event("Stop", "SessionStart").returncode, 1)
        self.assertEqual(event("Stop").returncode, 0)
        self.assertNotIn("private text", self.record.with_name("auto.json").read_text())
        self.assertIn("MATCH", json.loads(event("SessionStart").stdout)["systemMessage"])
        self.file.write_text("change")
        self.assertIn("DRIFT", json.loads(event("SessionStart").stdout)["systemMessage"])

    def test_branch_isolation(self):
        self.cli("checkpoint", "--next", "Original", "--decision", "Original decision")
        self.git("switch", "-qc", "different")
        self.cli("watch", "--once")
        self.assertNotIn("Original", self.cli("export", "--auto"))

    def test_concurrent_capture(self):
        jobs = [subprocess.Popen([sys.executable, CLI, "watch", "--once"],
                                 cwd=self.root, stdout=subprocess.DEVNULL) for _ in range(5)]
        self.assertEqual([j.wait(timeout=15) for j in jobs], [0]*5)
        self.assertEqual(len(self.cli("history").splitlines()), 1)

    @unittest.skipIf(sys.platform == "win32", "requires symlink privilege")
    def test_auto_symlink(self):
        self.cli("init")
        self.record.with_name("auto.json").symlink_to(self.file)
        self.cli("watch", "--once", code=1)
        self.assertEqual(self.file.read_text(), "one")

    def test_missing_auto(self):
        self.cli("recover", "--auto", code=1)
        self.cli("watch", "--interval", "0", "--once", code=1)

    def test_dashboard_auto(self):
        self.cli("checkpoint", "--next", "</article><script>alert(1)</script>")
        self.cli("watch", "--once")
        self.file.write_text("change")
        self.cli("watch", "--once")
        report = self.cli("dashboard", "--auto", "2", code=2)
        self.assertEqual(report.count("<option "), 2)
        self.assertIn("&lt;script&gt;", report)
        self.assertNotIn("<script>alert", report)
        self.assertIn("MATCH", report)
        self.assertIn("DRIFT", report)

    def test_demo(self):
        import demo
        self.assertEqual((CLI.parent / "docs/recovery.html").read_text(encoding="utf-8"), demo.render())
        self.assertIn("FICTIONAL DATA", demo.render())

    @unittest.skipIf(sys.platform == "win32", "POSIX SIGKILL")
    def test_interruption_during_commit(self):
        self.cli("watch", "--once")
        self.file.write_text("work in progress")
        script = """
import os, signal, sys
sys.path.insert(0, sys.argv[1])
import survival
original = os.replace
def interrupt(src, dst):
    if dst.name == 'auto.json':
        os.kill(os.getpid(), signal.SIGKILL)
    original(src, dst)
os.replace = interrupt
survival.capture(survival.Path('.git/agent-survival'))
"""
        result = subprocess.run([sys.executable, "-c", script, str(CLI.parent)], cwd=self.root)
        self.assertEqual(result.returncode, -9)
        self.assertIn("DRIFT", self.cli("recover", "--auto", code=2))
        self.cli("watch", "--once")
        self.assertIn("MATCH", self.cli("recover", "--auto"))

    def test_restart_gate(self):
        self.cli("watch", "--once")
        marker = self.record.with_name("watch.running")
        marker.write_text("{}")
        self.assertIn("Interrupted", self.cli("doctor"))
        self.cli("watch", code=2)
        self.assertTrue(marker.exists())

    def test_portfolio(self):
        self.cli("watch", "--once")
        page = self.cli("portfolio", ".", "..")
        self.assertIn("MATCH", page)
        self.assertIn("Unavailable", page)
        self.assertNotIn("sample.txt", page)
        self.assertIn("DRIFT", self.drift_report())

    def drift_report(self):
        self.file.write_text("dirty")
        return self.cli("portfolio", ".")

    def test_client_configs(self):
        for client in ["codex", "claude"]:
            config = json.loads(self.cli("hooks", "--client", client))
            self.assertEqual(set(config["hooks"]), {"SessionStart", "Stop"})

    def test_utf8_error_stream(self):
        import os
        result = subprocess.run([sys.executable, CLI, "watch", "--once", "--interval", "0"],
                                cwd=self.root, capture_output=True,
                                env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("1–86400", result.stderr.decode("utf-8"))
