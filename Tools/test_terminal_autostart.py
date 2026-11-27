import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('autostart', Path(__file__).with_name('terminal-autostart.py'))
auto = importlib.util.module_from_spec(spec)
spec.loader.exec_module(auto)

class AutostartTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.home = Path(self.temporary.name) / "user's home"
        self.home.mkdir()
        self.source = Path(self.temporary.name) / 'dist'
        self.source.mkdir()
        (self.source / 'neural').write_text('#!/bin/sh\nexit 0\n')
        (self.source / 'neural').chmod(0o700)
        (self.source / auto.BUNDLE).mkdir()
        (self.source / auto.BUNDLE / 'fixture').write_text('resource')
    def tearDown(self):
        self.temporary.cleanup()
    def test_idempotent_install_and_exact_backup(self):
        rc = self.home / '.zshrc'
        original = b'# existing settings without final newline'
        rc.write_bytes(original); rc.chmod(0o640)
        first = auto.install(self.home, self.source)
        self.assertEqual(Path(first['backup']).read_bytes(), original)
        content = rc.read_bytes()
        second = auto.install(self.home, self.source)
        self.assertFalse(second['changed'])
        self.assertEqual(rc.read_bytes(), content)
        self.assertEqual(content.count(auto.BEGIN), 1)
        self.assertEqual(rc.stat().st_mode & 0o777, 0o640)
        self.assertTrue(auto.status(self.home)['enabled'])
    def test_disable_preserves_later_user_changes_and_releases(self):
        rc = self.home / '.zshrc'; rc.write_text('# original\n')
        result = auto.install(self.home, self.source)
        with rc.open('a') as stream: stream.write('# later change\n')
        auto.disable(self.home)
        self.assertEqual(rc.read_text(), '# original\n# later change\n')
        self.assertFalse(auto.status(self.home)['enabled'])
        self.assertTrue(Path(result['launcher']).is_file())
        self.assertFalse(auto.disable(self.home)['changed'])
    def test_symlink_and_custom_zdotdir_preserved(self):
        target = self.home / 'managed.zshrc'; target.write_text('# managed\n')
        config = self.home / 'config'; config.mkdir()
        (config / '.zshrc').symlink_to(target)
        auto.install(self.home, self.source, config)
        self.assertTrue((config / '.zshrc').is_symlink())
        auto.disable(self.home)
        self.assertTrue((config / '.zshrc').is_symlink())
        self.assertEqual(target.read_text(), '# managed\n')
    def test_malformed_markers_and_invalid_source_leave_rc_unchanged(self):
        rc = self.home / '.zshrc'; data=auto.BEGIN+b'\n# missing end\n'; rc.write_bytes(data)
        with self.assertRaises(ValueError): auto.install(self.home,self.source)
        self.assertEqual(rc.read_bytes(),data)
        rc.write_text('if then INVALID\n')
        with self.assertRaises(ValueError): auto.install(self.home,self.source)
        self.assertEqual(rc.read_text(),'if then INVALID\n')
    def test_cli_home_override_isolates_inherited_zdotdir(self):
        external = Path(self.temporary.name) / 'external-zsh-config'
        external.mkdir()
        original = b'# do not touch\n'
        (external / '.zshrc').write_bytes(original)
        environment = dict(os.environ, ZDOTDIR=str(external))
        result = subprocess.run([sys.executable, str(Path(auto.__file__)), 'install',
                                 '--home', str(self.home), '--source', str(self.source)],
                                env=environment, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual((external / '.zshrc').read_bytes(), original)
        self.assertIn(auto.BEGIN, (self.home / '.zshrc').read_bytes())

    def test_binary_archive_installer_finds_adjacent_executable(self):
        tools = self.source / 'Tools'
        tools.mkdir()
        installer = tools / 'terminal-autostart.py'
        shutil.copy2(auto.__file__, installer)
        environment = dict(os.environ)
        environment.pop('ZDOTDIR', None)
        result = subprocess.run([sys.executable, str(installer), 'install', '--home', str(self.home)],
                                env=environment, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertTrue(auto.status(self.home)['executable_ready'])
        self.assertIn(auto.BEGIN, (self.home / '.zshrc').read_bytes())

    def test_update_retains_old_release_and_stable_launcher(self):
        first=auto.install(self.home,self.source)
        (self.source / auto.BUNDLE / 'fixture').write_text('new resources')
        second=auto.install(self.home,self.source)
        self.assertNotEqual(first['release'],second['release'])
        self.assertEqual(first['launcher'],second['launcher'])
        root=Path(first['launcher']).parent
        self.assertTrue((root/'releases'/first['release']/'neural').exists())
        self.assertTrue((root/'releases'/second['release']/'neural').exists())

if __name__ == '__main__': unittest.main()
