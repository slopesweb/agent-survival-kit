<p align="center"><img src="docs/logo.svg" width="108" alt="Agent Survival Kit mountain beacon"></p>
<h1 align="center">Agent Survival Kit</h1>
<p align="center"><strong>Know what changed while your coding agent was away.</strong></p>
<p align="center"><a href="https://slopesweb.github.io/agent-survival-kit/">Interactive demo</a> · <a href="README.pt-BR.md">Português</a> · <a href="GUIDE.md">Field guide</a> · <a href="SECURITY.md">Security</a> · <a href="LICENSE">MIT</a></p>

Your AI session ends in the middle of a fix. A teammate edits the same file. Git still says “modified.” Should the next agent trust the old plan?

Agent Survival Kit compares a local checkpoint with the current branch, commit, staging area and changed files. It prints **MATCH** or **DRIFT** and a handoff you can review before sharing with any coding assistant.

## Portable Desktop · v0.6.0

[Windows x64](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/Agent-Survival-Kit-0.6.0-Windows-x86_64.zip) · [Linux x64](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/Agent-Survival-Kit-0.6.0-Linux-x86_64.tar.gz) · [macOS Apple Silicon](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/Agent-Survival-Kit-0.6.0-macOS-arm64.zip)

Extract the entire archive and open AgentSurvival. **Git is required. Python is included.** These builds have no publisher signature or Apple notarization. Check [SHA-256](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/SHA256SUMS.txt) and the [platform requirements](DESKTOP.md) before launch.

[Try a simulated recovery](https://slopesweb.github.io/agent-survival-kit/desktop.html) · [Release notes](https://github.com/slopesweb/agent-survival-kit/releases/tag/v0.6.0) · [Launch kit](launch/README.md)

### Find the edit that changed the plan

Open a trusted Git worktree. Capture a checkpoint, then refresh after the next edit. Select a timeline entry to see whether the checkout still matches the saved state.

![Time Machine flags drift on the invoice branch](docs/images/timeline.png)

### Recover just the file you need

Enable Auto Vault for selected changed files. After a successful save, compare your current file with the encrypted copy and extract to a fresh folder. Both screenshots show the packaged app with a synthetic project.

![Recovery compares integer truncation with saved decimal rounding](docs/images/recovery.png)

Prefer source? With Git and Python 3.12 available, run `python install.py` from a trusted clone. The separate CLI supports Python 3.10+.

**Checkpoints hold metadata. Auto Vault saves file contents only after you enable it for specific paths.** The 30-second poll may miss edits. Retain independent backups.

## CLI and portfolio

[Explore six fictional projects](https://slopesweb.github.io/agent-survival-kit/portfolio.html) · [Backup and restore guide](GUIDE.md#encrypted-backups)

In an activated virtual environment, run these commands from a trusted clone of this repository. Use `python -m pip install .` for the core alone.

```sh
python -m pip install ".[vault]"
agent-survival --version
agent-survival portfolio ../project-one ../project-two > ../overview.html
```

**Watch records metadata. Use an explicit backup or enable Auto Vault to save file contents.** Use `backup` for selected uncommitted files, `restore` to preview them and `sync` for an optional encrypted transfer to a private GitHub repository. After an unexpected stop, inspect `recover --auto` before `watch --resume`.

## Try it in a disposable clone

Use a new directory and a POSIX shell. The example edits only a new demo file inside the clone.

```sh
git clone https://github.com/slopesweb/agent-survival-kit.git
cd agent-survival-kit
python3 survival.py init
echo first > demo.txt
python3 survival.py checkpoint --next "Review demo.txt before continuing"
python3 survival.py recover
echo second > demo.txt
python3 survival.py handoff
```

The first check prints **MATCH**. The final command reports **DRIFT** and exits with code 2 because the contents changed. Inspect the work before proceeding.

## Use it in your own repository

Keep the script outside your target project. From inside a trusted Git worktree with at least one commit, run the following commands in the same shell.

```sh
KIT=/absolute/path/to/agent-survival-kit/survival.py
python3 "$KIT" doctor
python3 "$KIT" checkpoint --next "Review the failing invoice test"
# After the interruption
python3 "$KIT" recover
python3 "$KIT" handoff
```

**A checkpoint is metadata, not a backup.** Earlier records stay in local history. Commit or back up your code separately. Checkpoint commands leave your worktree and remote untouched. Keep secrets out of the next step and review the output before pasting it anywhere.

## Automatic recovery in 0.3

Run the monitor in a separate terminal on Windows, Linux, macOS or WSL. The first capture runs immediately. Subsequent scans skip unchanged states. Stop with Ctrl+C.

```sh
python3 "$KIT" watch --interval 30
```

After an interruption, check the previous state **before restarting** the monitor. The automatic history retains up to twenty distinct records. Manual history stays separate.

```sh
python3 "$KIT" recover --auto
python3 "$KIT" history
python3 "$KIT" dashboard --auto > ../recovery.html
```

[Explore the interactive sample](https://slopesweb.github.io/agent-survival-kit/recovery.html) · [Connect Codex or Claude Code](GUIDE.md#native-command-hooks)

The offline dashboard lets you select a record and show only differences. It compares records with the worktree observed at generation time. Treat the report as private. A sudden shutdown may lose changes since the last successful capture.

## Portable workflow

- Compare an older checkpoint with `history` and `recover --id ID`.
- Carry decisions between clones with `export` and `recover --from-file PATH`.
- Create reviewed Markdown for Codex or Claude Code with `handoff --agent codex` or `handoff --agent claude`.
- Render an offline report with `dashboard` and check local rules with `doctor --instructions`.

[Follow the portable workflow](GUIDE.md#portable-workflow-in-020). Exports contain plaintext. Secret checks are heuristic.

## How it works

| Signal | What the CLI checks |
| --- | --- |
| Branch and HEAD | A branch switch or a different commit |
| Git index | Staged objects, modes and paths |
| Working tree | Git status plus SHA-256 over changed and untracked regular files and link targets |
| Next step | Your short instruction, stored locally in plain text |

Read the [field guide](GUIDE.md) for boundaries, exit codes and recovery steps. Run the [test suite](CONTRIBUTING.md) or [report a bug](https://github.com/slopesweb/agent-survival-kit/issues). See [release notes](CHANGELOG.md) for compatibility and limits.

## EXTUTIL

[extutil.com](https://extutil.com/) · [slopesweb@gmail.com](mailto:slopesweb@gmail.com) · [WhatsApp +55 77 99944-8117](https://wa.me/5577999448117) · [GitHub](https://github.com/slopesweb)
