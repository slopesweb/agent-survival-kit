"""Unpack the OS installer, install in the disposable runner and exercise the GUI."""
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

platform = {"win32": "Windows", "darwin": "macOS", "linux": "Linux"}[sys.platform]
archive, = Path("dist").glob(f"*-{platform}.zip")
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(archive) as package:
        package.extractall(tmp)
    subprocess.run([sys.executable, "install.py"], cwd=tmp, check=True)
root = Path.home() / "AgentSurvival" / "0.6.0"
binary = root / "env" / ("Scripts" if sys.platform == "win32" else "bin")
assert list(root.glob("Launch.*"))
assert list(binary.glob("agent-survival-desktop*"))
python = binary / ("python.exe" if sys.platform == "win32" else "python")
subprocess.run([str(python), "-I", "tests/qt_smoke.py"], check=True, timeout=90)
