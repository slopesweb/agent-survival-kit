## Portable Desktop

Download the archive for your machine and extract the entire folder. Keep Git on PATH. Python, Qt and the cryptography runtime are bundled.

| Target | Archive | Open inside AgentSurvival |
| --- | --- | --- |
| Windows x64 | Windows-x86_64.zip | AgentSurvival.exe |
| Linux x64 | Linux-x86_64.tar.gz | ./AgentSurvival |
| macOS Apple Silicon | macOS-arm64.zip | AgentSurvival.app |

These builds have no publisher signature or Apple notarization. Compare your archive with SHA256SUMS.txt before opening it. Follow your organization's software policy. Linux requires a graphical session and Qt system libraries. The source archives are separate.

## Try a recovery

Open a disposable Git project with a commit. Edit a file, enable Auto Vault for that file and wait for a successful save. Stop Auto Vault and edit the file again. Open Recover files to compare both versions and extract a copy into a new folder.

Checkpoints contain metadata. Only a saved vault contains the selected file contents. Keep the passphrase and independent backups.

[Desktop guide](https://github.com/slopesweb/agent-survival-kit/blob/v0.6.0/DESKTOP.md) · [Interactive demo](https://slopesweb.github.io/agent-survival-kit/desktop.html) · [Report an issue](https://github.com/slopesweb/agent-survival-kit/issues) · [EXTUTIL](https://extutil.com/)
