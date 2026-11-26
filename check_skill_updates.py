#!/usr/bin/env python3
"""Check upstream skill trees without changing installed skills."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
INVENTORY = ROOT / 'skills.json'
STATE_DIR = Path.home() / 'Library/Application Support/SharedSkillUpdates'
STATE = STATE_DIR / 'state.json'
REPORT = STATE_DIR / 'check-report.md'


def fingerprint(repository, path, revision=None):
    parsed = urllib.parse.urlparse(repository)
    if parsed.scheme != 'https' or parsed.netloc != 'github.com' or len(parsed.path.strip('/').split('/')) != 2:
        raise ValueError('unsupported repository URL')
    if path.startswith('/') or '..' in Path(path).parts:
        raise ValueError('invalid skill path')
    url = 'https://api.github.com/repos/' + parsed.path.strip('/') + '/contents/' + urllib.parse.quote(path, safe='/')
    if revision:
        url += '?ref=' + urllib.parse.quote(revision, safe='')
    request = urllib.request.Request(url, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'shared-skill-update-checker'})
    with urllib.request.urlopen(request, timeout=25) as response:
        items = json.load(response)
    if not isinstance(items, list):
        raise ValueError('upstream path is not a directory')
    entries = sorted((item['name'], item['type'], item['sha']) for item in items)
    if not any(name == 'SKILL.md' and kind == 'file' for name, kind, _ in entries):
        raise ValueError('SKILL.md missing upstream')
    encoded = json.dumps(entries, ensure_ascii=True, separators=(',', ':')).encode()
    return hashlib.sha256(encoded).hexdigest()


def main():
    items = json.loads(INVENTORY.read_text())['skills']
    STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        state = json.loads(STATE.read_text())
    except FileNotFoundError:
        state = {}
    new_state = dict(state)
    lines = ['# Shared skill update check', '', 'Checked: ' + datetime.datetime.now().astimezone().isoformat(timespec='seconds'), '', '| Skill | Result |', '| --- | --- |']
    issues = []
    failed = False
    for item in items:
        name = item['name']
        if item.get('update_policy', 'auto') == 'local':
            lines.append('| ' + name + ' | Local skill (no upstream) |')
            continue
        try:
            remote = fingerprint(item['repository'], item['path'])
            installed = item.get('installed_revision')
            previous = state.get(name, {})
            identity = item['repository'] + '/' + item['path']
            previous_sha = previous.get('fingerprint') if previous.get('identity') == identity else None
            if installed:
                base = fingerprint(item['repository'], item['path'], installed)
                status = 'Upstream differs from recorded revision' if remote != base else 'Upstream matches recorded revision'
                if remote != base:
                    issues.append(name)
            else:
                status = 'Installed revision unknown; compare manually'
                if previous_sha and previous_sha != remote:
                    status += '; upstream changed since first check'
                    issues.append(name)
            new_state[name] = {'identity': identity, 'fingerprint': previous_sha or remote}
        except (OSError, ValueError, KeyError, TypeError, urllib.error.URLError) as error:
            status = 'Check failed: ' + type(error).__name__
            failed = True
        lines.append('| ' + name + ' | ' + status + ' |')
    lines.extend(['', 'This check compares upstream directory content identifiers. It does not compare local modifications or install updates.', 'Installed revision unknown means the first check cannot establish whether an update is available.', ''])
    temporary = STATE.with_suffix('.tmp')
    temporary.write_text(json.dumps(new_state, indent=2) + '\n')
    os.replace(temporary, STATE)
    temporary_report = REPORT.with_suffix('.tmp')
    temporary_report.write_text('\n'.join(lines))
    os.replace(temporary_report, REPORT)
    print('\n'.join(lines))
    if issues or failed:
        body = 'Open the report for upstream changes or failed checks.'
        try:
            subprocess.run(['/usr/bin/osascript', '-e', 'display notification "' + body + '" with title "Shared Skill Updates"'], timeout=10, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.TimeoutExpired):
            pass
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
