"""Developer: selección de proyecto, intérprete Conda, editor, agentes, tareas y worktrees."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from .common import ask, choose, clean, confirm, safe_arg

CONFIG = Path(__file__).resolve().parents[1]
AGENTS = ('codex', 'claude', 'agy', 'kiro')
# Atajos F1–F3 por rol: el agente de cada puesto se lee de roles en developer.json.
SLOTS = ('main', 'advisor1', 'advisor2')


def config():
    data = json.loads((CONFIG / 'developer.json').read_text())
    override = CONFIG / 'developer.local.json'
    if override.is_file():
        custom = json.loads(override.read_text())
        if not isinstance(custom, dict):
            raise ValueError('developer.local.json debe contener un objeto JSON.')

        # Los objetos se combinan; las listas reemplazan los valores por defecto; null elimina la entrada.
        def merge(base, changes):
            for key, value in changes.items():
                if value is None:
                    base.pop(key, None)
                elif isinstance(value, dict) and isinstance(base.get(key), dict):
                    merge(base[key], value)
                else:
                    base[key] = value

        merge(data, custom)
    return data


def profiles(path, data=None):
    data = config() if data is None else data
    path = Path(path)
    matches = []
    for name, profile in data['profiles'].items():
        if any(next(path.glob(marker), None) is not None for marker in profile.get('markers', [])):
            matches.append(name)
    return matches or ['custom']


def project_options(path, data=None):
    data = config() if data is None else data
    path = Path(path).resolve()
    for key, value in data.get('projects', {}).items():
        if Path(key).expanduser().resolve() == path:
            return value
    return {}


def projects(data):
    found = set()
    for root in data.get('project_roots', []):
        root = Path(root).expanduser().resolve()
        if not root.is_dir():
            continue
        depth = max(0, min(int(data.get('scan_depth', 3)), 5))
        for parent, dirs, files in os.walk(root):
            p = Path(parent)
            dirs[:] = [
                d
                for d in dirs
                if not d.startswith('.')
                and d not in ('node_modules', 'target', 'dist', 'build', 'venv', '__pycache__')
                and not (p / d).is_symlink()
            ]
            if '.git' in files or (p / '.git').is_dir():
                found.add(p)
                dirs[:] = []
            elif len(p.relative_to(root).parts) >= depth:
                dirs[:] = []
            if len(found) >= 500:
                break
    found.update(
        Path(p).expanduser().resolve()
        for p in data.get('projects', {})
        if Path(p).expanduser().is_dir()
    )
    return sorted(found, key=str)


def select_project(directory=None, detached=False):
    if directory is not None:
        return Path(directory).expanduser().resolve(strict=True)
    cwd = Path.cwd()
    if cwd != Path.home() or detached or not sys.stdin.isatty():
        if shutil.which('git'):
            result = subprocess.run(
                ['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True
            )
            if result.returncode == 0:
                return Path(result.stdout.strip()).resolve(strict=True)
        return cwd
    data = config()
    entries = [
        (f'{p.name}  ·  {", ".join(profiles(p, data))}  ·  {p}', str(p)) for p in projects(data)
    ]
    value = choose('Projects', entries + [('Abrir otro directorio', '__directory__')])
    if value == '__directory__':
        value = ask('Directorio')
    return Path(value).expanduser().resolve(strict=True) if value else None


def conda_exe():
    candidates = [os.getenv('CONDA_EXE'), shutil.which('conda')]
    candidates += [
        str(Path.home() / name / 'bin/conda')
        for name in ('miniforge3', 'miniconda3', 'anaconda3', 'mambaforge')
    ]
    return next(
        (
            str(Path(p).expanduser().resolve())
            for p in candidates
            if p and Path(p).expanduser().is_file() and os.access(Path(p).expanduser(), os.X_OK)
        ),
        None,
    )


def environments():
    exe = conda_exe()
    if not exe:
        return []
    result = subprocess.run(
        [exe, 'env', 'list', '--json'], capture_output=True, text=True, timeout=20, check=True
    )
    return [
        Path(p).resolve() for p in json.loads(result.stdout).get('envs', []) if Path(p).is_dir()
    ]


def resolve_conda(value):
    if not value or value == 'none':
        return ''
    target = Path(value).expanduser()
    matches = [
        p
        for p in environments()
        if (p == target.resolve() if target.is_absolute() else p.name == value)
    ]
    if len(matches) != 1:
        raise ValueError(
            f'Entorno Conda no encontrado o ambiguo: {value}. Usa la ruta absoluta de conda env list.'
        )
    return str(matches[0])


def select_conda(path, requested=None, detached=False):
    options = project_options(path)
    configured = requested if requested is not None else options.get('conda')
    if configured is not None:
        return resolve_conda(configured)
    active = os.getenv('CONDA_PREFIX')
    if active and os.getenv('CONDA_DEFAULT_ENV') != 'base' and Path(active).is_dir():
        return resolve_conda(active)
    if (
        not detached
        and sys.stdin.isatty()
        and conda_exe()
        and any(
            x in profiles(path)
            for x in (
                'microservices',
                'serverless',
                'data-engineering',
                'data-science',
                'ai-agents',
            )
        )
    ):
        envs = environments()
        if envs:
            value = choose(
                'Entorno Python (no se crea ni instala ninguno)',
                [('Sin activar Conda', 'none')] + [(str(p), str(p)) for p in envs],
            )
            return resolve_conda(value)
    return ''


def wrapped(command, prefix=''):
    if (
        not isinstance(command, list)
        or not command
        or any(not isinstance(x, str) or '\x00' in x for x in command)
    ):
        raise ValueError('El comando debe ser una lista de argumentos.')
    if prefix:
        exe = conda_exe()
        if not exe or not Path(prefix, 'conda-meta').is_dir():
            raise RuntimeError('El entorno Conda seleccionado ya no está disponible.')
        return [exe, 'run', '--no-capture-output', '--prefix', prefix, *command]
    return command


def editor_options(path):
    data = config()
    local = project_options(path, data)
    result = {**data.get('editor', {}), **local.get('editor', {})}
    selected = local.get('profiles', profiles(path, data))
    if 'languages' in local:
        result['languages'] = local['languages']
    elif selected == ['custom'] or not selected:
        result['languages'] = data['languages']
    else:
        enabled = set(result.get('base_languages', []))
        for name in selected:
            enabled.update(data['profiles'].get(name, {}).get('languages', []))
        result['languages'] = [name for name in data['languages'] if name in enabled]
    return result


def editor_env(path, prefix, theme):
    env = {
        **os.environ,
        'NVIM_APPNAME': 'axiz-nvim',
        'AXIZ_THEME': theme,
        'AXIZ_EDITOR_OPTIONS': json.dumps(editor_options(path)),
        'AXIZ_PROJECT_PYTHON': str(Path(prefix) / 'bin/python') if prefix else '',
    }
    # Evita heredar el socket RPC de otro Neovim que contenga a esta shell.
    env.pop('NVIM', None)
    return env


def editor(path, prefix, theme, setup=False):
    nvim = shutil.which('nvim')
    if not nvim:
        raise RuntimeError('Neovim no instalado; consulta README.')
    env = editor_env(path, prefix, theme)
    init = CONFIG.parent / 'nvim/init.lua'
    if setup:
        if not confirm(
            'Instalar/actualizar plugins del IDE y herramientas de lenguaje desde sus fuentes oficiales'
        ):
            return 0
        result = subprocess.run(
            [nvim, '--headless', '-u', 'NONE', '+lua print(vim.fn.stdpath("data"))', '+qa'],
            env=env,
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        # En modo headless, Neovim escribe sus mensajes en stderr.
        paths = [
            line.strip()
            for line in (result.stdout + '\n' + result.stderr).splitlines()
            if line.strip().startswith('/')
        ]
        if len(paths) != 1:
            raise RuntimeError('No se pudo localizar el directorio de datos de Neovim.')
        target = Path(paths[0]) / 'lazy/lazy.nvim'
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [
                    'git',
                    'clone',
                    '--filter=blob:none',
                    '--branch=stable',
                    'https://github.com/folke/lazy.nvim.git',
                    str(target),
                ],
                check=True,
            )
        # LazyVim interactivo instala los plugins y permite revisar los errores de Mason.
    return subprocess.call(wrapped([nvim, '-u', str(init), '.'], prefix), cwd=path, env=env)


def api_variables(name, environ=None):
    """Variables definidas que harían que la CLI del agente facture por API y no por suscripción."""
    environ = os.environ if environ is None else environ
    return [var for var in config()['agents'][name].get('api_env', []) if environ.get(var)]


def roles(data=None):
    """(principal, asesores) validados. Un agente que no aparece en roles queda desactivado."""
    data = config() if data is None else data
    settings = data.get('roles', {})
    main, advisors = settings.get('main'), settings.get('advisors', [])
    if main not in AGENTS:
        raise ValueError(f'roles.main debe ser uno de: {", ".join(AGENTS)}.')
    if not isinstance(advisors, list) or len(advisors) > 2:
        raise ValueError('roles.advisors debe ser una lista de hasta 2 agentes.')
    for name in advisors:
        if name not in AGENTS or name == main or advisors.count(name) > 1:
            raise ValueError(
                f'roles.advisors: {name!r} no existe, está repetido o ya es el principal.'
            )
    return main, advisors


def role(name, data=None):
    """'main' o 'advisor'; error si el agente está desactivado."""
    main, advisors = roles(data)
    if name == main:
        return 'main'
    if name in advisors:
        return 'advisor'
    raise RuntimeError(f'{name} está desactivado; actívalo en roles de developer.local.json.')


def slot_agent(slot, data=None):
    """Agente asignado a un puesto de SLOTS (F1 principal, F2 y F3 asesores)."""
    main, advisors = roles(data)
    if slot == 'main':
        return main
    index = SLOTS.index(slot) - 1
    if index >= len(advisors):
        raise RuntimeError('No hay asesor en ese puesto; revisa roles.advisors.')
    return advisors[index]


def command(name, resume=False, data=None):
    """argv del agente: comando base (o de reanudación) más los argumentos de su rol."""
    data = config() if data is None else data
    settings = data['agents'][name]
    return [*settings['resume' if resume else 'command'], *settings.get(role(name, data), [])]


def agent(name, prefix='', resume=False):
    if name not in AGENTS:
        raise ValueError('Agente no reconocido.')
    argv = command(name, resume)
    if not shutil.which(argv[0]):
        raise RuntimeError(f'{argv[0]} no instalado. Consulta el README.')
    # Solo se advierte: el agente ejecuta comandos del proyecto, que pueden necesitar esas variables.
    if found := api_variables(name):
        print(
            f'AVISO: {", ".join(found)} definida(s): {name} podría facturar por API.',
            file=sys.stderr,
        )
    return subprocess.call(wrapped([shutil.which(argv[0]), *argv[1:]], prefix))


# Pistas para los fallos más comunes de una consulta: (patrón en la salida, recomendación).
CONSULT_ERRORS = (
    (
        r'not logged in|log ?in|sign ?in|/login|unauthori[sz]ed|authenticat|\b401\b|invalid api key',
        'Sin sesión válida: inicia sesión con la CLI oficial del asesor (ver axiz doctor) y repite.',
    ),
    (
        r'usage limit|rate limit|quota|too many requests|\b429\b|limit reached',
        'Límite de uso de la suscripción alcanzado: espera al reinicio del límite.',
    ),
    (
        r'network|connection|econn|enotfound|etimedout|could not resolve|offline|dns',
        'Sin conectividad con el proveedor: revisa la red (en Codex, aprueba la ejecución fuera del sandbox).',
    ),
)


def consult_hint(output):
    return next((hint for pattern, hint in CONSULT_ERRORS if re.search(pattern, output, re.I)), '')


def consult(name, question, approved=False):
    if name not in AGENTS or not question.strip():
        raise ValueError('Indica un asesor y una pregunta no vacía.')
    data = config()
    if role(name, data) != 'advisor':
        raise RuntimeError(f'{name} es el agente principal; solo se consulta a roles.advisors.')
    if not approved:
        if not sys.stdin.isatty() or not confirm(
            f'Enviar esta pregunta a {name}: {question[:160]}'
        ):
            raise RuntimeError('Consulta cancelada. Se requiere autorización del envío.')
    # Sin adjuntar archivos, credenciales ni el repositorio. Cada proveedor conserva su configuración,
    # autenticación y políticas; el modo plan no es un sandbox del sistema operativo.
    prompt = (
        'Responde como asesor técnico. No modifiques archivos ni ejecutes comandos.\n' + question
    )
    argv = [*data['agents'][name]['consult'], prompt]
    if not shutil.which(argv[0]):
        raise RuntimeError(f'{argv[0]} no instalado.')
    settings = data.get('consult', {})
    env = dict(os.environ)
    if settings.get('subscription_only', True):
        # La consulta no ejecuta herramientas: retirar las variables de API solo afecta a la facturación.
        for var in api_variables(name, env):
            env.pop(var)
    timeout = int(settings.get('timeout', 300))
    with tempfile.TemporaryDirectory(prefix='axiz-consult-') as folder:
        try:
            result = subprocess.run(
                argv,
                cwd=folder,
                env=env,
                capture_output=True,
                text=True,
                errors='replace',
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError(
                f'{name} no respondió en {timeout} s (consult.timeout en developer.local.json).'
            ) from None
    print(result.stdout, end='')
    if result.returncode:
        output = clean(result.stderr or result.stdout)
        print(output.strip()[-2000:], file=sys.stderr)
        print(
            f'AXiZ: {name} terminó con código {result.returncode}. {consult_hint(output)}'.rstrip(),
            file=sys.stderr,
        )
    return result.returncode


def auth_status(name):
    """(modo, detalle) según el comando de estado oficial de cada CLI; nunca lee archivos de credenciales.

    agy no tiene "auth status": `agy usage` consulta la cuota de la cuenta (sin inferencia ni
    consumo) y solo responde con una sesión iniciada. Kiro responde a `kiro-cli whoami`.
    """
    commands = {
        'claude': ['claude', 'auth', 'status'],
        'codex': ['codex', 'login', 'status'],
        'agy': ['agy', 'usage', '--json'],
        'kiro': ['kiro-cli', 'whoami'],
    }
    if not shutil.which(commands[name][0]):
        return 'no instalado', ''
    try:
        result = subprocess.run(
            commands[name],
            capture_output=True,
            text=True,
            errors='replace',
            timeout=20,
            stdin=subprocess.DEVNULL,
        )
    except (OSError, subprocess.TimeoutExpired):
        return 'desconocido', 'el comando de estado no respondió'
    output = (result.stdout + result.stderr).strip()
    if name == 'claude':
        try:
            data = json.loads(result.stdout)
        except ValueError:
            return 'desconocido', clean(output)[:120]
        if not data.get('loggedIn'):
            return 'sin sesión', 'claude auth login'
        method, provider = data.get('authMethod', ''), data.get('apiProvider', '')
        if method == 'claude.ai' and provider in ('', 'firstParty'):
            return 'suscripción', 'claude.ai'
        return 'API', f'{method} {provider}'.strip()
    if name == 'agy':
        return agy_status(result, output)
    if name == 'kiro':
        if result.returncode:
            return 'sin sesión', 'kiro-cli login'
        return 'suscripción', clean(output.splitlines()[0]) if output else ''
    if result.returncode:
        return 'sin sesión', 'codex login'
    if 'chatgpt' in output.lower():
        return 'suscripción', clean(output.splitlines()[0])
    return 'API', clean(output.splitlines()[0]) if output else ''


def agy_status(result, output):
    """Interpreta `agy usage --json`: filas grupo, límite, % restante y reinicio, separadas por tabuladores."""
    if result.returncode:
        if re.search(r'sign ?in|log ?in', output, re.I):
            return 'sin sesión', 'ejecuta agy sin argumentos para iniciar sesión'
        return 'desconocido', clean(output)[:120]
    try:
        data = json.loads(result.stdout)
    except ValueError:
        return 'desconocido', clean(output)[:120]
    if data.get('status') != 'SUCCESS':
        return 'desconocido', clean(data.get('status', ''))[:60]
    remaining = [
        int(row.split('\t')[2].rstrip('%'))
        for row in data.get('response', '').splitlines()
        if row.count('\t') >= 3 and row.split('\t')[2].rstrip('%').isdigit()
    ]
    return (
        'suscripción',
        f'cuota restante mínima {min(remaining)}%' if remaining else 'cuota de la cuenta',
    )


def task_menu(kind, path, prefix):
    path = Path(path)
    data = config()
    selected = project_options(path, data)
    entries = list(selected.get('tasks', {}).get(kind, {}).items())
    if any(
        (path / f).is_file()
        for f in ('Taskfile.yml', 'Taskfile.yaml', 'taskfile.yml', 'taskfile.yaml')
    ):
        entries.append(('Listar tareas Taskfile', ['task', '--list']))
        for name in ('check', 'test', 'lint') if kind == 'tests' else ('run', 'build'):
            entries.append((f'Task: {name} (si existe)', ['task', name]))
    if kind == 'tests':
        if prefix or (path / 'pyproject.toml').exists():
            entries += [('pytest', ['python', '-m', 'pytest']), ('Ruff', ['ruff', 'check', '.'])]
        if (path / 'pom.xml').is_file():
            entries.append(
                ('Maven test', ['./mvnw' if (path / 'mvnw').is_file() else 'mvn', 'test'])
            )
        if (path / 'angular.json').is_file():
            entries.append(('Angular test', ['npm', 'test']))
    else:
        if (path / 'angular.json').is_file():
            entries.append(('Angular dev server', ['npm', 'start']))
        if any(
            (path / f).is_file()
            for f in ('compose.yaml', 'compose.yml', 'docker-compose.yaml', 'docker-compose.yml')
        ):
            entries += [
                ('Compose ps', ['docker', 'compose', 'ps']),
                ('Compose logs', ['docker', 'compose', 'logs', '--follow']),
            ]
        if any((path / f).is_file() for f in ('template.yaml', 'template.yml')):
            entries.append(('SAM validate', ['sam', 'validate']))
        if (path / 'host.json').is_file():
            entries.append(('Azure Functions local', ['func', 'start']))
    print('Perfiles:', ', '.join(selected.get('profiles', profiles(path, data))))
    value = choose(kind, entries + [('Terminal', None)])
    if value and confirm('Ejecutar en el proyecto: ' + ' '.join(value)):
        return subprocess.call(wrapped(value, prefix), cwd=path)
    return 0


def worktrees():
    subprocess.run(['git', 'worktree', 'list'], check=True)
    if not confirm('Crear un worktree nuevo en una rama nueva'):
        return 0
    branch = safe_arg(ask('Nueva rama'))
    subprocess.run(
        ['git', 'check-ref-format', '--branch', branch], check=True, stdout=subprocess.DEVNULL
    )
    target = ask('Directorio nuevo')
    if not target:
        return 0
    path = Path(target).expanduser().resolve()
    if path.exists():
        raise ValueError('El directorio debe ser nuevo.')
    return subprocess.call(['git', 'worktree', 'add', '-b', branch, str(path)])
