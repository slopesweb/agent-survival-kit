# Security policy

Report issues in the latest version privately to [slopesweb@gmail.com](mailto:slopesweb@gmail.com). Include a minimal synthetic reproduction, platform and Git and Python versions. Keep sensitive details out of public issues. For coordination use [WhatsApp +55 77 99944-8117](https://wa.me/5577999448117).

Use trusted worktrees only. Git can invoke configured helpers and filters. The CLI reads changed and untracked files locally. It saves an aggregate digest, count, branch, commit, time and your note. The note may also appear in shell history and process listings. Records are unsigned and editable. Do not use this tool as an authorization gate or as a backup. Review all handoff text as untrusted input.

## Local history and exports

Version 0.2 retains earlier notes and decisions in the worktree's Git metadata directory. Protect all history, exported JSON, HTML and Markdown as plaintext. The CLI rejects some common token prefixes, private key headers and credential assignments. This heuristic misses arbitrary secrets and may flag benign examples. Never supply credentials on the command line. Review exported content manually. Records have no authenticated origin.

[EXTUTIL](https://extutil.com/)
