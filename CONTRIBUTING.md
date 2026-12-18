# Contributing

Open an issue with a small synthetic example, expected behavior and actual output. Follow SECURITY.md for security issues. Fork the project and submit a focused pull request with a regression test.

Run `python3 -m unittest discover -s tests -v` from the root. Tests create disposable Git repositories. Install the vault extra for tests. Keep automatic monitoring offline and dependency-free. Verify that comparisons preserve worktree and index contents. Test site changes by opening docs/index.html at desktop and mobile widths.

Run `python3 demo.py` after dashboard changes to refresh the fictional public sample. Never publish a report from a working repository. Run `python3 tests/browser.py` on a disposable Linux runner with Chrome installed to exercise the offline report at 360, 768 and 1440 pixels.
