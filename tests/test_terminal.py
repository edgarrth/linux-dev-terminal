"""Offline tests: no writes outside temporary directories, no real sudo or Windows."""

import base64
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import configure_linux as linux
import rollback
import windows_bridge as win


class TerminalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.config = self.root / 'config'
        self.rc = self.root / '.zshrc'
        self.backup = self.root / 'backup'

    def configure(self, backup=None):
        # La sintaxis Zsh se valida con zsh real en validate.sh; aquí se evita depender del host.
        with patch.object(linux.subprocess, 'run'):
            linux.configure(
                self.config,
                backup or self.backup,
                ROOT / 'config',
                self.rc,
                self.root / 'bin',
                apps_dir=self.root / 'Apps',
            )

    def test_config_and_pins(self):
        with (ROOT / 'themes/axiz-dark/starship.toml').open('rb') as file:
            doc = tomllib.load(file)
        self.assertEqual(doc['palette'], 'mocha')
        self.assertIn('$git_branch', doc['format'])
        for file in (ROOT / 'config/windows').glob('*.json'):
            json.loads(file.read_text())
        lines = (ROOT / 'config/versions.sh').read_text().splitlines()
        pins = dict(line.split('=', 1) for line in lines if line and not line.startswith('#'))
        for key in (
            'AX_STARSHIP_X86_SHA',
            'AX_STARSHIP_ARM_SHA',
            'AX_NERD_FONTS_SHA',
            'AX_LAZYGIT_X86_SHA',
            'AX_LAZYGIT_ARM_SHA',
            'AX_LAZYDOCKER_X86_SHA',
            'AX_LAZYDOCKER_ARM_SHA',
            'AX_YAZI_X86_SHA',
            'AX_YAZI_ARM_SHA',
        ):
            self.assertRegex(pins[key].strip("'"), r'^[0-9a-f]{64}$')

    def test_idempotent_config(self):
        self.rc.write_text('alias personal=\'echo hi\'\n')
        personal_compose = self.root / 'Apps/Postgres/docker-compose.yml'
        personal_compose.parent.mkdir(parents=True)
        personal_compose.write_text('# personal\n')
        self.configure()
        first = self.rc.read_bytes()
        self.assertEqual(first.count(linux.BEGIN.encode()), 1)
        self.assertTrue(first.startswith(b'alias personal='))
        for name in ('aliases.zsh', 'shell.zsh', 'env.zsh', 'commands.zsh', 'dk-clean.sh'):
            self.assertTrue((self.config / name).is_file(), name)
        for stack in ('Postgres', 'Redis', 'Mongodb', 'Kafka'):
            compose = self.root / 'Apps' / stack / 'axiz-compose.yml'
            template = ROOT / 'config/compose' / stack / compose.name
            self.assertEqual(compose.read_bytes(), template.read_bytes())
        compose_env = self.config / 'compose/.env'
        credentials = compose_env.read_bytes()
        self.assertEqual(compose_env.stat().st_mode & 0o777, 0o600)
        second = self.root / 'backup2'
        self.configure(second)
        self.assertEqual(first, self.rc.read_bytes())
        self.assertEqual(compose_env.read_bytes(), credentials)
        self.assertEqual(personal_compose.read_text(), '# personal\n')
        self.assertEqual(json.loads((second / 'linux-manifest.json').read_text())['files'], [])

    def test_alias_choice_saved_in_user_toml(self):
        self.configure()
        user = self.config / 'axiz/user.toml'
        self.assertFalse(user.exists())  # sin elección explícita no se toca
        user.write_text('# mis preferencias\nbanner = false\n')
        with patch.object(linux.subprocess, 'run'):
            for choice in (True, False):
                linux.configure(
                    self.config,
                    self.backup,
                    ROOT / 'config',
                    self.rc,
                    self.root / 'bin',
                    None,
                    choice,
                    apps_dir=self.root / 'Apps',
                )
                doc = tomllib.loads(user.read_text())
                self.assertEqual(doc, {'banner': False, 'aliases': choice})
        self.assertTrue(user.read_text().startswith('# mis preferencias\n'))
        self.assertEqual(oct(user.stat().st_mode & 0o777), '0o600')
        prior = 'banner = false\naliases = false # mi elección\n'
        user.write_text(prior)
        linux.set_preference(self.config, 'aliases', False)
        self.assertEqual(user.read_text(), prior)
        # Por defecto (settings.toml) los alias no se cargan: son opcionales.
        settings = tomllib.loads((ROOT / 'config/axiz/settings.toml').read_text())
        self.assertFalse(settings['aliases'])

    def test_symlink_preserved_and_rollback(self):
        target = self.root / 'dotfiles.zsh'
        target.write_text('# original\n')
        self.rc.symlink_to(target)
        self.configure()
        self.assertTrue(self.rc.is_symlink())
        self.assertIn(linux.BEGIN, target.read_text())
        rollback.restore_linux(self.backup)
        self.assertTrue(self.rc.is_symlink())
        self.assertEqual(target.read_text(), '# original\n')
        self.assertFalse((self.config / 'shell.zsh').exists())
        rollback.restore_linux(self.backup)  # repetirlo es seguro

    def test_reject_incomplete_markers(self):
        self.rc.write_text(linux.BEGIN + '\n')
        with self.assertRaises(ValueError):
            self.configure()
        self.assertEqual(self.rc.read_text(), linux.BEGIN + '\n')

    def test_rollback_refuses_user_edits(self):
        self.rc.write_text('# original\n')
        self.configure()
        self.rc.write_text(self.rc.read_text() + '# manual edit\n')
        before = self.rc.read_bytes()
        with self.assertRaisesRegex(RuntimeError, 'modificado'):
            rollback.restore_linux(self.backup)
        self.assertEqual(self.rc.read_bytes(), before)

    def test_rollback_detects_modified_backup(self):
        self.rc.write_text('# original\n')
        self.configure()
        (self.backup / 'zshrc.before').write_text('# unexpected\n')
        before = self.rc.read_bytes()
        with self.assertRaisesRegex(RuntimeError, 'Respaldo modificado'):
            rollback.restore_linux(self.backup)
        self.assertEqual(self.rc.read_bytes(), before)

    def test_windows_fragment_identity(self):
        first = win.make_fragment('Fedora Test', 'testuser')
        second = win.make_fragment('Fedora Test', 'testuser')
        self.assertEqual(first, second)
        profile = first['profiles'][0]
        self.assertIn('"Fedora Test"', profile['commandline'])
        self.assertEqual(profile['font']['face'], 'JetBrainsMono Nerd Font Mono')
        self.assertNotEqual(
            profile['guid'], win.make_fragment('Other', 'testuser')['profiles'][0]['guid']
        )

    def run_bridge(self, *args):
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/windows_bridge.py'), 'fragment', *args],
            check=True,
            text=True,
            capture_output=True,
        )
        return json.loads(result.stdout)

    def test_windows_idempotence_and_rollback(self):
        appdata = self.root / 'AppData'
        appdata.mkdir()
        args = ['--distro', 'Fedora', '--user', 'testuser', '--local-appdata', str(appdata)]
        first = self.run_bridge(*args, '--backup-dir', str(self.backup))
        self.assertTrue(first['changed'])
        path = Path(first['fragment_path'])
        self.assertTrue(path.exists())
        second = self.run_bridge(*args, '--backup-dir', str(self.root / 'backup2'))
        self.assertFalse(second['changed'])
        self.assertEqual(first['fragment_path'], second['fragment_path'])
        rollback.restore_windows(self.backup)
        self.assertFalse(path.exists())

    def test_windows_keeps_an_edited_profile(self):
        appdata = self.root / 'AppData'
        appdata.mkdir()
        args = ['--distro', 'Fedora', '--user', 'testuser', '--local-appdata', str(appdata)]
        first = self.run_bridge(*args, '--backup-dir', str(self.backup))
        path = Path(first['fragment_path'])
        settings = appdata / 'Microsoft/Windows Terminal/settings.json'
        personal_settings = b'{"defaultProfile": "personal", "profiles": []}\n'
        settings.write_bytes(personal_settings)
        profile = json.loads(path.read_bytes())
        profile['profiles'][0]['font']['size'] = 20
        prior = json.dumps(profile).encode()
        path.write_bytes(prior)
        second_backup = self.root / 'backup2'
        second = self.run_bridge(*args, '--backup-dir', str(second_backup))
        self.assertFalse(second['changed'])
        self.assertEqual(path.read_bytes(), prior)
        self.assertEqual(settings.read_bytes(), personal_settings)
        rollback.restore_windows(second_backup)
        self.assertEqual(path.read_bytes(), prior)

    def test_windows_reuses_a_manually_copied_fragment(self):
        appdata = self.root / 'AppData'
        fragment_dir = appdata / 'Microsoft/Windows Terminal/Fragments' / win.FRAGMENT_FOLDER
        fragment_dir.mkdir(parents=True)
        args = ['--distro', 'Fedora', '--user', 'testuser']
        manual = self.run_bridge('--manual-only', *args, '--backup-dir', str(self.backup))
        path = fragment_dir / Path(manual['manual_file']).name
        path.write_bytes(Path(manual['manual_file']).read_bytes())
        receipt = self.run_bridge(
            '--local-appdata', str(appdata), *args, '--backup-dir', str(self.root / 'backup2')
        )
        self.assertFalse(receipt['changed'])
        self.assertEqual(receipt['fragment_path'], str(path))
        self.assertEqual(list(fragment_dir.iterdir()), [path])

    def test_windows_manual_mode(self):
        receipt = self.run_bridge(
            '--manual-only',
            '--distro',
            'Fedora',
            '--user',
            'testuser',
            '--backup-dir',
            str(self.backup),
        )
        self.assertEqual(receipt['status'], 'manual')
        self.assertTrue(Path(receipt['manual_file']).is_file())
        self.assertIsNone(receipt['fragment_path'])

    def test_windows_font_passes_the_complete_script_to_powershell(self):
        receipt_dir = self.backup / 'windows-fonts'
        receipt_dir.mkdir(parents=True)
        (receipt_dir / 'complete.json').write_text(
            json.dumps(
                {
                    'status': 'installed',
                    'font_family': win.FONT_FAMILY,
                    'font_count': 4,
                    'files': [{'verified': True}] * 4,
                }
            ),
            encoding='utf-8',
        )
        args = SimpleNamespace(powershell='powershell.exe', font_dir=self.root / 'fonts')
        with (
            patch.object(win, 'wslpath', return_value='C:/axiz-test'),
            patch.object(win.subprocess, 'run') as run,
        ):
            self.assertEqual(win.install_font(args, self.backup), 0)

        command = run.call_args.args[0]
        self.assertEqual(
            command[:-1], ['powershell.exe', '-NoProfile', '-NonInteractive', '-EncodedCommand']
        )
        self.assertEqual(
            base64.b64decode(command[-1]).decode('utf-16-le'),
            (win.CONFIG / 'install-font.ps1').read_text(encoding='utf-8'),
        )

    def test_starship_rollback_new(self):
        path = self.root / '.local/bin/starship'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'installed')
        self.backup.mkdir()
        (self.backup / 'starship.action').write_text('new\n')
        (self.backup / 'starship.installed.sha256').write_text(
            hashlib.sha256(b'installed').hexdigest()
        )
        rollback.restore_starship(self.backup, self.root)
        self.assertFalse(path.exists())

    def test_font_extraction_allowlist(self):
        archive = self.root / 'fonts.tar.xz'
        dest = self.root / 'fonts'
        dest.mkdir()
        self.backup.mkdir()
        with tarfile.open(archive, 'w:xz') as tar:
            for style in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
                name = 'JetBrainsMonoNerdFontMono-' + style + '.ttf'
                data = b'\x00\x01\x00\x00test'  # cabecera falsa; nunca una fuente real
                member = tarfile.TarInfo(name)
                member.size = len(data)
                tar.addfile(member, io.BytesIO(data))
            evil = tarfile.TarInfo('../escape')
            evil.size = 1
            tar.addfile(evil, io.BytesIO(b'x'))
        subprocess.run(
            [
                sys.executable,
                str(ROOT / 'scripts/extract_fonts.py'),
                str(archive),
                str(dest),
                str(self.backup),
            ],
            check=True,
        )
        self.assertEqual(len(list(dest.glob('*.ttf'))), 4)
        self.assertFalse((self.root / 'escape').exists())

    def test_backup_order(self):
        for name, ns in [('20260101-a', 1), ('20260101-z', 2), ('old-legacy', 3)]:
            folder = self.root / 'backups' / name
            folder.mkdir(parents=True)
            (folder / 'created-ns').write_text(str(ns))
            if name != 'old-legacy':
                (folder / 'repo-version').write_text('1.0.0')
        self.assertEqual(
            [p.name for p in rollback.pending(self.root)], ['20260101-z', '20260101-a']
        )

    def test_backup_order_across_legacy_state(self):
        for state, name, ns in [('new', 'b', 3), ('legacy', 'a', 1), ('legacy', 'c', 5)]:
            folder = self.root / state / 'backups' / name
            folder.mkdir(parents=True)
            (folder / 'created-ns').write_text(str(ns))
            (folder / 'repo-version').write_text('1.0.0')
        pending = rollback.pending(self.root / 'new', self.root / 'legacy', self.root / 'missing')
        self.assertEqual([p.name for p in pending], ['c', 'b', 'a'])


class PackageTests(unittest.TestCase):
    def test_install_packages_only_passes_missing_packages_to_dnf(self):
        script = '''
            source "$1"
            AX_BASE_PACKAGES=(base-present base-missing)
            AX_EXTRA_PACKAGES=(extra-present extra-missing)
            AX_MINIMAL=0 AX_WITH_CLIENTS=0
            installed=(base-present extra-present)
            info() { :; }
            warn() { :; }
            curl() { :; }
            rpm() { [[ " ${installed[*]} " == *" ${!#} "* ]]; }
            sudo() {
              [[ $1 == dnf && $2 == install ]] || return 1
              shift 2
              printf '%s\\n' "$*"
              for package in "$@"; do
                if [[ $package != -* ]]; then
                  installed+=("$package")
                fi
              done
            }
            install_packages
            install_packages
        '''
        result = subprocess.run(
            ['bash', '-eu', '-c', script, '_', str(ROOT / 'scripts/packages.sh')],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(
            result.stdout.splitlines(), ['-y base-missing', '-y --skip-unavailable extra-missing']
        )


def platform(function, os_release, env=None):
    """Ejecuta una función de scripts/common.sh con los campos de os-release indicados."""
    script = f'source "$1"; {os_release}; {function}'
    clean = {k: v for k, v in os.environ.items() if not k.startswith('WSL')}
    result = subprocess.run(
        ['bash', '-c', script, '_', str(ROOT / 'scripts/common.sh')], env={**clean, **(env or {})}
    )
    return result.returncode == 0


class PlatformTests(unittest.TestCase):
    """El instalador acepta cualquier Fedora; WSL solo activa la integración con Windows."""

    def test_fedora_variants_are_accepted(self):
        for os_release in (
            'ID=fedora',  # nativo, Fedora WSL oficial, toolbox
            'ID=fedoraremixforwsl ID_LIKE=fedora',  # Fedora Remix for WSL
            'ID=nobara ID_LIKE=fedora',  # derivado
        ):
            with self.subTest(os_release):
                self.assertTrue(platform('is_fedora', os_release))

    def test_other_distributions_are_rejected(self):
        for os_release in (
            'ID=ubuntu ID_LIKE=debian',
            'ID=rocky ID_LIKE="rhel centos fedora"',
            'ID=',
        ):
            with self.subTest(os_release):
                self.assertFalse(platform('is_fedora', os_release))

    def test_wsl_is_detected_but_not_required(self):
        self.assertTrue(platform('is_wsl', ':', {'WSL_DISTRO_NAME': 'FedoraLinux-42'}))
        if not list(Path('/proc/sys/fs/binfmt_misc').glob('WSLInterop*')):
            self.assertFalse(platform('is_wsl', ':'))

    def test_installer_has_no_wsl_requirement(self):
        for path in ('scripts/common.sh', 'uninstall.sh', 'install.sh'):
            text = (ROOT / path).read_text()
            self.assertNotIn('microsoft', text.lower(), path)
            self.assertNotIn('osrelease', text, path)


if __name__ == '__main__':
    unittest.main()
