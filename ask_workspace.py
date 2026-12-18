"""Desktop operations for a single explicitly opened, trusted Git worktree."""
import datetime
import difflib
import hashlib
import os
from pathlib import Path
import secrets
import re
import subprocess

import survival as kit


def discover(parent, depth=3):
    root = Path(parent).resolve(strict=True)
    found = []
    for folder, children, files in os.walk(root, followlinks=False):
        path = Path(folder)
        if ".git" in children or ".git" in files:
            if not (path / ".git").is_symlink():
                found.append(path)
            children.clear()
        elif len(path.relative_to(root).parts) >= depth:
            children.clear()
        else:
            children[:] = sorted(n for n in children if not n.startswith(".")
                                 and n not in {"node_modules", "vendor", "build", "dist"}
                                 and (path / n).resolve() == path / n)
    return sorted(found)


def open_project(path):
    root = Path(path).resolve(strict=True)
    result = subprocess.run(["git", "rev-parse", "--show-toplevel", "--absolute-git-dir"],
                            cwd=root, check=True, capture_output=True)
    paths = os.fsdecode(result.stdout).splitlines()
    if len(paths) != 2 or Path(paths[0]).resolve() != root:
        raise ValueError("Choose a repository root.")
    directory = Path(paths[1]) / "agent-survival"
    if directory.is_symlink() or (directory / "latest.json").is_symlink():
        raise ValueError("Unsafe checkpoint directory.")
    os.chdir(root)
    return directory


def timeline(directory):
    auto, source = kit.journal(directory)
    entries = [("Fallback" if source == "previous.json" else "Auto", row) for row in auto]
    for path in directory.glob("*.json"):
        if re.fullmatch("latest|[0-9a-f]{64}", path.stem):
            entries.append(("Manual", kit.read_record(path)))
    return sorted(entries, key=lambda item: item[1]["saved"], reverse=True)


def changed():
    raw = kit.git("status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all")
    result = []
    for item in raw.split(b"\0")[:-1]:
        try:
            name = kit.safe_name(os.fsdecode(item[3:]))
        except ValueError:
            continue
        path = Path(name)
        if path.is_file() and not path.is_symlink() and path.resolve() == Path.cwd().resolve() / path:
            result.append(name)
    return result


class Vault:
    """Session-only approval, bound to one project, branch, destination and file list."""
    def __init__(self, names, folder, password):
        self.root = Path.cwd().resolve()
        self.branch = kit.git("rev-parse", "--abbrev-ref", "HEAD")
        if self.branch.strip() == b"HEAD":
            raise ValueError("Choose a named branch for Auto Vault.")
        self.names = tuple(names)
        self.folder = Path(folder).resolve(strict=True)
        self.password = password
        self.digest = None
        if (self.folder.is_relative_to(self.root) or not self.folder.is_dir()
                or not self.names or len(password) < 16):
            raise ValueError("Choose files, a separate private folder and a 16+ character passphrase.")

    def tick(self):
        if (Path.cwd().resolve() != self.root or self.folder.resolve() != self.folder
                or kit.git("rev-parse", "--abbrev-ref", "HEAD") != self.branch):
            raise ValueError("Project, branch or destination changed. Review and re-enable Auto Vault.")
        eligible = set(changed())
        selected = [name for name in self.names if name in eligible]
        if not selected:
            return "No eligible changes"
        data = kit.pack(selected)
        digest = hashlib.sha256(data).digest()
        if digest == self.digest:
            return "Unchanged"
        encrypted = kit.crypt(data, self.password)
        if kit.pack(selected) != data or self.branch != kit.git("rev-parse", "--abbrev-ref", "HEAD"):
            return "Files changed during capture. Retrying next interval."
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        target = self.folder / f"ask-{stamp}-{secrets.token_hex(5)}.ask"
        kit.write_new(target, encrypted)
        self.digest = digest
        return f"Saved {len(selected)}/{len(self.names)} files · {target.name}"


def diff_lines(name, saved):
    path = Path(kit.safe_name(name))
    if path.is_symlink() or path.resolve() != Path.cwd().resolve() / path:
        raise ValueError("Unsafe comparison path")
    if path.exists() and not path.is_file():
        raise ValueError("Expected a regular file")
    current = b""
    if path.exists():
        with path.open("rb") as stream:
            current = stream.read(65537)
    if max(len(current), len(saved)) > 65536 or b"\0" in saved + current:
        return ["Binary or large file · compare hashes before recovery."]
    try:
        before, after = [v.decode("utf8").splitlines(keepends=True) for v in (current, saved)]
    except UnicodeDecodeError:
        return ["Non-UTF-8 content · text preview unavailable."]
    if len(before) + len(after) > 3000:
        return ["Line limit exceeded · text preview unavailable."]
    lines = list(difflib.unified_diff(before, after, "Worktree", "Backup", lineterm=""))
    return [s.rstrip("\r\n") for s in lines] or ["Identical bytes" if path.exists() else "Absent · empty backup file"]
