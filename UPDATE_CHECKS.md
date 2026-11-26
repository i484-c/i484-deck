# Scheduled shared skill updates

The macOS LaunchAgent checks when an update is due. Successful checks are at
least 72 hours apart; after an error it retries no sooner than six hours later.
The scheduler wakes hourly and at login to see whether a check is due. It does
not contact GitHub when no check is due. The Mac must be logged in and online.

`auto_update_skills.py` reads `skills.json` and first checks each repository's
`HEAD` via `git ls-remote`, cloning only when upstream `HEAD` differs from
`installed_revision`. It retrieves each upstream Git revision without executing
upstream scripts. Skills with `"update_policy": "notify"` (used for skills
containing executable scripts or substantial local adaptations) record the
available revision, compare URL, and changed files in the report without
modifying local files or `skills.json`; run
`python3 auto_update_skills.py --force --apply-notify` after reviewing the diff
to apply them. Skills with `"update_policy": "local"` have no upstream repository; the
updater validates their `SKILL.md` frontmatter locally and skips upstream checks.
Skills defaulting to `"auto"` verify that the locally installed
tree still matches the trusted fingerprint, merge the installed upstream base,
local version and new upstream files, validate the result, then update the
local skill and recorded revision. The update preserves local customizations
when the merge is unambiguous. Conflicts, unknown revisions, local changes after
the trusted baseline, unsupported paths, and network errors are reported without
overwriting the affected skill. A changed inventory also requires review.

A backup is made before replacement. Only the newest two automatic backups per
skill are kept under `~/.agents/skill-backups/automatic/`; other backups are not
removed. The automatic update report is `~/Library/Application Support/SharedSkillUpdates/report.md`, which includes changed-file summaries and compare URLs under `## Change details`. The separate read-only checker writes `check-report.md` in the same directory.
A notification is requested if any skill is updated, has a `notify`-only update
available, or an error occurs; actual presentation depends on macOS notification
settings. Skills are third-party instructions and code; automatic updates do not
constitute a security review.

Run `python3 auto_update_skills.py --force` to check immediately. The script
changes only shared skill directories and the inventory; it does not alter
project lint configurations, MCP settings, or credentials. When one or more
skills update cleanly and the environment configuration check passes, it commits
only `skills.json` and pushes to the configured `origin/main` of the private
`ishibashi-c/i484-deck` repository even if another skill failed in the same run
(failed skills are still reported and retried no sooner than six hours later).
Preflight failures also observe the six-hour retry interval when a trusted state
file exists. It stops without committing if the repository is dirty before the
run, its local and remote histories differ, or validation fails. If a commit or
push fails, inspect the report and repository before resuming; a local commit or
uncommitted inventory change may remain and requires manual resolution. Git
hooks and branch protections remain active. The automated commit records
revisions, not skill contents or a semantic review of local adaptations. Codex,
Antigravity and DSH may need a new session to load updated skills.
