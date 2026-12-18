# Contributing

Open an issue with a small synthetic example, expected behavior and actual output. Follow SECURITY.md for security issues. Fork the project and submit a focused pull request with a regression test.

Run `python3 -m unittest discover -s tests -v` from the root. Tests create disposable Git repositories. Install the vault extra for tests. Keep automatic monitoring offline and dependency-free. Verify that comparisons preserve worktree and index contents. Test site changes by opening docs/index.html at desktop and mobile widths.

Run `python3 demo.py` after dashboard changes to refresh the fictional public sample. Never publish a report from a working repository. Run `python3 tests/browser.py` on a disposable Linux runner with Chrome installed to exercise the offline report at 360, 768 and 1440 pixels.

## Desktop verification

Run `python build_setup.py` to assemble the three installer ZIPs. In a fresh, disposable runner with Qt system libraries use `python tests/setup_smoke.py` to install the package for the host platform and exercise the installed GUI through Qt's offscreen plugin. The test uses a real event loop and temporary worktree. It cannot confirm the machine's native tray, file pickers or OS launch prompts. For manual acceptance, follow the drill in DESKTOP.md and test tray restore and explicit quit when available.

### Portable build

In a clean Python 3.12 virtual environment on the target platform, install the dependencies in the native job of .github/workflows/test.yml. Run `python build_portable.py` from a clean checkout with Git on PATH. Use a fresh working directory for each build. The script extracts its archive into a temporary directory with spaces, clears Python environment variables and launches the packaged executable with the native Windows and Cocoa backends or Qt offscreen on Linux. It must complete the synthetic recovery drill and produce screens/verified.txt plus two PNGs. This checks the executable and its widgets. It does not cover desktop shell integration or operating system trust prompts.
