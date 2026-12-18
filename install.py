"""Build an isolated, versioned desktop environment for the current user."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import venv


def install():
    if sys.version_info < (3, 10) or not shutil.which("git"):
        raise SystemExit("Install Python 3.10+ and Git first.")
    root = Path.home() / "AgentSurvival" / "0.6.0"
    if root.exists():
        raise SystemExit(f"Installation folder already exists. Review it first: {root}")
    root.mkdir(mode=0o700, parents=True)
    env = root / "env"
    venv.create(env, with_pip=True)
    windows = os.name == "nt"
    binary = env / ("Scripts" if windows else "bin")
    subprocess.run([str(binary / ("python.exe" if windows else "python")),
                    "-m", "pip", "install", ".[desktop]"],
                   cwd=Path(__file__).resolve().parent, check=True)
    if windows:
        launcher = root / "Launch.cmd"
        launcher.write_bytes(b'@echo off\r\nstart "" "%~dp0env\\Scripts\\agent-survival-desktop.exe"\r\n')
    else:
        launcher = root / ("Launch.command" if sys.platform == "darwin" else "Launch.sh")
        launcher.write_text('#!/bin/sh\nexec "$(dirname "$0")/env/bin/agent-survival-desktop"\n')
        launcher.chmod(0o700)
    print("Installed. Launch with", launcher)
    return binary


if __name__ == "__main__":
    install()
