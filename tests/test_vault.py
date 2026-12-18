import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import survival as kit

PASS = "fixture-only-private-phrase"


class Vault(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temp.name)
        subprocess.run(["git", "init", "-q", "-b", "main"], check=True)
        Path("plan").write_bytes(b"first")
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                        "commit", "-qm", "base"], check=True)
        Path("plan").write_bytes(b"confidential changes")
        Path("extra").write_bytes(bytes(range(256)))

    def test_roundtrip(self):
        data = kit.pack(["plan", "extra"])
        sealed = kit.crypt(data, PASS)
        self.assertNotIn(b"confidential", sealed)
        self.assertNotEqual(sealed, kit.crypt(data, PASS))
        head, files = kit.unpack(kit.crypt(sealed, PASS, True))
        kit.extract(files, ["extra"], Path("restored"))
        self.assertEqual(Path("restored/extra").read_bytes(), bytes(range(256)))
        self.assertFalse(Path("restored/plan").exists())
        self.assertRaises(FileExistsError, kit.extract, files, ["plan"], Path("restored"))
        self.assertRaises(ValueError, kit.extract, files, ["../plan"], Path("other"))

    def test_authentication(self):
        data = kit.crypt(kit.pack(["plan"]), PASS)
        self.assertRaises(ValueError, kit.crypt, data, PASS+"x", True)
        self.assertRaises(ValueError, kit.crypt, data[:-1]+bytes([data[-1]^1]), PASS, True)
        self.assertRaises(ValueError, kit.crypt, data, "short")

    def test_paths(self):
        for name in ["../file", "a/.git/hooks", "/home", "C:/file", ".env", "CON", "id_ed25519", "a.key"]:
            self.assertRaises(ValueError, kit.safe_name, name)
        Path(".gitignore").write_text("extra\n")
        self.assertRaises(ValueError, kit.pack, ["extra"])
        self.assertRaises(FileExistsError, kit.write_new, Path("plan"), b"erase")

    def test_denied_public(self):
        with patch.object(kit, "github", return_value=b'{"private": false}') as api:
            self.assertRaises(ValueError, kit.sync, "demo/vault", Path("x"))
            api.assert_called_once()

    def test_private_api_contract(self):
        sealed = kit.crypt(kit.pack(["extra"]), PASS)
        Path("snap.ask").write_bytes(sealed)
        digest = hashlib.sha256(sealed).hexdigest()
        def api(endpoint, body=None, raw=False):
            if endpoint == "repos/demo/vault":
                return b'{"private":true,"visibility":"private","full_name":"demo/vault"}'
            self.assertEqual(endpoint, "repos/demo/vault/contents/agent-survival/"+digest+".ask")
            if raw:
                return sealed
            self.assertEqual(base64.b64decode(body["content"]), sealed)
            blob = hashlib.sha1(b"blob %d\0" % len(sealed)+sealed).hexdigest()
            return json.dumps({"content": {"sha": blob}})
        with patch.object(kit, "github", side_effect=api), patch.object(kit, "passphrase", return_value=PASS):
            kit.sync("demo/vault", Path("snap.ask"))
            kit.sync("demo/vault", Path("copy.ask"), digest)
            self.assertEqual(Path("copy.ask").read_bytes(), sealed)
