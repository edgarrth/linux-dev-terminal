"""Pruebas de configuración y ciclo de vida de Developer, sin servicios externos."""

import contextlib
import io

import importlib.machinery
import importlib.util
import json
import os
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
        self.assertEqual(dev.roles(), ('codex', ['claude', 'agy']))
        self.assertIn('workspace-write', dev.command('codex'))
        self.assertIn('on-request', dev.command('codex'))
        self.assertIn('plan', dev.command('claude'))
        self.assertIn('--mode=plan', dev.command('agy'))
        self.assertEqual(dev.command('codex', resume=True)[:3], ['codex', 'resume', '--last'])
        # Kiro está en el catálogo, pero desactivado por defecto.
        with self.assertRaisesRegex(RuntimeError, 'desactivado'):
            dev.command('kiro')
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/claude'),
            patch.object(dev.subprocess, 'call', return_value=0) as run,
        ):
            self.assertEqual(dev.agent('claude', resume=True), 0)
            self.assertIn('--continue', run.call_args.args[0])

    def test_roles_from_local_override_and_validation(self):
        # Ejemplo documentado: Kiro principal; Claude y Codex asesores; agy desactivado.
        self.override({'roles': {'main': 'kiro', 'advisors': ['claude', 'codex']}})
        self.assertEqual(dev.command('kiro'), ['kiro-cli', 'chat'])
        self.assertEqual(dev.command('kiro', resume=True), ['kiro-cli', 'chat', '--resume'])
        self.assertIn('plan', dev.command('claude'))
        self.assertIn('read-only', dev.command('codex'))
        self.assertNotIn('workspace-write', dev.command('codex'))
        self.assertEqual([dev.slot_agent(s) for s in dev.SLOTS], ['kiro', 'claude', 'codex'])
        with self.assertRaisesRegex(RuntimeError, 'desactivado'):
            dev.agent('agy')
        # Claude como principal deja el modo plan.
        self.override({'roles': {'main': 'claude', 'advisors': ['codex']}})
        self.assertNotIn('plan', dev.command('claude'))
        with self.assertRaisesRegex(RuntimeError, 'No hay asesor'):
            dev.slot_agent('advisor2')
        for roles in (
            {'main': 'gpt'},
            {'main': 'codex', 'advisors': ['codex']},
            {'main': 'codex', 'advisors': ['claude', 'claude']},
            {'main': 'codex', 'advisors': ['claude', 'agy', 'kiro']},
            {'main': 'codex', 'advisors': 'claude'},
        ):
            with self.subTest(roles=roles):
                self.override({'roles': roles})
                with self.assertRaises(ValueError):
                    dev.roles()

    def test_consult_only_advisors_with_their_command(self):
        self.override({'roles': {'main': 'kiro', 'advisors': ['claude', 'codex']}})
        ok = subprocess.CompletedProcess([], 0, '', '')
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/x'),
            patch.object(dev.subprocess, 'run', return_value=ok) as run,
        ):
            dev.consult('codex', 'Pregunta', True)
            argv = run.call_args.args[0]
            self.assertEqual(argv[:4], ['codex', 'exec', '--sandbox', 'read-only'])
            self.assertTrue(argv[-1].endswith('Pregunta'))
            with self.assertRaisesRegex(RuntimeError, 'principal'):
                dev.consult('kiro', 'Pregunta', True)
            with self.assertRaisesRegex(RuntimeError, 'desactivado'):
                dev.consult('agy', 'Pregunta', True)
            self.override({'roles': {'main': 'codex', 'advisors': ['kiro']}})
            dev.consult('kiro', 'Pregunta', True)
            argv = run.call_args.args[0]
            self.assertEqual(argv[:3], ['kiro-cli', 'chat', '--no-interactive'])
            self.assertIn('kiro_planner', argv)
            self.assertNotIn('--trust-all-tools', argv)

    def test_consult_requires_approval_and_does_not_attach_repo(self):
        with (
            patch.object(dev.sys.stdin, 'isatty', return_value=False),
            patch.object(dev.subprocess, 'run') as run,
        ):
            with self.assertRaises(RuntimeError):
                dev.consult('claude', 'Pregunta')
            run.assert_not_called()
        ok = subprocess.CompletedProcess([], 0, 'respuesta\n', '')
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/claude'),
            patch.object(dev.subprocess, 'run', return_value=ok) as run,
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(dev.consult('claude', 'Pregunta', True), 0)
        self.assertIn('--no-session-persistence', run.call_args.args[0])
        self.assertIn('mcp__*', run.call_args.args[0])
        self.assertNotEqual(Path(run.call_args.kwargs['cwd']), Path.cwd())
        self.assertEqual(run.call_args.kwargs['timeout'], 300)
        self.assertEqual(out.getvalue(), 'respuesta\n')

    def test_consult_uses_subscription_only(self):
        ok = subprocess.CompletedProcess([], 0, '', '')
        secrets = {
            'ANTHROPIC_API_KEY': 'sk-test',
            'CLAUDE_CODE_USE_BEDROCK': '1',
            'PATH': os.environ['PATH'],
        }
        with (
            patch.dict(dev.os.environ, secrets),
            patch.object(dev.shutil, 'which', return_value='/bin/claude'),
            patch.object(dev.subprocess, 'run', return_value=ok) as run,
        ):
            dev.consult('claude', 'Pregunta', True)
            env = run.call_args.kwargs['env']
            self.assertNotIn('ANTHROPIC_API_KEY', env)
            self.assertNotIn('CLAUDE_CODE_USE_BEDROCK', env)
            self.assertIn('PATH', env)
            # Con subscription_only=false se conservan, y el timeout es configurable.
            self.override({'consult': {'subscription_only': False, 'timeout': 30}})
            dev.consult('claude', 'Pregunta', True)
            self.assertEqual(run.call_args.kwargs['env']['ANTHROPIC_API_KEY'], 'sk-test')
            self.assertEqual(run.call_args.kwargs['timeout'], 30)

    def test_consult_reports_timeout_and_diagnoses_errors(self):
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/agy'),
            patch.object(dev.subprocess, 'run', side_effect=subprocess.TimeoutExpired('agy', 300)),
        ):
            with self.assertRaisesRegex(RuntimeError, 'consult.timeout'):
                dev.consult('agy', 'Pregunta', True)
        failed = subprocess.CompletedProcess(
            [], 1, '', 'Error: usage limit reached for this period'
        )
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/claude'),
            patch.object(dev.subprocess, 'run', return_value=failed),
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            self.assertEqual(dev.consult('claude', 'Pregunta', True), 1)
        self.assertIn('Límite de uso', err.getvalue())
        self.assertIn('Sin sesión', dev.consult_hint('Not logged in · Please run /login'))
        self.assertIn('conectividad', dev.consult_hint('getaddrinfo ENOTFOUND api.anthropic.com'))
        self.assertEqual(dev.consult_hint('error desconocido'), '')

    def test_auth_status_uses_official_cli_output(self):
        def status(stdout, code=0):
            return subprocess.CompletedProcess([], code, stdout, '')

        cases = [
            (
                'claude',
                status(
                    '{"loggedIn": true, "authMethod": "claude.ai", "apiProvider": "firstParty"}'
                ),
                'suscripción',
            ),
            (
                'claude',
                status('{"loggedIn": true, "authMethod": "api_key", "apiProvider": "firstParty"}'),
                'API',
            ),
            (
                'claude',
                status('{"loggedIn": true, "authMethod": "claude.ai", "apiProvider": "bedrock"}'),
                'API',
            ),
            ('claude', status('{"loggedIn": false}'), 'sin sesión'),
            ('codex', status('Logged in using ChatGPT'), 'suscripción'),
            ('codex', status('Logged in using an API key - sk-***'), 'API'),
            ('codex', status('Not logged in', 1), 'sin sesión'),
            (
                'agy',
                status(
                    '{"status": "SUCCESS", "response": "Gemini Models\\tWeekly Limit Remaining\\t80%\\t2026-12-14\\nGemini Models\\tFive Hour Limit Remaining\\t35%\\t2026-12-07\\n"}'
                ),
                'suscripción',
            ),
            ('agy', status('Error: Please sign in to view account usage.', 1), 'sin sesión'),
            ('agy', status('{"status": "ERROR"}'), 'desconocido'),
            ('kiro', status('Logged in with Builder ID\nEmail: user@example.com'), 'suscripción'),
            ('kiro', status('Not logged in', 1), 'sin sesión'),
        ]
        for name, result, expected in cases:
            with (
                self.subTest(name=name, output=result.stdout),
                patch.object(dev.shutil, 'which', return_value='/bin/' + name) as which,
                patch.object(dev.subprocess, 'run', return_value=result),
            ):
                self.assertEqual(dev.auth_status(name)[0], expected)
                self.assertEqual(which.call_args.args[0], 'kiro-cli' if name == 'kiro' else name)
        with (
            patch.object(dev.shutil, 'which', return_value='/bin/agy'),
            patch.object(
                dev.subprocess,
                'run',
                return_value=status(
                    '{"status": "SUCCESS", "response": "Gemini Models\\tWeekly Limit Remaining\\t80%\\t2026-12-14\\nGemini Models\\tFive Hour Limit Remaining\\t35%\\t2026-12-07\\n"}'
                ),
            ),
        ):
            self.assertEqual(dev.auth_status('agy'), ('suscripción', 'cuota restante mínima 35%'))

    def test_agent_warns_but_keeps_api_variables(self):
        with (
            patch.dict(dev.os.environ, {'OPENAI_API_KEY': 'sk-test'}),
            patch.object(dev.shutil, 'which', return_value='/bin/codex'),
            patch.object(dev.subprocess, 'call', return_value=0) as call,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            dev.agent('codex')
        self.assertIn('OPENAI_API_KEY', err.getvalue())
        self.assertNotIn('env', call.call_args.kwargs)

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
        for role in ('codex', 'main'):  # por nombre y por puesto (F1 = principal)
            with self.subTest(role=role):
                self.check_toggle_hides(role)
        with self.assertRaisesRegex(RuntimeError, 'desactivado'):
            self.check_toggle_hides('kiro')

    def check_toggle_hides(self, role):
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
            ws.toggle_agent(role, '$1', '@1', '/tmp/test')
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
                destination,
                self.path / 'backup',
                ROOT / 'config',
                rc,
                destbin,
                apps_dir=self.path / 'Apps',
            )
        self.assertEqual(override.read_text(), '{"show_codex": false}')
        self.assertTrue((destination / 'nvim/init.lua').is_file())
        self.assertIn('/usr/bin/python3', (destbin / 'axiz').read_text())


if __name__ == '__main__':
    unittest.main()
