#!/usr/bin/env python3
"""Update registered shared skills from GitHub with conservative three-way merges."""
import datetime
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse

import sync_skill_inventory

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
SKILLS = HOME / '.agents/skills'
INVENTORY = ROOT / 'skills.json'
STATE_DIR = HOME / 'Library/Application Support/SharedSkillUpdates'
STATE = STATE_DIR / 'update-state.json'
REPORT = STATE_DIR / 'report.md'
BACKUPS = HOME / '.agents/skill-backups/automatic'
PERIOD = 3 * 24 * 60 * 60


def git(args, cwd=None, data=None):
    result = subprocess.run(['git', '-c', 'core.hooksPath=/dev/null', *args], cwd=cwd,
                            input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=180, check=False)
    if result.returncode:
        raise RuntimeError('git command failed: ' + ' '.join(args[:2]))
    return result.stdout


def snapshot(directory):
    if not directory.is_dir() or directory.is_symlink():
        raise ValueError('skill directory missing or symlinked')
    files = {}
    for path in sorted(directory.rglob('*')):
        if path.is_symlink():
            raise ValueError('symlinks require manual review')
        if path.is_file():
            relative = path.relative_to(directory).as_posix()
            if path.name == '.DS_Store' or '__pycache__' in path.parts or path.suffix == '.pyc':
                continue
            files[relative] = [hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_mode & 0o777]
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def validate_item(item):
    name = item['name']
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
        raise ValueError('invalid skill name')
    if 'hub' in item and (not isinstance(item['hub'], str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', item['hub'])):
        raise ValueError('invalid hub')
    policy = item.get('update_policy', 'auto')
    if policy not in ('auto', 'notify', 'local'):
        raise ValueError('invalid update_policy')
    if policy == 'local':
        return
    path = item['path']
    source = urllib.parse.urlparse(item['repository'])
    if source.scheme != 'https' or source.netloc != 'github.com' or len(source.path.strip('/').split('/')) != 2 or source.query or source.fragment:
        raise ValueError('unsupported source')
    if PurePosixPath(path).is_absolute() or '..' in PurePosixPath(path).parts:
        raise ValueError('invalid skill path')
    if not re.fullmatch(r'[0-9a-f]{40}', item.get('installed_revision') or ''):
        raise ValueError('installed revision unknown')


def archive_skill(repo, rev, skill_path, destination):
    raw = git(['archive', rev, '--', skill_path], cwd=repo)
    prefix = PurePosixPath(skill_path)
    destination.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
        for member in archive:
            parts = PurePosixPath(member.name)
            if parts.is_absolute() or '..' in parts.parts:
                raise ValueError('unsafe archive path')
            if member.isdir() and prefix.is_relative_to(parts):
                continue
            if not parts.is_relative_to(prefix):
                raise ValueError('unsafe archive path')
            rel = parts.relative_to(prefix)
            if str(rel) == '.':
                continue
            target = destination.joinpath(*rel.parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError('invalid archive member')
                target.write_bytes(stream.read())
                target.chmod(0o755 if member.mode & 0o111 else 0o644)
            else:
                raise ValueError('upstream symlink or unsupported file')
    if not (destination / 'SKILL.md').is_file():
        raise ValueError('upstream SKILL.md missing')


def files(directory):
    return {p.relative_to(directory).as_posix(): p for p in directory.rglob('*') if p.is_file()}


def merge_skill(base, local, latest, result):
    before, current, after = files(base), files(local), files(latest)
    result.mkdir()
    for name in sorted(before.keys() | current.keys() | after.keys()):
        b = before[name].read_bytes() if name in before else None
        c = current[name].read_bytes() if name in current else None
        a = after[name].read_bytes() if name in after else None
        if c == b:
            chosen, source = a, after.get(name)
        elif a == b or c == a:
            chosen, source = c, current.get(name)
        elif b is None or c is None or a is None or b'\x00' in b or b'\x00' in c or b'\x00' in a:
            raise ValueError('conflicting local change: ' + name)
        else:
            with tempfile.TemporaryDirectory() as temp:
                paths = [Path(temp) / n for n in ('local', 'base', 'latest')]
                for p, content in zip(paths, (c, b, a)):
                    p.write_bytes(content)
                merged = subprocess.run(['git', 'merge-file', '-p', *map(str, paths)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
                if merged.returncode:
                    raise ValueError('merge conflict: ' + name)
                chosen, source = merged.stdout, current[name]
        if chosen is not None:
            target = result / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(chosen)
            target.chmod(source.stat().st_mode & 0o777 if source else 0o644)


def validate_skill(directory, name):
    text = (directory / 'SKILL.md').read_text()
    if not text.startswith('---\n') or '\n---\n' not in text[4:]:
        raise ValueError('invalid SKILL.md frontmatter')
    front = text[4:].split('\n---\n', 1)[0]
    if not re.search(r'^name:\s*["\']?' + re.escape(name) + r'["\']?\s*$', front, re.M) or not re.search(r'^description:\s*\S+', front, re.M):
        raise ValueError('invalid skill name or description')


def save_json(path, data):
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    os.replace(temporary, path)


def cleanup_backups(name):
    directory = BACKUPS / name
    if not directory.is_dir() or directory.is_symlink():
        return
    backups = sorted((p for p in directory.iterdir() if p.is_dir() and not p.is_symlink() and re.fullmatch(r'20\d{6}T\d{6}\.\d{6}', p.name)), reverse=True)
    for old in backups[2:]:
        shutil.rmtree(old)


def summarize_changes(repo, old, head, skill_path):
    raw = git(['diff', '--name-status', old, head, '--', skill_path], cwd=repo).decode('utf-8', errors='replace')
    prefix = skill_path.rstrip('/') + '/'
    results = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        parts = line.split('\t')
        status = parts[0]
        paths = [p[len(prefix):] if p.startswith(prefix) else p for p in parts[1:]]
        results.append(status + ' ' + ' -> '.join(paths))
    return results


def notify():
    try:
        subprocess.run(['/usr/bin/osascript', '-e', 'display notification "Open the report for updated skills or issues." with title "Shared Skill Updates"'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        pass


def run(force=False, apply_notify=False):
    STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (STATE_DIR / 'update.lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Another update is already running')
            return 1
        state = json.loads(STATE.read_text()) if STATE.exists() else {}
        now = datetime.datetime.now(datetime.timezone.utc)
        last = state.get('last_success')
        attempt = state.get('last_attempt')
        if not force and last and (now - datetime.datetime.fromisoformat(last)).total_seconds() < PERIOD:
            print('Not due yet')
            return 0
        if not force and attempt and (now - datetime.datetime.fromisoformat(attempt)).total_seconds() < 6 * 60 * 60:
            print('Retry not due yet')
            return 0
        try:
            sync_head = sync_skill_inventory.preflight(ROOT)
            inventory_bytes = INVENTORY.read_bytes()
            inventory_hash = hashlib.sha256(inventory_bytes).hexdigest()
            if state.get('inventory_hash') != inventory_hash:
                raise RuntimeError('inventory changed since trusted baseline; manual review required')
        except Exception:
            if STATE.exists():
                state['last_attempt'] = now.isoformat()
                save_json(STATE, state)
            raise
        inventory = json.loads(inventory_bytes)
        lines = ['# Shared skill update report', '', 'Checked: ' + now.astimezone().isoformat(timespec='seconds'), '', '| Skill | Result |', '| --- | --- |']
        changed = False
        failed = False
        notified = False
        change_summaries = []
        with tempfile.TemporaryDirectory(prefix='shared-skills-') as temporary:
            work = Path(temporary)
            clones = {}
            remote_heads = {}
            for item in inventory['skills']:
                name = item['name']
                try:
                    validate_item(item)
                    local = SKILLS / name
                    if item.get('update_policy', 'auto') == 'local':
                        validate_skill(local, name)
                        lines.append('| ' + name + ' | Local skill (managed locally) |')
                        continue
                    if snapshot(local) != state.get('fingerprints', {}).get(name):
                        raise ValueError('local files changed since trusted baseline')
                    source = item['repository']
                    if source not in remote_heads:
                        ls_lines = git(['ls-remote', source, 'HEAD']).decode().strip().splitlines()
                        if not ls_lines:
                            raise RuntimeError('remote HEAD not found')
                        remote_heads[source] = ls_lines[0].split()[0]
                    head = remote_heads[source]
                    old = item['installed_revision']
                    if head == old:
                        status = 'Up to date'
                    else:
                        if source not in clones:
                            checkout = work / ('repo-' + str(len(clones)))
                            git(['clone', '--quiet', '--no-checkout', '--filter=blob:none', '--depth=1', source, str(checkout)])
                            clones[source] = checkout
                        checkout = clones[source]
                        head = git(['rev-parse', 'HEAD'], cwd=checkout).decode().strip()
                        if head == old:
                            status = 'Up to date'
                        else:
                            git(['fetch', '--quiet', '--depth=1', 'origin', old], cwd=checkout)
                            old_tree = git(['rev-parse', old + ':' + item['path']], cwd=checkout).decode().strip()
                            new_tree = git(['rev-parse', head + ':' + item['path']], cwd=checkout).decode().strip()
                            if old_tree == new_tree:
                                status = 'Up to date (skill unchanged)'
                            else:
                                diff_lines = summarize_changes(checkout, old, head, item['path'])
                                compare_url = source + '/compare/' + old[:8] + '...' + head[:8]
                                policy = item.get('update_policy', 'auto')
                                if policy == 'notify' and not apply_notify:
                                    notified = True
                                    status = 'Update available (' + old[:8] + ' -> ' + head[:8] + '; notify only)'
                                    change_summaries.append((name, 'notify', old[:8], head[:8], compare_url, diff_lines))
                                else:
                                    temp = work / ('skill-' + name)
                                    temp.mkdir()
                                    archive_skill(checkout, old, item['path'], temp / 'base')
                                    archive_skill(checkout, head, item['path'], temp / 'latest')
                                    merge_skill(temp / 'base', local, temp / 'latest', temp / 'merged')
                                    validate_skill(temp / 'merged', name)
                                    if snapshot(local) != state['fingerprints'][name] or hashlib.sha256(INVENTORY.read_bytes()).hexdigest() != inventory_hash:
                                        raise ValueError('files changed during update')
                                    backup_dir = BACKUPS / name
                                    backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
                                    backup = backup_dir / now.strftime('%Y%m%dT%H%M%S.%f')
                                    staged = SKILLS / ('.' + name + '.update-' + str(os.getpid()))
                                    if backup.exists() or staged.exists():
                                        raise ValueError('staging path exists')
                                    shutil.copytree(temp / 'merged', staged)
                                    prior_inventory = INVENTORY.read_bytes()
                                    prior_state = json.loads(json.dumps(state))
                                    try:
                                        os.rename(local, backup)
                                        os.rename(staged, local)
                                        item['installed_revision'] = head
                                        state['fingerprints'][name] = snapshot(local)
                                        save_json(INVENTORY, inventory)
                                        inventory_hash = hashlib.sha256(INVENTORY.read_bytes()).hexdigest()
                                        state['inventory_hash'] = inventory_hash
                                        save_json(STATE, state)
                                    except BaseException:
                                        item['installed_revision'] = old
                                        state = prior_state
                                        if backup.exists():
                                            if local.exists():
                                                shutil.rmtree(local)
                                            os.rename(backup, local)
                                        if staged.exists():
                                            shutil.rmtree(staged)
                                        if INVENTORY.read_bytes() != prior_inventory:
                                            temporary_inventory = INVENTORY.with_name(INVENTORY.name + '.rollback')
                                            temporary_inventory.write_bytes(prior_inventory)
                                            os.replace(temporary_inventory, INVENTORY)
                                        save_json(STATE, state)
                                        raise
                                    cleanup_backups(name)
                                    changed = True
                                    status = 'Updated ' + old[:8] + ' -> ' + head[:8]
                                    change_summaries.append((name, 'updated', old[:8], head[:8], compare_url, diff_lines))
                    lines.append('| ' + name + ' | ' + status + ' |')
                except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError, tarfile.TarError) as error:
                    failed = True
                    lines.append('| ' + str(name) + ' | Not updated: ' + str(error).replace('|', '/') + ' |')
        if changed:
            try:
                result = subprocess.run([sys.executable, str(ROOT / 'check_environment.py')], cwd=ROOT, capture_output=True, text=True, timeout=60)
                if result.returncode:
                    raise RuntimeError('environment validation failed; see check_environment.py')
                sync_skill_inventory.publish(ROOT, sync_head)
                if failed:
                    lines.extend(['', 'GitHub: committed and pushed updated skills.json for succeeded skills (one or more other skills failed).'])
                else:
                    lines.extend(['', 'GitHub: committed and pushed the updated skills.json.'])
            except (RuntimeError, OSError, subprocess.SubprocessError) as error:
                failed = True
                lines.extend(['', 'GitHub synchronization failed: ' + str(error), 'Review the repository and report before resuming.'])
        state['last_attempt'] = now.isoformat()
        save_json(STATE, state)
        if change_summaries:
            lines.extend(['', '## Change details'])
            for name, kind, old8, head8, compare_url, diff_lines in change_summaries:
                lines.extend(['', '### ' + name + ' (' + kind + ': ' + old8 + ' -> ' + head8 + ')', '', 'Compare: ' + compare_url, ''])
                for diff_line in diff_lines[:20]:
                    lines.append('- ' + diff_line)
                if len(diff_lines) > 20:
                    lines.append('- ... (+' + str(len(diff_lines) - 20) + ' more)')
        lines += ['', 'Local changes or merge conflicts require manual review. Automatic backups are limited to two per skill.', '']
        REPORT.write_text('\n'.join(lines))
        if not failed:
            state['last_success'] = now.isoformat()
            save_json(STATE, state)
        if changed or failed or notified:
            notify()
        print('\n'.join(lines))
        return 1 if failed else 0


if __name__ == '__main__':
    try:
        sys.exit(run(force='--force' in sys.argv, apply_notify='--apply-notify' in sys.argv))
    except Exception as error:
        STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        REPORT.write_text('# Shared skill update report\n\nFailed: ' + str(error) + '\n')
        notify()
        print('Update failed:', error, file=sys.stderr)
        sys.exit(1)
