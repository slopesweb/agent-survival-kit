# Contributing

Open an issue with a small synthetic example, expected behavior and actual output. Follow SECURITY.md for security issues. Fork the project and submit a focused pull request with a regression test.

Run `python3 -m unittest discover -s tests -v` from the root. Tests create disposable Git repositories. Keep the CLI offline and dependency-free. Verify that comparisons preserve worktree and index contents. Test site changes by opening docs/index.html at desktop and mobile widths.
