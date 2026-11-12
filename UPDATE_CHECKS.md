# Scheduled shared skill updates

The macOS LaunchAgent checks when an update is due. Successful checks are at
least 72 hours apart; after an error it retries no sooner than six hours later.
The scheduler wakes hourly and at login to see whether a check is due. It does
not contact GitHub when no check is due. The Mac must be logged in and online.

`auto_update_skills.py` reads `skills.json` and retrieves each upstream Git
revision without executing upstream scripts. It checks that the locally
installed tree still matches the trusted fingerprint, merges the installed
upstream base, local version and new upstream files, validates the result, then
updates the local skill and recorded revision. The update preserves local
customizations when the merge is unambiguous. Conflicts, unknown revisions,
local changes after the trusted baseline, unsupported paths, and network errors
are reported without overwriting the affected skill. A changed inventory also
requires review.

A backup is made before replacement. Only the newest two automatic backups per
skill are kept under `~/.agents/skill-backups/automatic/`; other backups are not
removed. The report is `~/Library/Application Support/SharedSkillUpdates/report.md`.
A notification is requested if any skill is updated or an error occurs; actual
presentation depends on macOS notification settings. Skills are third-party
instructions and code; automatic updates do not constitute a security review.

Run `python3 auto_update_skills.py --force` to check immediately. The script
changes only shared skill directories and the inventory; it does not alter
project lint configurations, MCP settings, or credentials. It does not commit
or push changes. Codex, Antigravity and DSH may need a new session to load
updated skills.

OpenSpec workflow skills are tied to the installed OpenSpec CLI. If their
upstream version differs from `~/.local/bin/openspec --version`, automatic
replacement is held and a notification is requested for manual review. This
check does not update the CLI or project-local OpenSpec files.
