"""Entry point for the self-contained desktop bundle."""
import os
import sys
from pathlib import Path


def main():
    # Git runs outside the bundle and must load its own libraries.
    if getattr(sys, "frozen", False):
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.kernel32.SetDllDirectoryW(None)
        elif sys.platform.startswith("linux"):
            if "LD_LIBRARY_PATH_ORIG" in os.environ:
                os.environ["LD_LIBRARY_PATH"] = os.environ["LD_LIBRARY_PATH_ORIG"]
            else:
                os.environ.pop("LD_LIBRARY_PATH", None)
        elif sys.platform == "darwin":
            paths = os.environ.get("PATH", "").split(os.pathsep)
            os.environ["PATH"] = os.pathsep.join(paths + ["/usr/local/bin", "/opt/homebrew/bin"])
    import ask_desktop
    if len(sys.argv) == 3 and sys.argv[1] == "--verify-bundle":
        from verify_bundle import verify
        return verify(Path(sys.argv[2]).absolute())
    return ask_desktop.main()


if __name__ == "__main__":
    raise SystemExit(main())
