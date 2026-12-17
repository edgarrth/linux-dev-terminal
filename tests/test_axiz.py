"""AXiZ CLI tests: isolated homes, mocked processes, no real cloud or installation."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import configure_linux
import rollback
from extract_tools import extract

loader = importlib.machinery.SourceFileLoader('axiz_cli', str(ROOT / 'bin/axiz'))
spec = importlib.util.spec_from_loader(loader.name, loader)
axiz = importlib.util.module_from_spec(spec)
loader.exec_module(axiz)
from lib import home, workspace as ws  # disponibles tras cargar la CLI


class AxizTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.config = self.root / 'config with spaces'
        self.bin = self.root / 'bin'
        self.rc = self.root / '.zshrc'
        self.backup = self.root / 'backup'

    def configure(self, backup=None, extra=None):
        with patch.object(configure_linux.subprocess, 'run'):
            configure_linux.configure(
                self.config,
                backup or self.backup,
                ROOT / 'config',
                self.rc,
                self.bin,
                extra,
                apps_dir=self.root / 'Apps',
            )

    def cli(self, *args, env=None):
        return subprocess.run(
            [str(self.bin / 'axiz'), *args],
            text=True,
            capture_output=True,
            env={**os.environ, 'HOME': str(self.root), **(env or {})},
        )

    def test_banner_derived_from_logo(self):
        rows = (ROOT / 'config/axiz/banner.txt').read_text().splitlines()
        self.assertEqual(len(rows), 10)
        self.assertTrue(all(len(row) <= 44 for row in rows))
        self.assertTrue(all(c == ' ' or '\u2800' <= c <= '\u28ff' for row in rows for c in row))
        self.assertGreater(sum(c != ' ' for row in rows for c in row), 110)
        result = subprocess.run(
            [sys.executable, str(ROOT / 'bin/axiz'), 'banner'],
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertIn('INNOVATION SERVICES S.A.C.', result.stdout)
        self.assertNotIn('\033', result.stdout)

    def test_persistent_install_and_version(self):
        self.configure()
        self.assertTrue(os.access(self.bin / 'axiz', os.X_OK))
        self.assertEqual(
            self.cli('--version').stdout.strip(),
            'Axiz Dev Terminal ' + (ROOT / 'VERSION').read_text().strip(),
        )
        self.assertIn('AI Engineering', self.cli('help').stdout)
        self.assertIn('AXIZ ENGINEERING WORKSPACE', self.cli('banner').stdout)
        self.assertTrue((self.config / 'layouts/ia.json').is_file())
        self.assertTrue((self.config / 'themes/tokyo-night/starship.toml').is_file())
        rollback.restore_linux(self.backup)
        self.assertFalse((self.bin / 'axiz').exists())

    def test_user_settings_theme_preserved_on_reinstall(self):
        self.configure()
        override = self.config / 'axiz/user.toml'
        override.write_text('banner = false\nsystem_info = false\nshortcuts = false\n')
        self.assertEqual(self.cli('theme', 'tokyo-night').returncode, 0)
        self.assertEqual(self.cli('home').stdout, '')
        self.configure(self.root / 'backup2')
        self.assertEqual(
            override.read_text(), 'banner = false\nsystem_info = false\nshortcuts = false\n'
        )
        self.assertEqual((self.config / 'axiz/theme').read_text().strip(), 'tokyo-night')
        self.assertEqual(
            json.loads((self.root / 'backup2/linux-manifest.json').read_text())['files'], []
        )
        self.assertEqual(self.cli('theme', '../../etc').returncode, 2)

    def test_existing_unrelated_cli_never_overwritten(self):
        self.bin.mkdir()
        cli = self.bin / 'axiz'
        cli.write_text('personal CLI')
        with self.assertRaisesRegex(ValueError, 'ajeno'):
            self.configure()
        self.assertEqual(cli.read_text(), 'personal CLI')
        self.assertFalse(self.rc.exists())

    def test_old_managed_zshrc_migrates_without_duplicate(self):
        legacy = configure_linux.LEGACY_NAME
        self.rc.write_text(
            'alias personal="echo hi"\n'
            + f'# >>> {legacy} >>>\nexport FEDORA_DEV_TERMINAL_DIR=/old/path\n# <<< {legacy} <<<\n'
            + configure_linux.BEGIN
            + '\nexport AXIZ_DIR=/old/path\n'
            + configure_linux.END
            + '\n'
        )
        old = self.rc.read_bytes()
        self.configure()
        text = self.rc.read_text()
        self.assertEqual(text.count(configure_linux.BEGIN), 1)
        self.assertNotIn(legacy, text)
        self.assertIn('alias personal', text)
        rollback.restore_linux(self.backup)
        self.assertEqual(self.rc.read_bytes(), old)

    def test_legacy_preferences_are_copied_once(self):
        legacy = self.root / configure_linux.LEGACY_NAME / 'axiz'
        legacy.mkdir(parents=True)
        (legacy / 'user.toml').write_text('banner = false\n')
        self.config = self.root / configure_linux.NAME
        self.configure()
        self.assertEqual((self.config / 'axiz/user.toml').read_text(), 'banner = false\n')
        self.assertTrue((legacy / 'user.toml').exists())

    def test_upstream_binary_install_and_rollback(self):
        staged = self.root / 'staged'
        staged.mkdir()
        (staged / 'lazygit').write_bytes(b'fake-test-only')
        self.configure(extra=staged)
        self.assertTrue(os.access(self.bin / 'lazygit', os.X_OK))
        rollback.restore_linux(self.backup)
        self.assertFalse((self.bin / 'lazygit').exists())

    def test_extract_only_allowlisted_regular_files(self):
        archive = self.root / 'asset.tar.gz'
        with tarfile.open(archive, 'w:gz') as t:
            for path, content in [('lazygit', b'binary'), ('../../not-written', b'bad')]:
                ti = tarfile.TarInfo(path)
                ti.size = len(content)
                t.addfile(ti, io.BytesIO(content))
        extract(archive, self.root / 'out', ['lazygit'])
        self.assertEqual((self.root / 'out/lazygit').read_bytes(), b'binary')
        self.assertFalse((self.root / 'not-written').exists())
        with self.assertRaises(ValueError):
            extract(archive, self.root / 'out', ['not-written'])

    def test_extract_zip_rejects_symlink(self):
        archive = self.root / 'asset.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            m = zipfile.ZipInfo('nested/yazi')
            m.create_system = 3
            m.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(m, '/etc/passwd')
        with self.assertRaises(ValueError):
            extract(archive, self.root / 'out', ['yazi'])

    def test_local_history_and_context_guard(self):
        cfg = tomllib.loads((ROOT / 'config/atuin/config.toml').read_text())
        self.assertFalse(cfg['auto_sync'])
        self.assertFalse(cfg['update_check'])
        self.assertTrue(cfg['secrets_filter'])
        with patch.dict(
            os.environ,
            {'AWS_PROFILE': 'axiz-prod', 'KUBECONFIG': str(self.root / 'missing')},
            clear=False,
        ):
            with patch.object(home, 'capture') as capture:
                self.assertEqual(home.context_alert(), 'PROD AWS')
                capture.assert_not_called()
        with patch.dict(
            os.environ,
            {'AWS_PROFILE': 'product-development', 'KUBECONFIG': str(self.root / 'missing')},
            clear=False,
        ):
            self.assertEqual(home.context_alert(), '')

    def test_themes_and_layouts_are_consistent(self):
        for name in axiz.THEMES:
            directory = ROOT / 'themes' / name
            for file in ['starship.toml', 'yazi/theme.toml']:
                tomllib.loads((directory / file).read_text())
            for file in ['tmux.conf', 'lazygit.yml', 'btop.conf', 'btop.theme', 'fzf-options.txt']:
                self.assertTrue((directory / file).is_file())
        for mode in axiz.MODES:
            layout = ws.layout_data(mode)
            self.assertIn(layout['primary'], set(axiz.INSPECTORS) | set(axiz.TOOLS))
        self.assertEqual(ws.layout_data('kube')['primary'], 'kube-explorer')
        self.assertEqual(ws.layout_data('ia')['primary'], 'model-explorer')
        self.assertNotIn('git', axiz.MODES)

    def test_workspace_mock_large_layout_and_default_no_cloud_calls(self):
        commands = []

        def fake_run(cmd, **kwargs):
            commands.append(cmd)
            if 'has-session' in cmd:
                return subprocess.CompletedProcess(cmd, 1, '', '')
            return subprocess.CompletedProcess(cmd, 0, '%0\n', '')

        with (
            patch.object(ws.shutil, 'which', return_value='/mock/tmux'),
            patch.object(ws.shutil, 'get_terminal_size', return_value=os.terminal_size((180, 65))),
            patch.object(ws.subprocess, 'run', side_effect=fake_run),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            ws.workspace('dev', self.root, detached=True)
            ws.workspace('cloud', self.root, detached=True)
        self.assertTrue(any('split-window' in c and '-f' in c for c in commands))
        self.assertTrue(any('aws-explorer' in c[-1] for c in commands))
        self.assertTrue(all(c[0] == 'tmux' for c in commands))

    def test_workspace_mock_small_layout_and_session_reuse(self):
        commands = []

        def fake_run(cmd, **kwargs):
            commands.append(cmd)
            return subprocess.CompletedProcess(cmd, 1 if 'has-session' in cmd else 0, '%0\n', '')

        with (
            patch.object(ws.shutil, 'which', return_value='/mock/tmux'),
            patch.object(ws.shutil, 'get_terminal_size', return_value=os.terminal_size((80, 24))),
            patch.object(ws.subprocess, 'run', side_effect=fake_run),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            ws.workspace('dev', self.root, detached=True)
        self.assertFalse(any('split-window' in c for c in commands))
        self.assertTrue(any('new-window' in c for c in commands))
        with (
            patch.object(ws.shutil, 'which', return_value='/mock/tmux'),
            patch.object(ws.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0)),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            ws.workspace('dev', self.root, detached=True)
            self.assertEqual(ws.subprocess.run.call_count, 1)


if __name__ == '__main__':
    unittest.main()
