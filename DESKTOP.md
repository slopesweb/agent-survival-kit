# Agent Survival Desktop 0.6.0

## Run the portable edition

Install Git and check `git --version`. Download your [release archive](https://github.com/slopesweb/agent-survival-kit/releases/tag/v0.6.0) and SHA256SUMS.txt. Compare the full digest for your filename before extracting into a new folder. The checksums detect transfer errors. They do not authenticate the publisher. These packages have no publisher signature or Apple notarization. If your system blocks launch, follow local policy or review the source and build it yourself. Keep security protections enabled.

| Platform | Check the archive in its download directory | Open inside the extracted AgentSurvival folder |
| --- | --- | --- |
| Windows x64 · PowerShell | `Get-FileHash .\Agent-Survival-Kit-0.6.0-Windows-x86_64.zip -Algorithm SHA256` | AgentSurvival.exe |
| Linux x64 · Ubuntu 22.04 build | `sha256sum Agent-Survival-Kit-0.6.0-Linux-x86_64.tar.gz` | `./AgentSurvival` |
| macOS · Apple Silicon | `shasum -a 256 Agent-Survival-Kit-0.6.0-macOS-arm64.zip` | AgentSurvival.app |

Keep the folder intact. Use Extract All on Windows, Archive Utility on macOS or `tar -xzf Agent-Survival-Kit-0.6.0-Linux-x86_64.tar.gz` on Linux. Python, Qt and cryptography are bundled. See [third-party notices](THIRD_PARTY.md) and the Linux notes below. No Intel Mac package is provided.

## Optional source installation

From the repository root, run `python build_setup.py` to generate the source installer archives in dist. Alternatively use install.py directly.

Install Git and 64-bit Python 3.12 with pip and venv. Extract the ZIP into a new folder. The installer downloads the open-source Qt and cryptography dependencies into an isolated environment. Use a standard user account. No administrator rights or API keys are required.

| System | Install from extracted folder | Launch from your home directory |
| --- | --- | --- |
| Windows | Install.cmd | AgentSurvival/0.6.0/Launch.cmd |
| Linux | sh Install.sh | AgentSurvival/0.6.0/Launch.sh |
| macOS | sh Install.command | AgentSurvival/0.6.0/Launch.command |

From a Git clone run `python install.py`. For a custom active virtual environment use `python -m pip install ".[desktop]"` and `agent-survival-desktop`. The installers are source scripts. They are unsigned and require access to Python package indexes. Inspect the extracted scripts before running them. The Git CLI must be on PATH. Linux needs the system libraries used by Qt and its platform plugin.

## First recovery drill

1. Open a trusted repository with at least one commit. Discovery searches only the folder you select, up to three levels below it. It skips hidden subfolders, dependency folders and nested repositories.
2. Edit a disposable text file. Choose **Capture now**. Time Machine shows manual and automatic metadata, newest first. Select any row to compare with the most recent scan.
3. Choose **Auto Vault**. Check specific changed files, select a private directory outside the repository and enter a unique passphrase twice. Keep it in your password manager.
4. Verify the first successful save in the status line. Edit the file again. During the session the app checks the same paths every 30 seconds. It writes a new archive only when the eligible snapshot changes.
5. Stop the vault. Choose **Recover files**, open the first archive and enter your passphrase. Select a row for the comparison. Red marks the current text to remove, green marks backup text to add. Check the files to extract.
6. Choose a trusted directory outside the project and confirm. Review the new recovered folder before copying any files back. Nothing is applied to the worktree automatically.

## Operational limits

Agent health describes Git drift, path count, CLI monitor state and this session's vault status. It does not measure provider availability or validate agent decisions. Use Refresh for a new reading. A matching checkpoint alone does not prove a backup exists.

Time Machine contains metadata. File previews require an encrypted archive. UTF-8 comparisons are limited to 64 KiB per side and 3,000 combined lines. Other files show backup size and hash. Only approved paths that remain changed and eligible are saved. No new files are enrolled automatically. Changes between polls can be missed. See GUIDE.md for the 100-file and 8 MiB limits.

Auto Vault runs while Desktop is open, including when explicitly hidden to a supported system tray. It does not start at login. Closing exits. Tray support depends on your desktop environment. The passphrase stays in process memory during the session. Stopping drops the app's reference without guaranteeing memory erasure. A pending write may complete. A changed branch stops the session. Archives accumulate until you manage storage yourself.

To uninstall, quit and remove only the versioned installation folder after confirming it contains no user data. Keep your encrypted archives, passphrase and repository metadata separately. The application is MIT. PySide6 Essentials and Qt have separate license terms. See the installed packages and https://pypi.org/project/PySide6-Essentials/ for details.

### Minimal Linux systems

On Ubuntu, Qt may require libegl1, libgl1, libxkbcommon0, libxcb-cursor0 and libxkbcommon-x11-0. Ask your system administrator to supply any missing runtime libraries before launch. The per-user installer does not modify system packages. A graphical desktop session is required to use the app.
