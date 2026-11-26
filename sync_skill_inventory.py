"""Guarded Git synchronization for the scheduled shared-skill updater."""
import subprocess

EXPECTED_REMOTES = {
    'https://github.com/ishibashi-c/i484-deck',
    'https://github.com/ishibashi-c/i484-deck.git',
    'git@github.com:ishibashi-c/i484-deck.git',
    'git@github.com:ishibashi-c/i484-deck',
}


def command(root, *args):
    result = subprocess.run(['git', *args], cwd=root, text=True, capture_output=True, timeout=180)
    if result.returncode:
        raise RuntimeError('Git synchronization failed: ' + ' '.join(args[:2]))
    return result.stdout.strip()


def porcelain_status(root):
    result = subprocess.run(
        ['git', 'status', '--porcelain', '--untracked-files=all'],
        cwd=root,
        text=True,
        capture_output=True,
        timeout=180,
    )
    if result.returncode:
        raise RuntimeError('Git synchronization failed: status --porcelain')
    return result.stdout.splitlines()


def check_remote(root):
    fetch_url = command(root, 'remote', 'get-url', 'origin')
    push_urls = command(root, 'remote', 'get-url', '--push', '--all', 'origin').splitlines()
    if fetch_url not in EXPECTED_REMOTES or len(push_urls) != 1 or push_urls[0] not in EXPECTED_REMOTES:
        raise RuntimeError('unexpected GitHub remote; synchronization stopped')


def preflight(root):
    check_remote(root)
    if command(root, 'branch', '--show-current') != 'main':
        raise RuntimeError('not on main; synchronization stopped')
    if command(root, 'rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{upstream}') != 'origin/main':
        raise RuntimeError('unexpected upstream; synchronization stopped')
    if porcelain_status(root):
        raise RuntimeError('repository has existing changes; synchronization stopped')
    head = command(root, 'rev-parse', 'HEAD')
    remote = command(root, 'ls-remote', '--heads', 'origin', 'refs/heads/main').split()
    if len(remote) != 2 or remote[0] != head or remote[1] != 'refs/heads/main':
        raise RuntimeError('local and remote main differ; synchronization stopped')
    return head


def publish(root, original_head):
    if command(root, 'rev-parse', 'HEAD') != original_head:
        raise RuntimeError('HEAD changed during update; synchronization stopped')
    check_remote(root)
    if command(root, 'branch', '--show-current') != 'main':
        raise RuntimeError('Git destination changed during update')
    if command(root, 'diff', '--cached', '--name-only'):
        raise RuntimeError('index changed during update; synchronization stopped')
    status = porcelain_status(root)
    if status != [' M skills.json']:
        raise RuntimeError('unexpected repository changes; synchronization stopped')
    command(root, 'diff', '--check', '--', 'skills.json')
    command(root, 'add', '--', 'skills.json')
    if command(root, 'diff', '--cached', '--name-only') != 'skills.json':
        raise RuntimeError('unexpected staged files; synchronization stopped')
    command(root, 'commit', '-m', 'Update shared skill revisions')
    if command(root, 'rev-parse', 'HEAD^') != original_head or command(root, 'diff-tree', '--no-commit-id', '--name-only', '-r', 'HEAD') != 'skills.json':
        raise RuntimeError('commit contains unexpected changes; push stopped')
    if porcelain_status(root):
        raise RuntimeError('repository changed during commit; push stopped')
    command(root, 'push', 'origin', 'HEAD:refs/heads/main')
