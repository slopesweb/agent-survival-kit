# Field guide

Run Python 3.10+ with Git in a trusted local project. Use one writer at a time. Pause editors, generators and agents during capture and comparison.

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
