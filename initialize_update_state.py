#!/usr/bin/env python3
"""Initialize the updater baseline only after explicit review of restored files."""
import hashlib
import json
import os
import sys

import auto_update_skills as updater


def main():
    if sys.argv[1:] != ['--confirm-reviewed']:
        raise SystemExit('Review all restored skills and their licenses first, then pass --confirm-reviewed.')
    inventory_bytes = updater.INVENTORY.read_bytes()
    inventory = json.loads(inventory_bytes)
    items = inventory['skills']
    names = [item['name'] for item in items]
    if inventory['version'] != 1 or not names or len(names) != len(set(names)):
        raise ValueError('invalid inventory')
    fingerprints = {}
    for item in items:
        updater.validate_item(item)
        local = updater.SKILLS / item['name']
        updater.validate_skill(local, item['name'])
        fingerprints[item['name']] = updater.snapshot(local)
    state = {'inventory_hash': hashlib.sha256(inventory_bytes).hexdigest(), 'fingerprints': fingerprints}
    updater.STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    # O_EXCL prevents replacing an existing trusted baseline, including on races.
    fd = os.open(updater.STATE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as stream:
        json.dump(state, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print('Baseline created:', updater.STATE)


if __name__ == '__main__':
    main()
