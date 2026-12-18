# Release notes

## 0.2.0 — 2026-12-18

- Preserve earlier checkpoints, including valid v1 records on the first subsequent save.
- Export JSON and compare a transferred record without overwriting local history.
- Record decisions and render Markdown handoffs for Codex and Claude Code.
- Generate a local HTML status report and check root agent instruction files.
- Reject common credential patterns in notes, decisions and branch names.

Version 0.1 cannot interpret v2 records. Preserve your original metadata before downgrading. Recovery compares metadata only. There is no automatic synchronization or file restoration.

## 0.1.0 — 2026-12-18

Initial Git comparison, next-step notes, handoff and doctor.
