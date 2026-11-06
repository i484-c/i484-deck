from pathlib import Path
import json

home = Path.home()
source = Path(__file__).resolve().parent / 'AGENTS.md'
paths = [home / '.agents/AGENTS.md', home / '.codex/AGENTS.md', home / '.gemini/AGENTS.md', home / '.dsh/AGENTS.md']
skills = ['animate', 'animation-vocabulary', 'design-taste-frontend', 'grilling', 'review-animations', 'stack-diagram', 'ultracite', 'yomiyasu']
errors = []
for path in paths:
    ok = path.is_file() and path.resolve() == source
    print(('OK' if ok else 'FAIL') + ' instruction link: ' + str(path))
    if not ok: errors.append(str(path))
for name in skills:
    ok = (home / '.agents/skills' / name / 'SKILL.md').is_file()
    print(('OK' if ok else 'FAIL') + ' skill file: ' + name)
    if not ok: errors.append(name)
try:
    data = json.loads((home / '.gemini/config/skills.json').read_text())
    entry = next(e for e in data['entries'] if Path(e['path']).expanduser() == home / '.agents/skills')
    missing = set(skills) - set(entry.get('include_only', []))
    print(('FAIL' if missing else 'OK') + ' Antigravity skill configuration')
    if missing: errors.extend(sorted(missing))
except (OSError, ValueError, KeyError, StopIteration) as error:
    print('FAIL Antigravity skill configuration: ' + type(error).__name__)
    errors.append('Antigravity')
print('Configuration only; runtime loading and execution are not verified.')
raise SystemExit(bool(errors))
