# Shared skills

The inventory in `skills.json` is the single list of shared skills for the
configuration checker and periodic upstream update. Each entry records its purpose, upstream repository, repository path and
installed revision where known, plus optional `update_policy` (`"auto"` by
default, `"notify"` to report upstream diffs without auto-applying, or `"local"`
for locally authored skills with no upstream repository) and `hub` (the local
router hub skill that automatically loads a `disable-model-invocation: true`
child skill). A null revision means the
installed upstream revision was not recorded; it must not be assumed to match
the latest version. Verify repository paths and ownership before applying an
update.

### Adding a skill to a hub
1. Add `disable-model-invocation: true` to `~/.agents/skills/<name>/SKILL.md`.
2. Add a routing table row in the target hub (`ui-motion-hub` or `specialty-tools-hub`) pointing to `~/.agents/skills/<name>/SKILL.md`.
3. Set `"hub": "<hub-name>"` on the skill's entry in `skills.json` and run `python3 check_environment.py`.

Skills are installed under `~/.agents/skills/`; their files are managed outside
this repository. Preserve upstream licenses and attribution, project-specific
lint choices, local adaptations and additional files when updating. Compare all
files, not only `SKILL.md`. Do not overwrite a locally modified skill blindly.
Keep a recoverable backup before changing an installed skill; verify references,
relevant scripts and agent configuration afterwards. Record the verified
installed revision in `skills.json`. If the original version or the safety of a
merge cannot be established, report the uncertainty and leave that skill intact.

Run `python3 check_environment.py` to verify registered skill files and
Antigravity's allowlist. This is a configuration check, not proof of runtime
skill activation. Modern Web Guidance invokes an independently updated CLI via
`npx`; the skill revision does not pin the CLI version. Its usage telemetry is
controlled separately by the upstream CLI.
