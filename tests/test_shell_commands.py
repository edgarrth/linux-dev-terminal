"""Alias, funciones y variables de terminal (commands.zsh, env.zsh, dk-clean.sh) con Zsh real.

Las herramientas externas (docker, kubectl...) se simulan con scripts que registran sus argumentos.
"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ZSH = ROOT / 'config/zsh'


@unittest.skipUnless(shutil.which('zsh'), 'requiere zsh')
class ShellCommandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.bin = self.home / 'fakebin'
        self.bin.mkdir()
        for tool in ('docker', 'kubectl', 'minikube'):
            fake = self.bin / tool
            # kubectl get nodes devuelve dos nodos; el resto solo registra sus argumentos.
            fake.write_text(
                '#!/bin/sh\n'
                f'echo "{tool} $*" >>"$HOME/calls"\n'
                'case "$*" in "get nodes -l"*) printf "node/a\\nnode/b\\n" ;; esac\n'
            )
            fake.chmod(0o755)

    def zsh(self, script, env=None):
        """Ejecuta script en una Zsh limpia con commands.zsh y env.zsh cargados."""
        env = {
            'HOME': str(self.home),
            'PATH': f'{self.bin}:/usr/bin:/bin',
            'AXIZ_DIR': str(ZSH),
            **(env or {}),
        }
        prelude = f'source {ZSH}/env.zsh; source {ZSH}/commands.zsh\n'
        return subprocess.run(
            ['zsh', '-f', '-c', prelude + 'eval "$1"', 'zsh', script],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def calls(self):
        return (self.home / 'calls').read_text().splitlines()

    def test_aliases_loaded_without_personal_entries(self):
        result = self.zsh('alias')
        self.assertEqual(result.returncode, 0, result.stderr)
        names = {line.split('=', 1)[0] for line in result.stdout.splitlines()}
        self.assertTrue({'gt:st', 'dk:wipe', 'kc:g:pd', 'cx:rs:lt', 'kk:ls'} <= names)
        self.assertFalse({'tm:dev', 'fd:open'} & names)
        self.assertIn('fd:open', self.zsh('alias', {'WSL_DISTRO_NAME': 'x'}).stdout)

    def test_compose_aliases_use_the_apps_directories(self):
        docker = self.bin / 'docker'
        docker.write_text('#!/bin/sh\nprintf "%s\n" "$PWD" "$@"\n[ -f "$5" ]\n')
        config = self.home / 'config con espacios'
        for prefix, stack in (
            ('pg', 'Postgres'),
            ('rd', 'Redis'),
            ('mg', 'Mongodb'),
            ('kk', 'Kafka'),
        ):
            project = self.home / 'Apps' / stack
            project.mkdir(parents=True)
            (project / 'axiz-compose.yml').touch()
            for suffix, expected in (('up -d', ['up', '-d']), ('dw', ['down'])):
                with self.subTest(stack=stack, action=suffix):
                    result = self.zsh(f'{prefix}:{suffix}', {'AXIZ_DIR': str(config)})
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(
                        result.stdout.splitlines(),
                        [
                            str(project),
                            'compose',
                            '--env-file',
                            str(config / 'compose/.env'),
                            '--file',
                            'axiz-compose.yml',
                            *expected,
                        ],
                    )

    def test_path_and_ssh_aliases_use_portable_defaults_and_overrides(self):
        editor = self.bin / 'editor'
        editor.write_text('#!/bin/sh\nprintf "%s\n" "$1"\n')
        editor.chmod(0o755)
        env = {'EDITOR': str(editor), 'CONDA_PREFIX': str(self.home / 'env con espacios')}
        result = self.zsh('wd:ws; wd:dl; wd:dt; cd:ev; fd:essh', env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                str(self.home / name)
                for name in (
                    'Workspace',
                    'Downloads',
                    'Desktop',
                    'env con espacios/bin',
                    '.ssh/config',
                )
            ],
        )
        self.assertEqual((self.home / '.ssh').stat().st_mode & 0o777, 0o700)
        windows = {
            name: f'/ruta/{name}' for name in ('WIN_WORKSPACE', 'WIN_DOWNLOADS', 'WIN_DESKTOP')
        }
        result = self.zsh('wd:ws; wd:dl; wd:dt; cd:ev', {**windows, 'CONDA_ENVS': '/env/bin'})
        self.assertEqual(result.stdout.splitlines(), [*windows.values(), '/env/bin'])

    def test_repository_files_have_no_personal_data(self):
        for path in ZSH.iterdir():
            text = path.read_text()
            for value in ('/mnt/', 'edgar', 'Documentos', 'userpoc', 'envs/general'):
                self.assertNotIn(value, text, f'{path.name} contiene {value}')

    def test_env_defaults_respect_existing_values(self):
        out = self.zsh('print -r -- "$WORKSPACE_DIR|$DATASETS_PATH|$K3D_FIX_DNS|$EDITOR"')
        self.assertEqual(out.stdout.strip(), f'{self.home}/Workspace|{self.home}/Datasets|1|nvim')
        out = self.zsh('print -r -- "$WORKSPACE_DIR"', {'WORKSPACE_DIR': '/srv/ws'})
        self.assertEqual(out.stdout.strip(), '/srv/ws')

    def test_functions_validate_arguments_and_call_tools(self):
        self.assertEqual(self.zsh('dk_build').returncode, 2)
        self.assertEqual(self.zsh('kc_exec').returncode, 2)
        result = self.zsh(
            'dk_build app:1 && kc_exec api && kc_cordon role=db && kc_set_namespace dev'
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [
                'docker build -t app:1 -f Dockerfile .',
                'kubectl exec -it api -- /bin/sh',
                'kubectl get nodes -l role=db -o name',
                'kubectl cordon node/a node/b',
                'kubectl config set-context --current --namespace=dev',
            ],
        )

    def test_unzip_workspace_keeps_hidden_entries_and_enters_folder(self):
        downloads = self.home / 'Downloads'
        downloads.mkdir()
        with zipfile.ZipFile(downloads / 'agent-skills-v1.21.0.zip', 'w') as archive:
            archive.writestr('agent-skills/README.md', 'nuevo')
            archive.writestr('agent-skills/.git/HEAD', 'del zip')
        target = self.home / 'Workspace/Agentes/agent-skills'
        (target / '.git').mkdir(parents=True)
        (target / '.git/HEAD').write_text('local')
        (target / 'viejo.txt').write_text('x')
        result = self.zsh('fd_unzip_workspace agent-skills-v1.21.0 Agentes && pwd')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], str(target))
        self.assertEqual((target / 'README.md').read_text(), 'nuevo')
        self.assertEqual((target / '.git/HEAD').read_text(), 'local')
        self.assertFalse((target / 'viejo.txt').exists())
        self.assertEqual(self.zsh('fd_unzip_workspace x ../fuera').returncode, 1)

    def interactive(self, flags):
        """Zsh interactiva con un ~/.zshrc personal y el bloque de AXiZ al final, como al instalar."""
        launcher = self.home / '.local/bin/axiz'
        launcher.parent.mkdir(parents=True)
        launcher.write_text(f'#!/bin/sh\n[ "$1" = _flags ] && echo "{flags}"\nexit 0\n')
        launcher.chmod(0o755)
        (self.home / '.zshrc').write_text(
            "alias gt:st='echo mio'\n"
            "alias -g gt:ad='echo global'\n"
            'dk_build() { echo mia; }\n'
            "alias dk_build='echo alias-mio'\n"
            'function gt:co { echo checkout-mio; }\n'
            f'export AXIZ_DIR={ZSH}\n'
            'source "$AXIZ_DIR/shell.zsh"\n'
        )
        env = {
            'HOME': str(self.home),
            'ZDOTDIR': str(self.home),
            'PATH': f'{self.bin}:/usr/bin:/bin',
        }
        script = (
            'source "$AXIZ_DIR/shell.zsh"\n'
            'print -r -- "$aliases[gt:st]|$aliases[gt:df]|$(\\dk_build)|$+functions[kc_exec]|'
            '$aliases[dk_build]|$+functions[gt:co]|$+aliases[gt:co]|$galiases[gt:ad]"'
        )
        result = subprocess.run(
            ['zsh', '-i', '-c', script], env=env, capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('parse error', result.stderr)
        return result.stdout.strip().splitlines()[-1]

    def test_existing_aliases_and_functions_take_precedence(self):
        self.assertEqual(
            self.interactive('aliases'), 'echo mio|git diff|mia|1|echo alias-mio|1|0|echo global'
        )

    def test_aliases_not_loaded_unless_chosen(self):
        self.assertEqual(self.interactive(''), 'echo mio||mia|0|echo alias-mio|1|0|echo global')

    def test_installed_dk_deep_max_runs_after_checkout_moves(self):
        checkout = self.home / 'linux-dev-terminal'
        checkout.mkdir()
        for name in ('config', 'bin', 'themes', 'layouts'):
            shutil.copytree(ROOT / name, checkout / name)
        shutil.copyfile(ROOT / 'VERSION', checkout / 'VERSION')

        config = self.home / 'config con espacios' / 'axiz-dev-terminal'
        env = {
            'HOME': str(self.home),
            'ZDOTDIR': str(self.home),
            'PATH': f'{self.bin}:/usr/bin:/bin',
            'DK_CLEAN_TMP': '0',
        }
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / 'scripts/configure_linux.py'),
                '--config-dir',
                str(config),
                '--backup-dir',
                str(self.home / 'backup'),
                '--resources-dir',
                str(checkout / 'config'),
                '--aliases',
                '1',
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        checkout.rename(checkout.with_name('checkout-movido'))
        self.assertFalse((config / 'dk-clean.sh').is_symlink())
        (self.bin / 'docker').write_text('#!/bin/sh\n[ "$*" = "context show" ] && echo default\n')
        (self.bin / 'systemctl').write_text('#!/bin/sh\nexit 1\n')
        (self.bin / 'systemctl').chmod(0o755)

        result = subprocess.run(
            ['zsh', '-i', '-c', 'DK_DRY_RUN=1 dk:deep:max'],
            cwd=self.home,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('MODO SIMULACIÓN', result.stdout)
        self.assertIn('Builds:', result.stdout)
        self.assertIn('Desarrollo:', result.stdout)
        self.assertIn('Resultado de dk:deep', result.stdout)

    def test_dk_clean_requires_subcommand(self):
        result = subprocess.run(
            ['bash', str(ZSH / 'dk-clean.sh')], capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn('wipe|system|deep', result.stderr)

    @unittest.skipUnless(shutil.which('git'), 'requiere git')
    def test_dk_clean_system_prunes_builds_and_codex_but_keeps_work(self):
        def touch(relative):
            path = self.home / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

        # Repositorio con salidas ignoradas, una en uso, otra sin package.json y un target versionable.
        proj = self.home / 'Workspace/proj'
        proj.mkdir(parents=True)
        subprocess.run(['git', 'init', '-q'], cwd=proj, check=True)
        (proj / '.gitignore').write_text(
            'target/\nnode_modules/\n__pycache__/\n.flattened-pom.xml\n'
        )
        for relative in (
            'pom.xml',
            '.flattened-pom.xml',
            'target/classes/A.class',
            'web/package.json',
            'web/node_modules/a/i.js',
            'py/__pycache__/m.pyc',
            'docs/node_modules/keep.txt',
        ):
            touch(f'Workspace/proj/{relative}')
        touch('Workspace/proj/fresh/pom.xml')
        other = self.home / 'Workspace/other'
        touch('Workspace/other/pom.xml')
        touch('Workspace/other/target/keep')
        subprocess.run(['git', 'init', '-q'], cwd=other, check=True)
        # ~/.m2 solo se elimina con DK_CLEAN_DEV_CACHES=1.
        touch('.m2/repository/org/example/lib/1.0/lib-1.0.pom')
        touch('.m2/build-cache/v1/entry')
        # Codex: cachés y logs frente a conversaciones, skills y sesión iniciada.
        for relative in (
            'cache/c',
            '.tmp/t',
            'plugins/cache/p',
            'logs_2.sqlite',
            'models_cache.json',
        ):
            touch(f'.codex/{relative}')
        for relative in (
            'sessions/s.jsonl',
            'skills/s/SKILL.md',
            'auth.json',
            'config.toml',
            'history.jsonl',
        ):
            touch(f'.codex/{relative}')
        # Todo lleva horas sin cambios salvo un build en curso.
        stamp = time.time() - 3 * 3600
        for path in self.home.rglob('*'):
            os.utime(path, (stamp, stamp), follow_symlinks=False)
        touch('Workspace/proj/fresh/target/now.class')
        # El HOME es temporal. Un Codex activo en el host no usa estas cachés.
        for tool in ('sudo', 'pgrep'):
            fake = self.bin / tool
            fake.write_text('#!/bin/sh\nexit 1\n')
            fake.chmod(0o755)

        env = {
            'HOME': str(self.home),
            'PATH': f'{self.bin}:/usr/bin:/bin',
            'DK_CLEAN_TMP': '0',
            'DK_CLEAN_USER_CACHE': '0',
            'DK_CLEAN_OLD_VERSIONS': '0',
            'DK_CLEAN_BUILD_OUTPUTS': '1',
            'DK_FSTRIM': '0',
            'DK_SHOW_USAGE': '0',
        }
        command = ['bash', str(ZSH / 'dk-clean.sh'), 'system']
        dry = subprocess.run(
            command, env={**env, 'DK_DRY_RUN': '1'}, capture_output=True, text=True, timeout=60
        )
        self.assertIn('Se eliminarían: 4 · conservadas por uso reciente: 1', dry.stdout)
        self.assertTrue((proj / 'target').exists())

        subprocess.run(command, env=env, capture_output=True, text=True, timeout=60)
        gone = (
            'Workspace/proj/target',
            'Workspace/proj/.flattened-pom.xml',
            'Workspace/proj/web/node_modules',
            'Workspace/proj/py/__pycache__',
            '.codex/cache',
            '.codex/.tmp',
            '.codex/plugins/cache',
            '.codex/logs_2.sqlite',
        )
        kept = (
            'Workspace/proj/fresh/target/now.class',
            'Workspace/proj/docs/node_modules/keep.txt',
            'Workspace/other/target/keep',
            '.m2/repository/org/example/lib/1.0/lib-1.0.pom',
            '.m2/build-cache/v1/entry',
            '.codex/sessions/s.jsonl',
            '.codex/skills/s/SKILL.md',
            '.codex/auth.json',
            '.codex/config.toml',
            '.codex/history.jsonl',
        )
        self.assertEqual([p for p in gone if (self.home / p).exists()], [])
        self.assertEqual([p for p in kept if not (self.home / p).exists()], [])


if __name__ == '__main__':
    unittest.main()
