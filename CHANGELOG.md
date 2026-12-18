# Release notes

## 0.6.0 — 2026-12-18

- Bundle Python, Qt and cryptography for Windows x64, Linux x64 and macOS Apple Silicon. Git remains external.
- Test extracted applications with a temporary repository, encrypted save, drift detection, diff and selective recovery.
- Add actual desktop captures, download verification instructions and English launch material.

## 0.5.0 — 2026-12-18

- Launch a Qt desktop for Windows, Linux or macOS using a per-user source installer.
- Discover local projects and inspect checkpoint history, Git drift and CLI monitor status.
- Save approved working copies with session-only Auto Vault.
- Compare text and extract selected files with a guided workflow.
- Hide to the system tray when the environment advertises support.

## 0.4.0 — 2026-12-18

- Add an optional encrypted vault, selective extraction and manual private GitHub transfer.
- Detect interrupted monitors and support native Windows locks.
- Add a multi-project HTML overview and a pip-installed launcher.
- Exercise CLI clients against local response fixtures in CI.

## 0.3.0 — 2026-12-18

- Monitor changes in the foreground or take one automatic checkpoint.
- Retain twenty automatic records separately from manual history and fall back to the previous readable generation.
- Generate command hook configuration for local Codex and Claude Code. No configuration is changed automatically.
- Compare records and filter differences in an offline interactive dashboard.
- Keep reading v1 and v2 checkpoint metadata. Automatic capture requires POSIX locking. No files are restored or uploaded.

## 0.2.0 — 2026-12-18

- Preserve earlier checkpoints, including valid v1 records on the first subsequent save.
- Export JSON and compare a transferred record without overwriting local history.
- Record decisions and render Markdown handoffs for Codex and Claude Code.
- Generate a local HTML status report and check root agent instruction files.
- Reject common credential patterns in notes, decisions and branch names.

Version 0.1 cannot interpret v2 records. Preserve your original metadata before downgrading. Recovery compares metadata only. There is no automatic synchronization or file restoration.

## 0.1.0 — 2026-12-18

Initial Git comparison, next-step notes, handoff and doctor.
