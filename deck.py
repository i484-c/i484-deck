#!/usr/bin/env python3
"""Minimal CLI for managing the i484-deck shared agent environment."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_MANIFEST = REPO_ROOT / "skills.json"
DEFAULT_AGENTS_MD = REPO_ROOT / "AGENTS.md"

RunCmd = Callable[..., subprocess.CompletedProcess[str]]


def default_run_cmd(
    args: list[str], *, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        check=True,
        text=True,
        capture_output=True,
    )


def load_manifest(manifest_path: Path) -> dict[str, Any]:
    with manifest_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("skills.json must be a JSON object")
    return data


def validate_manifest(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if data.get("version") != 2:
        errors.append(f"Unsupported manifest version: {data.get('version')!r} (expected 2)")

    max_skills = data.get("max_skills")
    if not isinstance(max_skills, int) or max_skills < 1:
        errors.append("max_skills must be a positive integer")

    skills = data.get("skills")
    if not isinstance(skills, list):
        errors.append("skills must be a list")
        return errors

    if isinstance(max_skills, int) and len(skills) > max_skills:
        errors.append(
            f"Skill count ({len(skills)}) exceeds max_skills ({max_skills}); "
            "remove an existing skill before adding a new one."
        )

    seen_names: set[str] = set()
    for idx, entry in enumerate(skills):
        if not isinstance(entry, dict):
            errors.append(f"skills[{idx}] must be an object")
            continue

        name = entry.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"skills[{idx}] is missing a valid name")
            continue
        if "/" in name or "\\" in name or name in {".", ".."}:
            errors.append(f"skills[{idx}] has unsafe name: {name!r}")
        if name in seen_names:
            errors.append(f"Duplicate skill name: {name!r}")
        seen_names.add(name)

        source = entry.get("source")
        if source not in {"local", "github"}:
            errors.append(f"Skill {name!r} has invalid source: {source!r}")
            continue

        if source == "github":
            for field in ("repository", "path", "revision"):
                val = entry.get(field)
                if not isinstance(val, str) or not val.strip():
                    errors.append(f"GitHub skill {name!r} is missing {field!r}")

    return errors


def resolve_symlink_targets(
    home_dir: Path, agents_md_path: Path
) -> list[tuple[Path, Path]]:
    shared_agents = home_dir / ".agents" / "AGENTS.md"
    return [
        (shared_agents, agents_md_path.resolve()),
        (home_dir / ".codex" / "AGENTS.md", shared_agents),
        (home_dir / ".gemini" / "AGENTS.md", shared_agents),
        (home_dir / ".dsh" / "AGENTS.md", shared_agents),
    ]


def ensure_symlinks(home_dir: Path, agents_md_path: Path) -> list[str]:
    if not agents_md_path.exists():
        raise FileNotFoundError(f"AGENTS.md not found: {agents_md_path}")

    messages: list[str] = []
    for link_path, target_path in resolve_symlink_targets(home_dir, agents_md_path):
        link_path.parent.mkdir(parents=True, exist_ok=True)
        if link_path.is_symlink():
            if link_path.resolve() == agents_md_path.resolve():
                messages.append(f"OK symlink: {link_path}")
                continue
            link_path.unlink()
        elif link_path.exists():
            raise RuntimeError(
                f"Refusing to overwrite non-symlink file: {link_path}. "
                "Back it up or remove it manually first."
            )
        link_path.symlink_to(target_path)
        messages.append(f"Linked: {link_path} -> {target_path}")
    return messages


def _has_disable_model_invocation(skill_md: Path) -> bool:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return bool(match and re.search(r"^disable-model-invocation:\s*true\b", match.group(1), re.M))


def _strip_disable_model_invocation(skill_md: Path) -> None:
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^(---\n)(.*?)(\n---\n)(.*)", text, re.S)
    if not match:
        return
    frontmatter = re.sub(r"(?m)^disable-model-invocation:\s*true\s*\n?", "", match.group(2)).strip("\n")
    skill_md.write_text(f"{match.group(1)}{frontmatter}{match.group(3)}{match.group(4)}", encoding="utf-8")


def _antigravity_entry_matches(entry_path: str, shared_dir: Path, home_dir: Path) -> bool:
    expanded = Path(entry_path.replace("~", str(home_dir), 1)) if entry_path.startswith("~") else Path(entry_path)
    return expanded.resolve() == shared_dir.resolve()


def sync_antigravity_config(home_dir: Path, declared_order: list[str]) -> list[str]:
    cfg_path = home_dir / ".gemini" / "config" / "skills.json"
    if not cfg_path.exists():
        return []
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    entries = data.get("entries")
    if not isinstance(entries, list):
        return []
    shared_dir = home_dir / ".agents" / "skills"
    updated = False
    for entry in entries:
        if (
            isinstance(entry, dict)
            and isinstance(entry.get("path"), str)
            and _antigravity_entry_matches(entry["path"], shared_dir, home_dir)
            and isinstance(entry.get("include_only"), list)
        ):
            if entry["include_only"] != declared_order:
                entry["include_only"] = list(declared_order)
                updated = True
    if updated:
        cfg_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return [f"Updated Antigravity include_only ({len(declared_order)} skills): {cfg_path}"]
    return [f"OK Antigravity config: {cfg_path}"]


def check_antigravity_config(home_dir: Path, declared_names: set[str]) -> tuple[bool, str | None]:
    cfg_path = home_dir / ".gemini" / "config" / "skills.json"
    if not cfg_path.exists():
        return True, None
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        shared_dir = home_dir / ".agents" / "skills"
        matching = [
            e
            for e in data.get("entries", [])
            if isinstance(e, dict)
            and isinstance(e.get("path"), str)
            and _antigravity_entry_matches(e["path"], shared_dir, home_dir)
            and isinstance(e.get("include_only"), list)
        ]
        if not matching:
            return True, f"OK: Antigravity config (no include_only restriction)"
        include_set = set(matching[0]["include_only"])
        missing = sorted(declared_names - include_set)
        extra = sorted(include_set - declared_names)
        if missing or extra:
            parts = []
            if missing:
                parts.append(f"missing={missing}")
            if extra:
                parts.append(f"extra={extra}")
            return False, f"FAIL: Antigravity include_only drift ({', '.join(parts)})"
        return True, f"OK: Antigravity config ({len(include_set)} skills)"
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return False, f"FAIL: Antigravity config unreadable ({type(exc).__name__})"


def doctor(
    manifest_path: Path = DEFAULT_MANIFEST,
    agents_md_path: Path = DEFAULT_AGENTS_MD,
    home_dir: Path | None = None,
) -> tuple[bool, list[str]]:
    home = home_dir or Path.home()
    report: list[str] = []
    ok = True

    if not manifest_path.exists():
        return False, [f"FAIL: manifest not found: {manifest_path}"]

    data = load_manifest(manifest_path)
    errors = validate_manifest(data)
    if errors:
        ok = False
        report.extend(f"FAIL: {err}" for err in errors)
    else:
        report.append(
            f"OK: manifest valid ({len(data['skills'])}/{data['max_skills']} skills)"
        )

    expected_agents = agents_md_path.resolve()
    if not expected_agents.exists():
        ok = False
        report.append(f"FAIL: AGENTS.md missing: {expected_agents}")
    else:
        for link_path, _ in resolve_symlink_targets(home, expected_agents):
            if not link_path.is_symlink():
                ok = False
                report.append(f"FAIL: not a symlink: {link_path}")
            elif link_path.resolve() != expected_agents:
                ok = False
                report.append(
                    f"FAIL: symlink target mismatch: {link_path} -> {link_path.resolve()}"
                )
            else:
                report.append(f"OK: symlink {link_path}")

    skills_dir = home / ".agents" / "skills"
    declared_names: set[str] = set()
    for entry in data.get("skills", []):
        name = entry.get("name")
        if not isinstance(name, str):
            continue
        declared_names.add(name)
        skill_md = skills_dir / name / "SKILL.md"
        if not skill_md.exists():
            ok = False
            report.append(f"FAIL: missing SKILL.md for {name} ({skill_md})")
        elif entry.get("source") == "github" and str(entry.get("revision", "")).startswith("<"):
            ok = False
            report.append(f"FAIL: unpinned placeholder revision for {name}")
        elif entry.get("allow_model_invocation") and _has_disable_model_invocation(skill_md):
            ok = False
            report.append(f"FAIL: {name} still has disable-model-invocation: true")
        else:
            report.append(f"OK: skill {name}")

    ag_ok, ag_msg = check_antigravity_config(home, declared_names)
    if ag_msg:
        report.append(ag_msg)
    if not ag_ok:
        ok = False

    if skills_dir.exists():
        for child in sorted(skills_dir.iterdir()):
            if child.is_dir() and not child.name.startswith(".") and child.name not in declared_names:
                report.append(f"WARN: untracked directory in {skills_dir}: {child.name}")

    return ok, report


def _copy_skill_tree(src_dir: Path, dst_dir: Path, *, repo_root: Path | None = None) -> None:
    if not src_dir.exists() or not (src_dir / "SKILL.md").exists():
        raise FileNotFoundError(f"SKILL.md not found in {src_dir}")
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    shutil.copytree(
        src_dir,
        dst_dir,
        ignore=shutil.ignore_patterns(".git", ".github", "__pycache__", ".DS_Store"),
    )
    if repo_root and repo_root.resolve() != src_dir.resolve():
        existing_lower = {p.name.lower() for p in dst_dir.iterdir()}
        for candidate in repo_root.iterdir():
            if candidate.is_file() and candidate.name.upper().startswith(("LICENSE", "NOTICE")):
                if candidate.name.lower() not in existing_lower:
                    shutil.copy2(candidate, dst_dir / candidate.name)


def sync(
    manifest_path: Path = DEFAULT_MANIFEST,
    agents_md_path: Path = DEFAULT_AGENTS_MD,
    home_dir: Path | None = None,
    *,
    link: bool = False,
    clean: bool = False,
    run_cmd: RunCmd = default_run_cmd,
) -> list[str]:
    home = home_dir or Path.home()
    data = load_manifest(manifest_path)
    errors = validate_manifest(data)
    if errors:
        raise ValueError("Invalid manifest:\n" + "\n".join(errors))

    messages: list[str] = []
    if link:
        messages.extend(ensure_symlinks(home, agents_md_path))

    skills_dir = home / ".agents" / "skills"
    skills_dir.mkdir(parents=True, exist_ok=True)

    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    declared_order: list[str] = []
    declared_names: set[str] = set()

    for entry in data["skills"]:
        name = entry["name"]
        declared_order.append(name)
        declared_names.add(name)
        if entry["source"] == "local":
            messages.append(f"SKIP local skill (managed manually): {name}")
            continue
        rev = entry["revision"]
        if rev.startswith("<") or rev.upper() == "TBD":
            raise ValueError(
                f"Skill {name!r} has placeholder revision {rev!r}. "
                "Pin a real commit SHA before running sync."
            )
        grouped[(entry["repository"], rev)].append(entry)

    for (repo, rev), entries in grouped.items():
        repo_url = repo if repo.startswith("https://") else f"https://github.com/{repo}.git"
        tmp = Path(tempfile.mkdtemp(prefix="i484_deck_sync_"))
        try:
            clone_dir = tmp / "repo"
            paths = [e["path"].strip("/") for e in entries]
            use_sparse = all(p not in {"", "."} for p in paths)

            clone_args = [
                "git",
                "-c",
                "gc.auto=0",
                "clone",
                "--filter=blob:none",
                "--no-checkout",
                repo_url,
                str(clone_dir),
            ]
            run_cmd(clone_args)
            if use_sparse:
                run_cmd(["git", "sparse-checkout", "init", "--cone"], cwd=clone_dir)
                run_cmd(["git", "sparse-checkout", "set", *paths], cwd=clone_dir)
            run_cmd(["git", "checkout", rev], cwd=clone_dir)

            for entry in entries:
                rel_path = entry["path"].strip("/")
                src_dir = clone_dir if rel_path in {"", "."} else clone_dir / rel_path
                dst_dir = skills_dir / entry["name"]
                _copy_skill_tree(src_dir, dst_dir, repo_root=clone_dir)
                if entry.get("allow_model_invocation"):
                    _strip_disable_model_invocation(dst_dir / "SKILL.md")
                messages.append(f"Synced: {entry['name']} ({repo}@{rev[:7]})")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    if clean:
        for child in sorted(skills_dir.iterdir()):
            if child.is_dir() and not child.name.startswith(".") and child.name not in declared_names:
                shutil.rmtree(child)
                messages.append(f"Cleaned untracked skill: {child.name}")

    messages.extend(sync_antigravity_config(home, declared_order))
    return messages


def check_updates(
    manifest_path: Path = DEFAULT_MANIFEST,
    *,
    run_cmd: RunCmd = default_run_cmd,
) -> list[dict[str, str]]:
    data = load_manifest(manifest_path)
    errors = validate_manifest(data)
    if errors:
        raise ValueError("Invalid manifest:\n" + "\n".join(errors))

    latest_by_repo: dict[str, str] = {}
    results: list[dict[str, str]] = []

    for entry in data["skills"]:
        if entry["source"] != "github":
            continue
        repo = entry["repository"]
        if repo not in latest_by_repo:
            repo_url = repo if repo.startswith("https://") else f"https://github.com/{repo}.git"
            try:
                proc = run_cmd(["git", "ls-remote", repo_url, "HEAD"])
                latest_sha = proc.stdout.strip().split()[0] if proc.stdout.strip() else ""
                latest_by_repo[repo] = latest_sha
            except subprocess.CalledProcessError as exc:
                latest_by_repo[repo] = f"ERROR: {exc.stderr.strip() or exc}"

        latest = latest_by_repo[repo]
        pinned = entry["revision"]
        if latest.startswith("ERROR:"):
            status = "error"
        elif latest == pinned:
            status = "up-to-date"
        else:
            status = "update-available"

        results.append(
            {
                "name": entry["name"],
                "repository": repo,
                "pinned": pinned[:7],
                "latest": latest[:7] if status != "error" else latest,
                "status": status,
            }
        )

    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage the i484-deck shared agent environment.")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--agents-md", type=Path, default=DEFAULT_AGENTS_MD)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Verify symlinks, manifest schema, and installed skills.")

    sync_p = sub.add_parser("sync", help="Install/update pinned GitHub skills cleanly.")
    sync_p.add_argument("--link", action="store_true", help="Also create/verify AGENTS.md symlinks.")
    sync_p.add_argument(
        "--clean",
        action="store_true",
        help="Remove directories in ~/.agents/skills not listed in skills.json.",
    )

    sub.add_parser("check-updates", help="Read-only check for newer upstream commits.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "doctor":
        ok, lines = doctor(args.manifest, args.agents_md)
        for line in lines:
            print(line)
        return 0 if ok else 1

    if args.command == "sync":
        lines = sync(args.manifest, args.agents_md, link=args.link, clean=args.clean)
        for line in lines:
            print(line)
        return 0

    if args.command == "check-updates":
        rows = check_updates(args.manifest)
        for row in rows:
            print(
                f"{row['status']:16}  {row['name']:24}  "
                f"{row['pinned']} -> {row['latest']}  ({row['repository']})"
            )
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
