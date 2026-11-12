# Shared agent environment

`AGENTS.md` is the shared instruction source on this machine. `~/.agents/AGENTS.md` points here; agent-specific paths point to that shared path. Skills remain in `~/.agents/skills/` and retain their existing owners and licenses. Do not store credentials or private data in this repository.

Run `python3 check_environment.py` to check file links, expected skill files and Antigravity's configured skill entries. This only inspects configuration; it does not establish that an agent has loaded or executed a skill. Runtime checks and the evaluation cases are in `evaluation.md`.

Before changes, inspect the worktree and preserve unrelated work. Verify links and configuration after any migration. Never replace credentials or per-project settings as part of shared instruction updates.

For weekly upstream checks independent of Codex, see `UPDATE_CHECKS.md`.
