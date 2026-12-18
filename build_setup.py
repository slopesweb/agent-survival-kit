"""Package source installers. No vendor binaries or user data."""
import hashlib
from pathlib import Path
import zipfile

dest = Path("dist")
dest.mkdir(exist_ok=True)
with (dest / "SHA256SUMS.txt").open("w", encoding="ascii", newline="\n") as checksums:
    for script in sorted(Path("installers").iterdir()):
        if script.name not in {"macOS.command", "Windows.cmd", "Linux.sh"}:
            continue
        name = dest / f"Agent-Survival-Kit-0.6.0-{script.stem}.zip"
        with zipfile.ZipFile(name, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for item in ["survival.py", "ask_desktop.py", "ask_workspace.py", "install.py",
                         "pyproject.toml", "LICENSE", "README.md", "GUIDE.md", "DESKTOP.md", "SECURITY.md"]:
                archive.write(item)
            info = zipfile.ZipInfo("Install" + script.suffix)
            info.external_attr = 0o100755 << 16
            archive.writestr(info, script.read_bytes())
        print(hashlib.sha256(name.read_bytes()).hexdigest(), " " + name.name, file=checksums)
