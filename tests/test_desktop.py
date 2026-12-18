import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import ask_workspace as ws
import survival as kit


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.parent = Path(tmp.name).resolve()
        self.root = self.parent / "project"
        self.root.mkdir()
        os.chdir(self.root)
        self.git("init", "-q", "-b", "main")
        Path("note").write_bytes(b"original")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        Path("note").write_bytes(b"changed")
        self.dir = ws.open_project(self.root)
        self.password = "test-only-passphrase"

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                        *args], check=True)

    def test_discovery(self):
        for sub in ["node_modules/ignored", "deep/level/two/three", ".hidden"]:
            (self.parent / sub / ".git").mkdir(parents=True)
        self.assertEqual(ws.discover(self.parent), [self.root])

    def test_opt_in(self):
        Path(".env").write_text("dummy")
        Path("other").write_text("excluded")
        self.assertNotIn(".env", ws.changed())
        vault = ws.Vault(["note"], self.parent, self.password)
        vault.tick()
        self.assertEqual(vault.tick(), "Unchanged")
        archive, = self.parent.glob("*.ask")
        _, files = kit.unpack(kit.crypt(kit.sealed(archive), self.password, True))
        self.assertEqual(files, {"note": b"changed"})
        Path("note").write_bytes(b"edited")
        vault.tick()
        self.assertEqual(len(list(self.parent.glob("*.ask"))), 2)

    def test_switch(self):
        vault = ws.Vault(["note"], self.parent, self.password)
        self.git("switch", "-qc", "other")
        self.assertRaises(ValueError, vault.tick)

    def test_private_location(self):
        self.assertRaises(ValueError, ws.Vault, ["note"], self.root, self.password)
        self.assertRaises(ValueError, ws.Vault, [], self.parent, self.password)

    def test_timeline(self):
        kit.capture(self.dir)
        Path("note").write_bytes(b"second")
        kit.capture(self.dir)
        entries = ws.timeline(self.dir)
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0][1]["state"], kit.snapshot())

    def test_diff(self):
        self.assertIn("-changed", ws.diff_lines("note", b"other"))
        self.assertIn("+other", ws.diff_lines("note", b"other"))
        self.assertRaises(ValueError, ws.diff_lines, "../secret", b"x")
        self.assertIn("Binary", ws.diff_lines("note", b"\0")[0])
