# Scheduled upstream checks

A macOS LaunchAgent runs `check_skill_updates.py` weekly on Monday at 10:00.
It reads `skills.json`, asks GitHub for the current contents of each upstream
skill directory, and writes a report and comparison state to
`~/Library/Application Support/SharedSkillUpdates/`. It does not change skills.

For a skill with a recorded installed revision, the directory is compared with
that revision. This establishes an upstream difference, not whether local files
were edited. When the installed revision is unknown, the first successful check
sets an upstream observation baseline. Subsequent upstream changes are reported
against that baseline; this cannot establish whether the initial installation
was current. Errors are reported as errors, never as an up-to-date result.

A notification is requested when known upstream differences, newly observed
changes, or errors exist. Notifications depend on macOS notification settings.
The LaunchAgent runs in the logged-in user's session; the Mac needs a network
connection. To check manually, run `python3 check_skill_updates.py` from this
repository. Inspect `report.md` for results. To update a skill, compare the full
upstream changes and local customizations, keep a backup, verify, and record the
revision according to `SKILLS.md`; this scheduler does not apply updates.
