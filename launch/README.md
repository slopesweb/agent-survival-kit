# Agent Survival Kit 0.6.0 · International launch

Drafts for the maintainer. Check community rules and verify the current downloads before posting. Use one relevant channel at a time and answer questions personally.

[Project](https://github.com/slopesweb/agent-survival-kit) · [Downloads](https://github.com/slopesweb/agent-survival-kit/releases/tag/v0.6.0) · [Live walkthrough](https://slopesweb.github.io/agent-survival-kit/desktop.html)

## Press assets

- [Timeline](../docs/images/timeline.png) — Alt text “Agent Survival Desktop flags drift after an invoice calculation changes on the same Git branch.”
- [Recovery](../docs/images/recovery.png) — Alt text “The recovery window compares a truncated invoice total with a saved decimal rounding rule.”
- [Logo](../docs/logo.svg) · [Screenshots from all three platforms](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/Agent-Survival-Kit-0.6.0-Screenshots.zip)

The screenshots show the packaged application with a synthetic invoice project. Label the browser walkthrough as a simulation. Use the recovery screenshot for a technical audience and the timeline for a project overview.

## Show HN

**Show HN: Agent Survival Kit – Check what changed after a coding agent stops**

Submit https://github.com/slopesweb/agent-survival-kit as the URL.

**First comment**

I built this because a handoff can go stale while Git still says “modified.” Imagine a teammate changes a rounding rule in a file your agent had already edited. The branch, commit and short status can all look identical.

Agent Survival Kit compares a local fingerprint with the current checkout. You can review the differences before feeding an old plan to another agent. For files you explicitly select, an optional encrypted vault can save a working copy and recover it to a separate directory.

The desktop now ships with Python and Qt for Windows x64, Linux x64 and Apple Silicon. Git is still required. The builds are unsigned. You can also inspect and run the source. A metadata checkpoint alone cannot recover lost bytes, and polling can miss short-lived edits.

What change would make you stop and review a handoff before continuing?

## Reddit · developer tooling

**How do you spot a stale AI handoff when git status looks the same?**

I maintain an open-source tool called Agent Survival Kit. Here is a small experiment you can try on a throwaway branch. Modify a tracked file, record the short Git status, then change the same line again. Compare the two status outputs. Would you trust the previous session’s next step?

My approach is to save a local fingerprint and flag changes before resuming. I also added opt-in encrypted copies for selected edits. The recovery view shows a diff before you extract anything. I'd love feedback on which changes deserve a warning, especially from people switching between coding tools.

Source and limitations: https://github.com/slopesweb/agent-survival-kit

## LinkedIn

A teammate fixes invoice rounding while your AI session is offline. The file was already modified. Your old handoff still says “finish rounding.”

We built Agent Survival Kit at EXTUTIL to make that conflict visible before you resume. Review the checkpoint, compare a saved version and recover a copy without overwriting the current file.

Version 0.6.0 brings portable desktop downloads for Windows, Linux and Apple Silicon. Bring Git. Python is included. File backups require opting in.

Try the simulated recovery and tell us where you would pause for human review.

https://slopesweb.github.io/agent-survival-kit/desktop.html

## X / Bluesky

Git still says “modified.” Did your agent’s plan go stale? Agent Survival Kit 0.6.0 checks for drift and can save selected edits locally. Portable desktop for Windows, Linux and Apple Silicon. Git required. https://github.com/slopesweb/agent-survival-kit

## DEV Community article

**Two edits, one Git status: testing a coding agent handoff**

When I resume an interrupted session, my first question is whether the last instruction still makes sense. Here is a small test you can repeat with Git and a POSIX shell in a temporary directory.

```sh
mkdir handoff-demo && cd handoff-demo
git init -q
printf 'total = subtotal\n' > invoice.py
git add invoice.py
git -c user.name=Demo -c user.email=demo@example.org commit -qm "Start invoice"
printf 'total = round(subtotal, 2)\n' > invoice.py
git status --short
git hash-object invoice.py
```

Open this directory in Agent Survival Desktop. Record a checkpoint. To test actual file recovery, enable Auto Vault for invoice.py and wait for a confirmed save. Stop Auto Vault before the next edit.

```sh
printf 'total = int(subtotal)\n' > invoice.py
git status --short
git hash-object invoice.py
```

The short status still shows a modified invoice.py. The content hashes differ. Refresh the desktop timeline and look for DRIFT. A change might be intentional. Review it with the person who made it before continuing.

If you saved a vault, compare the versions under Recover files and extract to a fresh directory. The working file still contains the integer conversion. You decide which calculation should ship.

I maintain [Agent Survival Kit](https://github.com/slopesweb/agent-survival-kit). The desktop runs locally, requires Git and includes its Python runtime. The CLI is available separately. Keep commits and independent backups in your workflow. Polling every 30 seconds leaves a gap.

## Rollout and feedback

1. Day 1 — Record stars and per-asset download counts. Submit Show HN during a staffed support window. Track first-run issues by OS and architecture.
2. Day 2 — Publish the walkthrough on DEV and share the recovery image on LinkedIn. Use X or Bluesky for the short version.
3. Day 3 — Join one relevant Reddit discussion where self-promotion is allowed. Disclose maintainership. Avoid duplicate posts.
4. Day 7 — Compare download deltas by platform, unique visitors, new stars and confirmed recovery reports. Downloads do not establish active use. Prioritize reproducible launch failures.

For support, ask for OS, architecture, version and a synthetic reproduction. Never request a vault, passphrase or private source. Direct sensitive reports to [Security](../SECURITY.md).

[EXTUTIL](https://extutil.com/) · slopesweb@gmail.com · [WhatsApp +55 77 99944-8117](https://wa.me/5577999448117)
