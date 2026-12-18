# Field guide

Run Python 3.10+ with Git in a trusted local project. Use one writer at a time. Pause editors, generators and agents during capture and comparison.

| Command | Result |
| --- | --- |
| init | Create the local storage directory. Safe to repeat. |
| doctor | Count changes and check record presence. Does not validate its contents. |
| checkpoint --next "Review tests" | Atomically replace the latest record. Use 1–500 printable characters. |
| recover | Compare the latest saved state with the worktree. |
| handoff | Print a Markdown summary to standard output. |

Successful commands return 0. Operational errors return 1. A comparison with drift returns 2. Invalid command syntax also returns 2, so check stderr and the DRIFT marker in automation.

## Resume after interruption

1. Run recover before saving another checkpoint. If it fails, preserve your current files and inspect Git manually.
2. For DRIFT, compare the saved and current commits, inspect git status, git diff and git diff --cached, then review untracked files separately. Never reset automatically.
3. For MATCH, confirm the task is still appropriate. Both results require a fresh test run.
4. Review handoff output for sensitive information. Paste the reviewed text into the new session and ask the agent to verify it independently.

## Scope

The record lives in agent-survival/latest.json inside the worktree's Git directory. Linked worktrees have independent records. It stays behind when you clone elsewhere. Delete that record to forget the checkpoint. There is no cloud sync, chat capture, executable instruction replay or automatic recovery.

The digest depends on Git's view of changes. Ignored untracked files, unsaved editor buffers, external services, hidden index changes and nested repository contents are outside scope. Changed submodule directories can cause an error. Large changed files take time to read. Git configuration and line ending conversions can affect comparisons. A matching digest proves neither correctness nor authorship.
