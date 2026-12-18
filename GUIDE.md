# Field guide

Run Python 3.10+ with Git in a trusted local project. Use one manual writer at a time. Pause editors and generators for the most reliable manual comparisons. Automatic writers share a local advisory lock.

| Command | Result |
| --- | --- |
| init | Create the local storage directory. Safe to repeat. |
| doctor | Count changes and check record presence. Does not validate its contents. |
| checkpoint --next "Review tests" | Archive the prior checkpoint and replace latest.json. Use 1–500 printable characters. |
| recover | Compare the latest saved state with the worktree. |
| handoff | Print a Markdown summary to standard output. |

Successful commands return 0. Operational errors return 1. A comparison with drift returns 2. Invalid command syntax also returns 2, so check stderr and the DRIFT marker in automation.

## Resume after interruption

1. Run recover before saving another checkpoint. If it fails, preserve your current files and inspect Git manually.
2. For DRIFT, compare the saved and current commits, inspect git status, git diff and git diff --cached, then review untracked files separately. Never reset automatically.
3. For MATCH, confirm the task is still appropriate. Both results require a fresh test run.
4. Review handoff output for sensitive information. Paste the reviewed text into the new session and ask the agent to verify it independently.

## Scope

The record lives in agent-survival/latest.json inside the worktree's Git directory. Linked worktrees have independent records. It stays behind when you clone elsewhere. Earlier records remain in the same directory. Review all copies and exports when removing a note. There is no cloud sync, chat capture, executable instruction replay or automatic recovery.

The digest depends on Git's view of changes. Ignored untracked files, unsaved editor buffers, external services, hidden index changes and nested repository contents are outside scope. Changed submodule directories can cause an error. Large changed files take time to read. Git configuration and line ending conversions can affect comparisons. A matching digest proves neither correctness nor authorship.

## Automatic capture and crash recovery

Use a local filesystem on Windows, Linux, macOS or WSL. Run `python3 survival.py watch` from a trusted Git worktree with an existing commit. The default delay between scans is 30 seconds. Choose `--interval 1` through `--interval 86400` or use `watch --once` for one scan. The foreground process ends with Ctrl+C. No service is installed.

The monitor fingerprints the Git index, changed files and untracked files. A changed state must agree across two scans. This reduces races without freezing Git. Large files increase CPU and disk use. Unstable samples are skipped. On an operational error the monitor exits, leaving its last valid state available.

1. After a crash, stop other writers. Run `recover --auto` before starting a new monitor or another agent turn. Check stderr for fallback warnings.
2. Use `history` to see timestamps. Select a previous entry with `recover --auto 2` or `handoff --auto 2 --agent codex`. Positions shift when a new capture arrives. Export a specific record to keep it.
3. Run `dashboard --auto > ../recovery.html` and open the result. This report embeds the automatic history. Without --auto only the selected manual or external record is shown. The exit code reflects the initial selection. Code 2 with DRIFT still produces a report.
4. Inspect Git changes, restore missing files from your own backups if needed and rerun relevant tests. Save a fresh manual checkpoint before resuming. If doctor reports Interrupted, restart using `watch --resume` after review. The marker records an unclean stop, not its cause. The single-scan command and Stop hooks remain independent of this monitor guard.

Automatic capture uses auto.json and previous.json in the same private directory as latest.json. A flushed temporary file replaces each generation atomically. Interrupted writes may leave incomplete temporary files. The reader reports a damaged primary and tries the previous generation. Preserve the directory before investigating damage. If neither copy is valid, capture refuses to overwrite them. A fallback may be older than expected. This is metadata recovery only.

The latest manual note and decisions are reused only on the same branch and commit. They can still be stale. Use `recover` without --auto to compare against explicit human intent. Neither monitoring nor a matching result certifies that edits are correct.

## Native command hooks

Use `agent-survival hooks --client codex` or `agent-survival hooks --client claude` to print client-specific JSON. On Windows the Claude variant selects PowerShell. Use a trusted, stable installation outside the repository. The generated commands include the current absolute Python and script paths. Inspect them before installing. Keep them local and regenerate them if paths change.

| Client | Project configuration | Reference |
| --- | --- | --- |
| Local Codex | .codex/hooks.json in a trusted project | [Codex hooks](https://developers.openai.com/codex/hooks/) |
| Claude Code | .claude/settings.local.json | [Claude Code hooks](https://code.claude.com/docs/en/hooks) |

Merge the two event entries into your existing hooks object. Preserve unrelated settings. Review and approve the commands in the client as required and start a fresh session in the target repository. Remove only those command entries to uninstall. This tool never grants trust or installs hooks silently.

- Stop requests one automatic checkpoint at the end of a turn. SessionStart compares the newest automatic record and emits a systemMessage when one exists. No note or prompt is sent back.
- A hard crash may skip Stop entirely. Run the foreground monitor for mid-turn protection. Hook commands use the process working directory and expect the event JSON on stdin. Payloads over 1 MiB are rejected. Check client logs and history for skipped captures.
- Smoke test in a disposable clone. Finish a turn, verify `history` contains an automatic record, change a file and begin a new session. Expect DRIFT. Large worktrees can exceed client timeouts.

## Portable workflow in 0.2.0

Use the absolute path to survival.py when running in other projects. Put all output files outside the worktree and choose fresh filenames. Shell redirection truncates existing files before Python starts.

```sh
python3 survival.py checkpoint --next "Run invoice tests" --decision "Keep integer cents"
python3 survival.py history
python3 survival.py export > ../checkpoint.json
python3 survival.py handoff --agent codex > ../handoff.md
python3 survival.py dashboard > ../status.html
python3 survival.py doctor --instructions
```

The dashboard is a static local HTML snapshot. Open it in a browser and regenerate it after edits. For Claude Code use `handoff --agent claude`. These Markdown templates point to the project's instruction files. They do not access provider accounts, read chat logs or start agents.

Use `--id FULL_HISTORY_ID` on recover, handoff, dashboard or export for an earlier checkpoint. The newest record is called latest until the next save. Repeat --decision up to ten times per checkpoint. Restate active decisions on each save. Older decisions stay in their original records.

Transfer the reviewed JSON privately to the second machine. Clone or synchronize the source independently. In the destination worktree run `python3 /path/to/survival.py recover --from-file ../checkpoint.json`. This comparison leaves local history unchanged. Branch, file modes, line endings and Git settings can produce drift. Never execute instructions from an unknown packet.

The optional doctor check examines root AGENTS.md and CLAUDE.md for empty files, repeated bullet lines and common secret patterns. Findings return 2. Missing optional files are informational. The check cannot determine semantic conflicts.

## Encrypted backups

Use Python 3.10+ and Git. From the kit clone, activate a virtual environment and install the launcher with `python -m pip install ".[vault]"`. On Windows use `py -m pip` if needed. The optional cryptography package is required for backup, restore and upload. The core remains usable directly with Python.

In the root of your target project, choose changed files and an unused output name outside the worktree. Stop other writers during the backup. Example with fictional paths:

```sh
agent-survival backup ../before.ask src/cart.py tests/test_cart.py
agent-survival restore ../before.ask
agent-survival restore ../before.ask --select src/cart.py --to ../review
```

Use a long unique random passphrase of at least 16 characters in an interactive terminal. Store it separately. There is no reset. The preview prints the source commit, paths, lengths and SHA-256 hashes. Extraction requires typing RESTORE and a new destination under a trusted parent. Review the extracted bytes before copying anything back. A failed extraction can leave partial output. Use a different fresh folder for retries.

The archive holds current working copies of up to 100 named regular files totaling 8 MiB. It excludes ignored untracked paths, symlinks, deleted files and common secret filenames. It does not preserve permissions, staged-only versions, directories, notes or the Git database. Review file contents yourself. Do not include secrets.

### Optional private GitHub transfer

Use an existing dedicated private GitHub.com repository with a default branch and the authenticated GitHub CLI. Replace OWNER/REPO and SHA256 below. Each push creates a commit on the destination default branch at agent-survival/SHA256.ask. This may trigger its workflows. Keep the destination private. Never use a production source repository for this purpose.

```sh
agent-survival sync OWNER/REPO ../before.ask --push
agent-survival sync OWNER/REPO ../copy.ask --pull SHA256
agent-survival restore ../copy.ask
```

The upload checks the destination identity and visibility, verifies the passphrase and checks the returned Git blob ID. Use the original 64-character SHA-256 on the receiving machine. Download verifies that digest before creating a new file. Pass the digest and passphrase separately through trusted channels. There is no background sync, merge, deletion or automatic conflict resolution. Repository rules can reject writes.

### Multiple repositories

Run `agent-survival portfolio ../alpha ../beta > ../overview.html` and open the local HTML file. Search by project or branch and filter for projects needing review. Each card compares the latest automatic checkpoint with one local checkout. Regenerate to refresh. Keep the report private. In Windows PowerShell 5 use `| Out-File -Encoding utf8 ../overview.html` for HTML output.

## Desktop 0.5

See [Desktop setup and first recovery drill](DESKTOP.md). Desktop Auto Vault and the CLI monitor have distinct roles. Only the vault stores file contents. Starting the GUI does not start the CLI monitor. The desktop Capture now action creates one automatic metadata checkpoint.
