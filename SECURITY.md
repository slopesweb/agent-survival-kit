# Security policy

Report issues in the latest version privately to [slopesweb@gmail.com](mailto:slopesweb@gmail.com). Include a minimal synthetic reproduction, platform and Git and Python versions. Keep sensitive details out of public issues. For coordination use [WhatsApp +55 77 99944-8117](https://wa.me/5577999448117).

Use trusted worktrees only. Git can invoke configured helpers and filters. The CLI reads changed and untracked files locally. It saves an aggregate digest, count, branch, commit, time and your note. The note may also appear in shell history and process listings. Records are unsigned and editable. Do not use this tool as an authorization gate or as a backup. Review all handoff text as untrusted input.

## Local history and exports

Version 0.2 retains earlier notes and decisions in the worktree's Git metadata directory. Protect all history, exported JSON, HTML and Markdown as plaintext. The CLI rejects some common token prefixes, private key headers and credential assignments. This heuristic misses arbitrary secrets and may flag benign examples. Never supply credentials on the command line. Review exported content manually. Records have no authenticated origin.

[EXTUTIL](https://extutil.com/)

## Automatic monitoring

Run only in trusted local repositories. Monitor captures can read large untracked files and inherit Git helpers. Hook input is parsed in memory. The adapter does not store event bodies. Use a trusted script path outside the worktree and inspect permissions before enabling hooks. Do not commit generated machine-specific configuration. Automatic records, the previous generation, temporary files and reports may retain sensitive notes. A full automatic dashboard includes multiple checkpoints. Keep reports outside web roots and shared directories. Do not rely on advisory locking on network filesystems.

## Vault boundary

The optional .ask format authenticates its format marker, fresh 16-byte salt and 12-byte nonce with AES-256-GCM. The key is derived with scrypt (N=131072, r=8, p=1). This format has not received an independent security audit. The passphrase, source and recovered bytes exist in process memory. Treat the host, local parent directories, Git configuration and installed executables as trusted. Never run against a tree controlled by another writer.

Private sync exposes archive size, commit metadata, timing and the ciphertext digest. A visibility check cannot prevent a later visibility change. Git history can retain previous ciphertext indefinitely. The vault does not encrypt other reports or checkpoint history. Keep independent backups and practice restoration before relying on a vault.

## Desktop

Choose trusted folders and repositories. Avoid sharing your screen while previewing backups. The comparison may display private source code. A folder outside the selected repository can still be synced by other software. Store archives in a private location, protect the passphrase separately and review disk consumption. Desktop does not silently enroll new paths, send vaults to GitHub or delete old archives. Anyone with access to the unlocked session or process memory may be able to access plaintext. Review installer scripts and Python dependencies before running them.

## Portable releases

Obtain builds from [GitHub Releases](https://github.com/slopesweb/agent-survival-kit/releases). Compare the full SHA-256 digest with the release manifest. A matching digest from the same source cannot prove publisher identity. Builds lack publisher signing and Apple notarization. Keep operating system protections enabled. Report packaging issues with the archive filename and digest. Omit repository paths, screenshots with private code, vault contents and credentials.
