"""Build, archive and verify the desktop on its target host."""
import hashlib
import importlib.metadata as meta
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile

name = "AgentSurvival"
system = {"darwin": "macOS", "win32": "Windows", "linux": "Linux"}[sys.platform]
cpu = {"amd64": "x86_64", "aarch64": "arm64"}.get(platform.machine().lower(), platform.machine().lower())
suffix = ".tar.gz" if system == "Linux" else ".zip"
out = Path("packages").resolve()
out.mkdir(exist_ok=True)
archive = out / f"Agent-Survival-Kit-0.6.0-{system}-{cpu}{suffix}"
subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
                "--onedir", "--noupx", "--name", name, "--osx-bundle-identifier", "com.extutil.agentsurvival",
                "--log-level", "WARN", "portable.py"], check=True)
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / name
    if system == "macOS":
        root.mkdir()
        shutil.move("dist/AgentSurvival.app", root / "AgentSurvival.app")
        exe = Path("AgentSurvival.app/Contents/MacOS/AgentSurvival")
    else:
        shutil.move("dist/AgentSurvival", root)
        exe = Path("AgentSurvival.exe" if system == "Windows" else "AgentSurvival")
    for file in ("LICENSE", "DESKTOP.md", "THIRD_PARTY.md", "SECURITY.md"):
        shutil.copy(file, root)
    notices = root / "notices"
    notices.mkdir()
    for license_name in ("GPL-3.txt", "LGPL-3.txt"):
        shutil.copy(Path("licenses") / license_name, notices)
    versions = ["Python " + platform.python_version()]
    for location in [Path(os.__file__).parent / "LICENSE.txt", Path(sys.base_prefix) / "LICENSE.txt",
                     Path(sys.base_prefix) / "LICENSE"]:
        if location.is_file():
            shutil.copy(location, notices / "Python.txt")
            break
    else:
        import urllib.request
        urllib.request.urlretrieve("https://raw.githubusercontent.com/python/cpython/v" +
                                   platform.python_version() + "/LICENSE", notices / "Python.txt")
    for dist in meta.distributions():
        pkg = dist.metadata["Name"]
        versions.append(pkg + " " + dist.version)
        for file in dist.files or []:
            if not file.name.upper().startswith(("LICENSE", "COPYING", "NOTICE")):
                continue
            source = Path(dist.locate_file(file))
            if source.is_file():
                dest = notices / pkg / file.name
                dest.parent.mkdir(exist_ok=True)
                if dest.exists() and dest.read_bytes() != source.read_bytes():
                    dest = dest.with_name(hashlib.sha256(source.read_bytes()).hexdigest()[:10] + "-" + file.name)
                shutil.copyfile(source, dest)
    (notices / "build-versions.txt").write_text("\n".join(sorted(versions)), encoding="utf8")
    if system == "macOS":
        subprocess.run(["ditto", "-c", "-k", "--keepParent", root, archive], check=True)
    elif system == "Linux":
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(root, arcname=name)
    else:
        shutil.make_archive(str(archive.with_suffix("")), "zip", root.parent, root.name)
    fresh = Path(tmp) / "Clean Test"
    fresh.mkdir()
    if system == "macOS":
        subprocess.run(["ditto", "-x", "-k", archive, fresh], check=True)
    elif system == "Linux":
        subprocess.run(["tar", "-xzf", archive, "-C", fresh], check=True)
    else:
        shutil.unpack_archive(archive, fresh)
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("PYTHON", "VIRTUAL_ENV"))}
    git = Path(shutil.which("git")).parent
    env["PATH"] = os.pathsep.join([str(git), os.defpath, str(Path(os.environ.get("SystemRoot", "/")) / "System32")])
    env["QT_QPA_PLATFORM"] = {"Windows": "windows", "macOS": "cocoa", "Linux": "offscreen"}[system]
    report = Path("screens").resolve()
    subprocess.run([str(fresh / name / exe), "--verify-bundle", str(report)], env=env,
                   cwd=fresh, check=True, timeout=115)
    print((report / "verified.txt").read_text(), archive.name)
