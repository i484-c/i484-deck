import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sync_skill_inventory as sync


class SynchronizationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.remote = self.root / 'remote.git'
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.git(self.root, 'init', '--bare', '-q', str(self.remote))
        self.git(self.repo, 'init', '-q', '-b', 'main')
        self.git(self.repo, 'config', 'user.name', 'Test')
        self.git(self.repo, 'config', 'user.email', 'test@example.invalid')
        (self.repo / 'skills.json').write_text('{"version": 1}\n')
        self.git(self.repo, 'add', 'skills.json')
        self.git(self.repo, 'commit', '-qm', 'initial')
        self.git(self.repo, 'remote', 'add', 'origin', str(self.remote))
        self.git(self.repo, 'push', '-qu', 'origin', 'main')
        self.old_remotes = sync.EXPECTED_REMOTES
        sync.EXPECTED_REMOTES = {str(self.remote)}
        self.addCleanup(setattr, sync, 'EXPECTED_REMOTES', self.old_remotes)

    def git(self, cwd, *args):
        return subprocess.check_output(['git', *args], cwd=cwd, text=True, stderr=subprocess.PIPE).strip()

    def test_publish_and_remote_content(self):
        head = sync.preflight(self.repo)
        (self.repo / 'skills.json').write_text('{"version": 2}\n')
        sync.publish(self.repo, head)
        self.assertEqual(self.git(self.remote, 'show', 'main:skills.json'), '{"version": 2}')
        self.assertEqual(self.git(self.repo, 'status', '--porcelain'), '')

    def test_dirty_and_concurrent_changes_stop(self):
        (self.repo / 'other').write_text('user work')
        with self.assertRaisesRegex(RuntimeError, 'existing changes'):
            sync.preflight(self.repo)
        (self.repo / 'other').unlink()
        head = sync.preflight(self.repo)
        (self.repo / 'skills.json').write_text('{}')
        (self.repo / 'other').write_text('user work')
        with self.assertRaisesRegex(RuntimeError, 'unexpected repository changes'):
            sync.publish(self.repo, head)
        self.assertEqual((self.repo / 'other').read_text(), 'user work')
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), head)

    def test_staged_skills_json_is_rejected(self):
        head = sync.preflight(self.repo)
        (self.repo / 'skills.json').write_text('{"version": 2}\n')
        self.git(self.repo, 'add', 'skills.json')
        with self.assertRaisesRegex(RuntimeError, 'index changed'):
            sync.publish(self.repo, head)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), head)

    def test_unexpected_push_destination_stops(self):
        self.git(self.repo, 'remote', 'set-url', '--push', 'origin', str(self.root / 'other.git'))
        with self.assertRaisesRegex(RuntimeError, 'unexpected GitHub remote'):
            sync.preflight(self.repo)

    def test_remote_divergence_stops(self):
        self.git(self.repo, 'commit', '--allow-empty', '-qm', 'local only')
        with self.assertRaisesRegex(RuntimeError, 'differ'):
            sync.preflight(self.repo)


if __name__ == '__main__':
    unittest.main()
