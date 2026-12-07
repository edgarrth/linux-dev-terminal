"""Pruebas de configuración y ciclo de vida de Developer, sin servicios externos."""

import importlib.machinery
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader('axiz_developer_cli', str(ROOT / 'bin/axiz'))
spec = importlib.util.spec_from_loader(loader.name, loader)
axiz = importlib.util.module_from_spec(spec)
loader.exec_module(axiz)
from lib import workspace as ws  # disponible tras cargar la CLI

dev = axiz.developer


class DeveloperTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.cfg = self.path / 'config'
        self.cfg.mkdir()
        (self.cfg / 'developer.json').write_bytes(
            (ROOT / 'config/axiz/developer.json').read_bytes()
        )
        patcher = patch.object(dev, 'CONFIG', self.cfg)
        patcher.start()
        self.addCleanup(patcher.stop)

    def override(self, value):
        (self.cfg / 'developer.local.json').write_text(json.dumps(value))

    def test_developer_example_loads_as_override(self):
        example = ROOT / 'config/axiz/developer.local.json.example'
        (self.cfg / 'developer.local.json').write_bytes(example.read_bytes())
        data = dev.config()
        self.assertEqual(data['agents']['codex']['command'][0], 'codex')
        self.assertEqual(data['projects']['~/projects/credit-agent']['conda'], 'credit-agent')
        self.assertTrue({'java', 'angular', 'python', 'yaml'} <= set(data['languages']))
        self.assertEqual(dev.editor_options(self.path)['indent'], 4)

    def test_connection_and_user_examples_are_valid_toml(self):
        root = ROOT / 'config/axiz'
        conn = tomllib.loads((root / 'connections.toml.example').read_text())
        self.assertEqual(
            {p['engine'] for p in conn['database'].values()},
            {'postgres', 'mysql', 'mongo', 'redis'},
        )
        self.assertEqual(
            {p['engine'] for p in conn['model'].values()}, {'vllm', 'ollama', 'openai'}
        )
        self.assertEqual(set(conn['jobs']), {'agents', 'evals', 'training'})
        self.assertTrue(all('password' not in p for p in conn['database'].values()))
        settings = tomllib.loads((root / 'settings.toml').read_text())
        example = tomllib.loads((root / 'user.toml.example').read_text())
        self.assertEqual(example, settings)

    def test_profiles_combine_and_language_removal(self):
        project = self.path / 'project'
        project.mkdir()
        for name in ('angular.json', 'environment.yml', 'pom.xml'):
            (project / name).touch()
        self.assertEqual(
            set(dev.profiles(project)), {'angular', 'data-engineering', 'microservices'}
        )
        self.assertTrue(
            {'angular', 'java', 'python', 'properties'}
            <= set(dev.editor_options(project)['languages'])
        )
        self.override(
            {'profiles': {'microservices': None}, 'languages': ['angular', 'python', 'yaml']}
        )
        self.assertNotIn('microservices', dev.profiles(project))
        self.assertEqual(dev.editor_options(project)['languages'], ['angular', 'python', 'yaml'])

    def test_project_override_and_new_profile(self):
        self.override(
            {
                'profiles': {'custom-ml': {'markers': ['model.toml'], 'languages': ['python']}},
                'projects': {
                    str(self.path): {
                        'profiles': ['custom-ml'],
                        'languages': ['python', 'sql'],
                        'editor': {'indent': 2},
                    }
                },
            }
        )
        self.assertEqual(dev.editor_options(self.path)['languages'], ['python', 'sql'])
        self.assertEqual(dev.editor_options(self.path)['indent'], 2)
        self.assertFalse(dev.editor_options(self.path)['format_on_save'])

    def test_discovery_git_and_registered_directories(self):
        repo = self.path / 'work' / 'repo'
        repo.mkdir(parents=True)
        (repo / '.git').mkdir()
        child = repo / 'node_modules' / 'nested'
        child.mkdir(parents=True)
        (child / '.git').mkdir()
        manual = self.path / 'manual'
        manual.mkdir()
        self.override({'project_roots': [str(self.path / 'work')], 'projects': {str(manual): {}}})
        self.assertEqual(set(dev.projects(dev.config())), {manual, repo})

    def test_conda_resolution_and_ambiguous_names(self):
        one = self.path / 'one' / 'analytics'
        two = self.path / 'two' / 'analytics'
        with patch.object(dev, 'environments', return_value=[one, two]):
            self.assertEqual(dev.resolve_conda(str(one)), str(one))
            with self.assertRaises(ValueError):
                dev.resolve_conda('analytics')
            self.assertEqual(dev.resolve_conda('none'), '')

    def test_conda_wrapper_preserves_arguments(self):
        prefix = self.path / 'env with spaces'
        (prefix / 'conda-meta').mkdir(parents=True)
        with patch.object(dev, 'conda_exe', return_value='/opt/conda/bin/conda'):
            self.assertEqual(
                dev.wrapped(['python', '-m', 'pytest'], str(prefix)),
                [
                    '/opt/conda/bin/conda',
                    'run',
                    '--no-capture-output',
                    '--prefix',
                    str(prefix),
                    'python',
                    '-m',
                    'pytest',
                ],
            )
            with self.assertRaises(ValueError):
                dev.wrapped('python -m pytest', str(prefix))

    def test_editor_isolated_and_uses_project_python(self):
        prefix = str(self.path / 'conda')
        self.override({'projects': {str(self.path): {'languages': ['python']}}})
        env = dev.editor_env(self.path, prefix, 'axiz-dark')
        self.assertEqual(env['NVIM_APPNAME'], 'axiz-nvim')
        self.assertEqual(env['AXIZ_PROJECT_PYTHON'], prefix + '/bin/python')
        self.assertEqual(json.loads(env['AXIZ_EDITOR_OPTIONS'])['languages'], ['python'])
        self.assertNotIn('NVIM', env)

    def test_agents_default_permissions_and_resume(self):
        config = dev.config()['agents']
        self.assertIn('workspace-write', config['codex']['command'])
        self.assertIn('on-request', config['codex']['command'])
        self.assertIn('plan', config['claude']['command'])
        self.assertIn('--mode=plan', config['agy']['command'])
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/claude'),
            patch.object(dev.subprocess, 'call', return_value=0) as run,
        ):
            self.assertEqual(dev.agent('claude', resume=True), 0)
            self.assertIn('--continue', run.call_args.args[0])

    def test_consult_requires_approval_and_does_not_attach_repo(self):
        with (
            patch.object(dev.sys.stdin, 'isatty', return_value=False),
            patch.object(dev.subprocess, 'call') as call,
        ):
            with self.assertRaises(RuntimeError):
                dev.consult('claude', 'Pregunta')
            call.assert_not_called()
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/claude'),
            patch.object(dev.subprocess, 'call', return_value=0) as call,
        ):
            dev.consult('claude', 'Pregunta', True)
            self.assertIn('--no-session-persistence', call.call_args.args[0])
            self.assertIn('mcp__*', call.call_args.args[0])
            self.assertNotEqual(Path(call.call_args.kwargs['cwd']), Path.cwd())

    def test_task_menu_does_not_run_without_confirmation(self):
        self.override(
            {'projects': {str(self.path): {'tasks': {'tests': {'Check': ['task', 'check']}}}}}
        )
        with (
            patch.object(dev, 'choose', return_value=['task', 'check']),
            patch.object(dev, 'confirm', return_value=False),
            patch.object(dev.subprocess, 'call') as call,
        ):
            self.assertEqual(dev.task_menu('tests', self.path, ''), 0)
            call.assert_not_called()

    def test_agent_toggle_hides_existing_pane_without_restart(self):
        commands = []

        def run(command, **kwargs):
            commands.append(command)
            args = command[3:]
            if 'show-options' in args:
                value = {'@axiz_mode': 'dev', '@axiz_project': str(self.path), '@axiz_conda': ''}[
                    args[-1]
                ]
            elif 'list-panes' in args:
                value = '%1\t@1\teditor\t0\teditor\n%2\t@1\tcodex\t0\teditor'
            else:
                value = ''
            return subprocess.CompletedProcess(command, 0, value + '\n', '')

        with (
            patch.object(ws, 'tmux_base', return_value=['tmux', '-L', 'test']),
            patch.object(ws.subprocess, 'run', side_effect=run),
        ):
            ws.toggle_agent('codex', '$1', '@1', '/tmp/test')
        self.assertTrue(any('break-pane' in c for c in commands))
        self.assertFalse(any('kill-pane' in c or 'new-window' in c for c in commands))

    def test_installed_configuration_retains_local_preferences(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        import configure_linux

        destination = self.path / 'installed'
        destbin = self.path / 'bin'
        rc = self.path / '.zshrc'
        override = destination / 'axiz/developer.local.json'
        override.parent.mkdir(parents=True)
        override.write_text('{"show_codex": false}')
        with patch.object(configure_linux.subprocess, 'run'):
            configure_linux.configure(
                destination, self.path / 'backup', ROOT / 'config', rc, destbin
            )
        self.assertEqual(override.read_text(), '{"show_codex": false}')
        self.assertTrue((destination / 'nvim/init.lua').is_file())
        self.assertIn('/usr/bin/python3', (destbin / 'axiz').read_text())


if __name__ == '__main__':
    unittest.main()
