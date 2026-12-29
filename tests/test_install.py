import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.install import digest, documents_at, guide_commit, install, install_environment, payload_at, resolve_home

SHA = 'a' * 40


def fixture():
    data = {'instructions/codex.md': f'<!-- agent-playbook guides-commit: {SHA} -->\n# Portable core\n'.encode()}
    data.update({f'guides/{g}.md': g.encode() for g in ('collaboration', 'engineering', 'model-selection', 'service-integration')})
    return data


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = (Path(self.temp.name) / '使用者 space' / '.codex').resolve()
        self.data = fixture()

    def apply(self, expected='missing'):
        return install(self.home, SHA, self.data, apply=True, expected=expected)

    def test_repository_core_is_copyable_and_guides_match_pin(self):
        repo = Path(__file__).resolve().parents[1]
        core = (repo / 'instructions/codex.md').read_bytes()
        pinned = guide_commit(core)
        self.assertNotIn(b'{{PLAYBOOK_', core)
        self.assertIn(('https://raw.githubusercontent.com/momonong/agent-playbook/' + pinned + '/').encode(), core)
        committed = documents_at(repo, pinned)
        for guide in ('collaboration', 'engineering', 'model-selection', 'service-integration', 'learning', 'external-execution'):
            name = f'guides/{guide}.md'
            self.assertEqual(committed[name], (repo / name).read_bytes())
        install(self.home, pinned, {'instructions/codex.md': core},
                apply=True, expected='missing', guide_payload=committed)
        snapshot = self.home / 'agent-playbook' / 'versions' / pinned
        for guide in ('learning', 'external-execution'):
            name = f'guides/{guide}.md'
            self.assertEqual((snapshot / name).read_bytes(), (repo / name).read_bytes())
        for name in ('skills/CONTEXT.md', 'docs/selfhost-services.md'):
            self.assertIn(f'`{name}`'.encode(), core)
            self.assertEqual((snapshot / name).read_bytes(), (repo / name).read_bytes())
        self.assertEqual((snapshot / 'skills/README.md').read_bytes(), (repo / 'skills/README.md').read_bytes())

    def test_native_home_and_explicit_precedence(self):
        user = Path(self.temp.name).resolve()
        explicit = user / '指定 空間'
        env = user / 'env'
        self.assertEqual(resolve_home(environ={}, home=user), (user / '.codex').resolve())
        self.assertEqual(resolve_home(environ={'CODEX_HOME': str(env)}), env.resolve())
        self.assertEqual(resolve_home(str(explicit), environ={'CODEX_HOME': str(env)}), explicit.resolve())

    def test_invalid_paths_do_not_fall_back(self):
        for value in ('', 'relative', 'C:relative', 'bad\npath', '`bad`'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                resolve_home(value)
        if os.name != 'nt':
            with self.assertRaises(ValueError):
                resolve_home(r'C:\Users\Someone\.codex')

    @unittest.skipIf(os.name == 'nt', 'Unprivileged symlink creation is platform-dependent')
    def test_codex_home_symlink_is_not_resolved_away_before_protection(self):
        outside = Path(self.temp.name) / 'outside'
        outside.mkdir()
        linked = Path(self.temp.name) / 'linked-home'
        linked.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlinks'):
            resolve_home(str(linked))
        self.assertEqual(list(outside.iterdir()), [])

    def test_preview_does_not_write(self):
        report = install(self.home, SHA, self.data)
        self.assertEqual(report['current_sha256'], 'missing')
        self.assertFalse(self.home.exists())

    def test_first_install_and_idempotence(self):
        report = self.apply()
        self.assertTrue(report['verified'])
        current = (self.home / 'AGENTS.md').read_bytes()
        self.assertEqual(current, self.data['instructions/codex.md'])
        self.assertNotIn(str(self.home).encode('utf-8'), current)
        self.assertNotIn(b'{{PLAYBOOK_', current)
        self.assertTrue(self.apply(digest(current))['unchanged'])
        self.assertFalse((self.home / 'backups').exists())

    def test_same_core_on_two_devices_and_separate_pinned_guides(self):
        another = (Path(self.temp.name) / '另一台 Device' / '.codex').resolve()
        self.apply()
        install(another, 'b' * 40, self.data, apply=True, expected='missing', guide_payload=self.data)
        self.assertEqual((self.home / 'AGENTS.md').read_bytes(), (another / 'AGENTS.md').read_bytes())
        self.assertTrue((another / 'agent-playbook/versions' / SHA / 'SOURCE_COMMIT').exists())
        self.assertFalse((another / 'agent-playbook/versions' / ('b' * 40)).exists())

    def test_legacy_template_and_ambiguous_pin_rejected(self):
        for value in (b'{{PLAYBOOK_COMMIT}}', self.data['instructions/codex.md'] * 2):
            with self.subTest(value=value), self.assertRaises(ValueError):
                guide_commit(value)
        with self.assertRaises(ValueError):
            install(self.home, 'b' * 40, self.data)
        self.assertFalse(self.home.exists())

    def test_update_preserves_exact_backup(self):
        self.home.mkdir(parents=True)
        old = '舊指示\r\n'.encode()
        (self.home / 'AGENTS.md').write_bytes(old)
        report = self.apply(digest(old))
        self.assertEqual(Path(report['backup']).read_bytes(), old)
        self.assertEqual(digest((self.home / 'AGENTS.md').read_bytes()), report['installed_sha256'])

    def test_changed_target_and_missing_expected_rejected(self):
        self.home.mkdir(parents=True)
        target = self.home / 'AGENTS.md'
        target.write_bytes(b'concurrent edit')
        for expected in ('missing', digest(b'old'), None):
            with self.subTest(expected=expected), self.assertRaises(ValueError):
                self.apply(expected)
        self.assertEqual(target.read_bytes(), b'concurrent edit')
        self.assertFalse((self.home / 'agent-playbook').exists())

    def test_override_and_nested_configuration_rejected(self):
        self.home.mkdir(parents=True)
        override = self.home / 'AGENTS.override.md'
        override.write_text('override')
        with self.assertRaises(ValueError):
            self.apply()
        override.unlink()
        (self.home / 'config.toml').write_text('[profiles.work]\nmodel_instructions_file="custom.md"\n')
        with self.assertRaises(ValueError):
            self.apply()
        self.assertFalse((self.home / 'AGENTS.md').exists())

    def test_corrupt_snapshot_rejected_even_when_target_unchanged(self):
        self.apply()
        target = self.home / 'AGENTS.md'
        current = target.read_bytes()
        (self.home / 'agent-playbook' / 'versions' / SHA / 'guides/engineering.md').write_bytes(b'corrupt')
        with self.assertRaises(ValueError):
            self.apply(digest(current))
        self.assertEqual(target.read_bytes(), current)

    def test_check_does_not_claim_complete_when_guide_snapshot_missing(self):
        self.home.mkdir(parents=True)
        (self.home / "AGENTS.md").write_bytes(self.data["instructions/codex.md"])
        report = install_environment(self.home, SHA, self.data)
        self.assertEqual(report["snapshot_status"], "missing")
        self.assertFalse(report["matching"])
        self.assertFalse((self.home / "agent-playbook").exists())

    def test_failed_atomic_replace_keeps_old_file_and_backup(self):
        self.home.mkdir(parents=True)
        target = self.home / 'AGENTS.md'
        target.write_bytes(b'old')
        with patch('scripts.install.os.replace', side_effect=OSError('simulated failure')):
            with self.assertRaises(OSError):
                self.apply(digest(b'old'))
        self.assertEqual(target.read_bytes(), b'old')
        self.assertEqual(next((self.home / 'backups').iterdir()).read_bytes(), b'old')
        self.assertFalse((self.home / '.agent-playbook-install.lock').exists())
        self.assertFalse(list(self.home.glob('.AGENTS-*')))

    def test_cooperative_lock_blocks_second_installer(self):
        self.home.mkdir(parents=True)
        lock = self.home / '.agent-playbook-install.lock'
        lock.write_text('another installer')
        with self.assertRaises(FileExistsError):
            self.apply()
        self.assertEqual(lock.read_text(), 'another installer')
        self.assertFalse((self.home / 'AGENTS.md').exists())

    @unittest.skipUnless(os.name == 'nt', 'Windows junction protection requires Windows')
    def test_windows_junction_backup_rejected(self):
        self.home.mkdir(parents=True)
        target = self.home / 'AGENTS.md'
        target.write_bytes(b'old')
        outside = Path(self.temp.name) / 'outside'
        outside.mkdir()
        junction = self.home / 'backups'
        subprocess.run(['cmd', '/c', 'mklink', '/J', str(junction), str(outside)], check=True, capture_output=True)
        try:
            with self.assertRaises(ValueError):
                self.apply(digest(b'old'))
            self.assertEqual(target.read_bytes(), b'old')
            self.assertEqual(list(outside.iterdir()), [])
        finally:
            junction.rmdir()

    def test_git_reads_committed_bytes_and_rejects_dirty_source(self):
        repo = Path(self.temp.name) / 'repo 空白'
        repo.mkdir()
        def git(*args):
            return subprocess.check_output(['git', '-C', str(repo), *args], stderr=subprocess.STDOUT)
        git('init')
        git('config', 'core.autocrlf', 'false')
        # Usage guidance belongs to the pinned Markdown snapshot, even without --with-skills.
        usage = 'skills/CONTEXT.md'
        self.data[usage] = (Path(__file__).resolve().parents[1] / usage).read_bytes()
        for name, data in self.data.items():
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        (repo / 'scripts').mkdir()
        (repo / 'scripts/install.py').write_bytes((Path(__file__).resolve().parents[1] / 'scripts/install.py').read_bytes())
        (repo / 'extra.py').write_text('# excluded from document snapshot\n')
        (repo / 'skills/manifest.json').write_bytes(b'{}')
        package = repo / 'skills/packages/example/SKILL.md'
        package.parent.mkdir(parents=True)
        package.write_bytes(b'# Not a guide\n')
        git('add', '.')
        git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'fixture')
        commit = git('rev-parse', 'HEAD').decode().strip()
        self.assertEqual(payload_at(repo, commit), self.data)
        pinned = commit
        self.data['instructions/codex.md'] = self.data['instructions/codex.md'].replace(SHA.encode(), pinned.encode())
        (repo / 'instructions/codex.md').write_bytes(self.data['instructions/codex.md'])
        (repo / usage).write_bytes(b'# Unpinned changes\n')
        git('add', 'instructions/codex.md', usage)
        git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'pin earlier guides')
        commit = git('rev-parse', 'HEAD').decode().strip()
        git('update-ref', 'refs/remotes/origin/main', commit)
        import json
        import sys
        command = [sys.executable, str(repo / 'scripts/install.py'), '--commit', commit,
                   '--codex-home', str(self.home)]
        preview = json.loads(subprocess.check_output(command, cwd=self.temp.name, env={**os.environ, 'PYTHONIOENCODING': 'ascii'}))
        self.assertEqual(preview['current_sha256'], 'missing')
        self.assertFalse(self.home.exists())
        applied = json.loads(subprocess.check_output(command + ['--apply', '--expect-current-sha256', 'missing'], cwd=self.temp.name))
        self.assertTrue(applied['verified'])
        self.assertEqual(applied['source_commit'], commit)
        self.assertEqual(applied['guides_commit'], pinned)
        snapshot = self.home / 'agent-playbook/versions' / pinned
        self.assertEqual((snapshot / usage).read_bytes(), self.data[usage])
        self.assertFalse((snapshot / 'skills/manifest.json').exists())
        self.assertFalse((snapshot / 'skills/packages').exists())
        self.assertEqual((self.home / 'AGENTS.md').read_bytes(), self.data['instructions/codex.md'])
        (repo / 'extra.py').write_text('# changed\n')
        with self.assertRaises(ValueError):
            payload_at(repo, commit)


if __name__ == '__main__':
    unittest.main()
