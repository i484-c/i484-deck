from pathlib import Path
import json
import re

home = Path.home()
root = Path(__file__).resolve().parent
source = root / 'AGENTS.md'
paths = [home / '.agents/AGENTS.md', home / '.codex/AGENTS.md', home / '.gemini/AGENTS.md', home / '.dsh/AGENTS.md']
errors = []

for path in paths:
    ok = path.is_file() and path.resolve() == source
    print(('OK' if ok else 'FAIL') + ' instruction link: ' + str(path))
    if not ok:
        errors.append(str(path))

try:
    inventory = json.loads((root / 'skills.json').read_text())
    items = inventory['skills']
    skills = [item['name'] for item in items]
    if (
        inventory['version'] != 1
        or not skills
        or len(skills) != len(set(skills))
        or any(not isinstance(name, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) for name in skills)
        or any(item.get('update_policy', 'auto') not in ('auto', 'notify', 'local') for item in items)
    ):
        raise ValueError('invalid inventory')
except (OSError, ValueError, KeyError, TypeError) as error:
    print('FAIL skill inventory: ' + str(error))
    raise SystemExit(1)

for name in skills:
    ok = (home / '.agents/skills' / name / 'SKILL.md').is_file()
    print(('OK' if ok else 'FAIL') + ' skill file: ' + name)
    if not ok:
        errors.append(name)

shared = home / '.agents/skills'
if shared.is_dir():
    unlisted = sorted(p.name for p in shared.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file() and p.name not in skills)
    if unlisted:
        print('FAIL unlisted shared skills: ' + ', '.join(unlisted))
        errors.extend(unlisted)

try:
    data = json.loads((home / '.gemini/config/skills.json').read_text())
    entries = [e for e in data['entries'] if Path(e['path']).expanduser() == shared]
    if len(entries) != 1 or not isinstance(entries[0].get('include_only'), list):
        raise ValueError('expected one shared skill entry with include_only')
    missing = set(skills) - set(entries[0]['include_only'])
    print(('FAIL' if missing else 'OK') + ' Antigravity skill configuration' + (': ' + ', '.join(sorted(missing)) if missing else ''))
    errors.extend(sorted(missing))
except (OSError, ValueError, KeyError, TypeError) as error:
    print('FAIL Antigravity skill configuration: ' + type(error).__name__)
    errors.append('Antigravity')
print('Configuration only; runtime loading and execution are not verified.')
raise SystemExit(bool(errors))
