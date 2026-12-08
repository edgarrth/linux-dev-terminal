"""Workspaces tmux: creación/recuperación de sesiones por layout y atajos F1–F6 de Developer."""

import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

from . import developer
from .common import CONFIG, RESOURCES, theme_name

MODES = {
    'dev': ('Developer', 'Code · Git · Build · Tests'),
    'docker': ('Containers', 'Docker · Images · Volumes · Networks'),
    'kube': ('Kubernetes', 'Deployments · Dependencies'),
    'cloud': ('Cloud', 'AWS · Infrastructure · IaC'),
    'db': ('Databases', 'PostgreSQL · MySQL · MongoDB · Redis'),
    'api': ('Integrations', 'REST · GraphQL · gRPC · Kafka'),
    'ia': ('AI Engineering', 'vLLM · Ollama · Hugging Face'),
    'system': ('System', 'CPU · Memory · Network · Logs'),
}
DEV_KEYS = {
    'F1': 'main',
    'F2': 'advisor1',
    'F3': 'advisor2',
    'F4': 'agents',
    'F5': 'terminal',
    'F6': 'git',
}
# Ejecutable de la CLI que abren los paneles: instalado como axiz/cli.py o bin/axiz en el checkout.
CLI = CONFIG / 'cli.py' if (CONFIG / 'cli.py').is_file() else RESOURCES / 'bin/axiz'
WIDE = (160, 42)  # columnas y filas mínimas para dividir editor, agente y terminal


def tmux_base():
    socket = os.getenv('AXIZ_TMUX_SOCKET', 'axiz-dev-terminal-' + theme_name())
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', socket):
        raise ValueError('Nombre de socket tmux inválido.')
    return ['tmux', '-L', socket, '-f', str(RESOURCES / 'themes' / theme_name() / 'tmux.conf')]


def layout_data(mode):
    return json.loads((RESOURCES / 'layouts' / f'{mode}.json').read_text())


def pane_command(name, project, prefix):
    return shlex.join(
        [
            sys.executable,
            '-B',
            str(CLI),
            '_pane',
            name,
            '--project',
            str(project),
            '--conda',
            prefix,
        ]
    )


def workspace(mode, directory, detached=False, conda=None):
    if not shutil.which('tmux'):
        raise RuntimeError('tmux no instalado. Ejecuta el instalador.')
    if not detached and not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise RuntimeError('Se necesita una terminal interactiva o --detached.')
    if mode == 'dev':
        cwd = developer.select_project(directory, detached)
    else:
        cwd = Path(directory or '.').expanduser().resolve(strict=True)
    if cwd is None:
        return
    if not cwd.is_dir():
        raise RuntimeError('La ruta debe ser un directorio.')
    name = f'axiz-{mode}-{hashlib.sha256(os.fsencode(cwd)).hexdigest()[:10]}'
    # '=nombre:' fija la sesión exacta; tmux >= 3.5 rechaza '=nombre' en set-option.
    session = f'={name}:'
    base = tmux_base()
    if os.getenv('TMUX') and not detached:
        if Path(os.getenv('TMUX', '').split(',')[0]).name != base[2]:
            raise RuntimeError(
                'Desconéctate del tmux actual (Ctrl+B, D) antes de cambiar de servidor AXiZ.'
            )

    def tm(*args, capture_output=False):
        p = subprocess.run(base + list(args), check=True, text=True, capture_output=capture_output)
        return p.stdout.strip() if capture_output else ''

    exists = (
        subprocess.run(
            base + ['has-session', '-t', '=' + name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode
        == 0
    )
    if not exists:
        create_session(tm, mode, name, session, cwd, conda, detached)
    elif conda is not None:
        print(
            'Se conserva el entorno de la sesión existente; para cambiarlo cierra esa sesión tras guardar el trabajo.',
            file=sys.stderr,
        )
    if detached:
        print(f'Sesión {name} lista. axiz {mode} {shlex.quote(str(cwd))} para entrar.')
    elif os.getenv('TMUX'):
        tm('switch-client', '-t', session)
    else:
        os.execvp(base[0], base + ['attach-session', '-t', session])


def create_session(tm, mode, name, session, cwd, conda, detached):
    prefix = developer.select_conda(cwd, conda, detached) if mode == 'dev' else ''
    layout = layout_data(mode)
    size = shutil.get_terminal_size((120, 42))
    large = size.columns >= WIDE[0] and size.lines >= WIDE[1]
    created = False
    try:
        first = tm(
            'new-session', '-d', '-s', name, '-n', layout['name'], '-c', str(cwd),
            '-x', str(max(20, size.columns)), '-y', str(max(10, size.lines)),
            '-P', '-F', '#{pane_id}', pane_command(layout['primary'], cwd, prefix),
            capture_output=True,
        )  # fmt: skip
        created = True
        if mode == 'dev':
            add_developer_panes(tm, session, first, cwd, prefix, large)
        for window_name, app in layout['windows']:
            tm(
                'new-window',
                '-d',
                '-t',
                session,
                '-n',
                window_name,
                '-c',
                str(cwd),
                pane_command(app, cwd, prefix),
            )
        tm('select-pane', '-t', first)
    except (OSError, subprocess.CalledProcessError):
        if created:
            with contextlib.suppress(subprocess.CalledProcessError):
                tm('kill-session', '-t', '=' + name)
        raise


def add_developer_panes(tm, session, first, cwd, prefix, large):
    # El contexto vive en opciones de tmux, no en archivos del proyecto ni en la shell global.
    install_dev_keys(tm)
    tm('set-option', '-t', session, '@axiz_mode', 'dev')
    tm('set-option', '-t', session, '@axiz_project', str(cwd))
    tm('set-option', '-t', session, '@axiz_conda', prefix)
    tm('set-option', '-p', '-t', first, '@axiz_role', 'editor')
    if large:
        shell = tm(
            'split-window',
            '-f',
            '-v',
            '-l',
            '25%',
            '-t',
            first,
            '-c',
            str(cwd),
            '-P',
            '-F',
            '#{pane_id}',
            pane_command('shell', cwd, prefix),
            capture_output=True,
        )
        tm('set-option', '-p', '-t', shell, '@axiz_role', 'terminal')
    config = developer.config()
    main, _ = developer.roles(config)
    # show_codex se conserva por compatibilidad con developer.local.json anteriores.
    if (
        not config['roles'].get('open_main', True)
        or not config.get('show_codex', True)
        or not shutil.which(config['agents'][main]['command'][0])
    ):
        return
    if large:
        agent = tm(
            'split-window',
            '-h',
            '-l',
            '40%',
            '-t',
            first,
            '-c',
            str(cwd),
            '-P',
            '-F',
            '#{pane_id}',
            pane_command(main, cwd, prefix),
            capture_output=True,
        )
    else:
        agent = tm(
            'new-window',
            '-d',
            '-t',
            session,
            '-n',
            main,
            '-c',
            str(cwd),
            '-P',
            '-F',
            '#{pane_id}',
            pane_command(main, cwd, prefix),
            capture_output=True,
        )
    try:
        tm('set-option', '-p', '-t', agent, '@axiz_role', main)
    except subprocess.CalledProcessError:
        print(
            f'{main} salió antes de registrar el panel. Puedes reabrirlo con Ctrl+B F1.',
            file=sys.stderr,
        )


def install_dev_keys(tm):
    for key, role in DEV_KEYS.items():
        command = shlex.join([sys.executable, '-B', str(CLI), '_toggle', role])
        command += " '#{session_id}' '#{window_id}' '#{socket_path}'"
        tm('bind-key', key, 'run-shell', command)


def toggle_agent(role, session, window, socket, resume=False):
    """Muestra u oculta un panel moviéndolo entre ventanas; nunca reinicia un proceso vivo."""
    if not re.fullmatch(r'\$\d+', session) or not re.fullmatch(r'@\d+', window):
        raise ValueError('Identificadores tmux inválidos.')
    if not Path(socket).is_absolute() or Path(socket).name != tmux_base()[2]:
        raise ValueError('Este atajo pertenece al servidor AXiZ del tema actual.')
    base = ['tmux', '-S', socket]

    def tm(*args):
        return subprocess.run(
            base + list(args), check=True, text=True, capture_output=True
        ).stdout.rstrip('\n')

    # F1–F3 nombran un puesto; el agente se resuelve con la configuración actual.
    if role in developer.SLOTS:
        role = developer.slot_agent(role)
    elif role in developer.AGENTS:
        developer.role(role)  # error si el agente está desactivado
    if tm('show-options', '-qv', '-t', session, '@axiz_mode') != 'dev':
        raise RuntimeError('Abre primero un espacio Developer (axiz dev).')
    project = tm('show-options', '-qv', '-t', session, '@axiz_project')
    prefix = tm('show-options', '-qv', '-t', session, '@axiz_conda')

    def panes():
        # Columnas: pane_id, window_id, rol, muerto (0/1), nombre de ventana.
        fmt = '#{pane_id}\t#{window_id}\t#{@axiz_role}\t#{pane_dead}\t#{window_name}'
        return [
            line.split('\t')
            for line in tm('list-panes', '-s', '-t', session, '-F', fmt).splitlines()
            if line
        ]

    rows = panes()
    editor = next((r for r in rows if r[2] == 'editor' and r[3] == '0'), None)
    if not editor:
        raise RuntimeError('El editor de esta sesión se cerró. Abre un nuevo espacio Developer.')
    if role in ('agents', 'git'):
        target = next((r for r in rows if r[4] == role), None)
        if not target:
            raise RuntimeError(
                'Ventana cerrada; usa Ctrl+B c y ejecuta la herramienta manualmente.'
            )
        tm('select-window', '-t', editor[1] if window == target[1] else target[1])
        return 0
    existing = next((r for r in rows if r[2] == role), None)
    if existing and existing[3] == '1':
        tm('kill-pane', '-t', existing[0])
        existing = None
    # F1–F3 y F5: si el panel está junto al editor, se oculta en su propia ventana.
    if existing and existing[1] == editor[1] and window == editor[1]:
        tm('break-pane', '-d', '-s', existing[0], '-t', session + ':', '-n', role)
        tm('select-pane', '-t', editor[0])
        return 0
    if existing and existing[1] != editor[1] and window == existing[1]:
        tm('select-window', '-t', editor[1])
        tm('select-pane', '-t', editor[0])
        return 0
    width, height = map(
        int,
        tm('display-message', '-p', '-t', editor[0], '#{window_width} #{window_height}').split(),
    )
    wide = width >= WIDE[0] and height >= WIDE[1]
    # Un solo agente junto al editor; los demás siguen vivos en sus propias ventanas.
    if role in developer.AGENTS:
        for row in panes():
            if row[2] in developer.AGENTS and row[2] != role and row[1] == editor[1]:
                if row[3] == '1':
                    tm('kill-pane', '-t', row[0])
                else:
                    tm('break-pane', '-d', '-s', row[0], '-t', session + ':', '-n', row[2])
    if not existing:
        if role in developer.AGENTS and not shutil.which(
            developer.config()['agents'][role]['command'][0]
        ):
            raise RuntimeError(f'{role} no instalado. Consulta README.')
        pane_name = 'shell' if role == 'terminal' else ('resume-' + role if resume else role)
        target_id = tm(
            'new-window',
            '-d',
            '-t',
            session + ':',
            '-n',
            role,
            '-c',
            project,
            '-P',
            '-F',
            '#{pane_id}',
            pane_command(pane_name, project, prefix),
        )
        tm('set-option', '-p', '-t', target_id, '@axiz_role', role)
        existing = next((r for r in panes() if r[0] == target_id), None)
        if existing is None:
            raise RuntimeError('El cliente se cerró durante el inicio.')
    if wide and existing[1] != editor[1]:
        split = ['-f', '-v', '-l', '25%'] if role == 'terminal' else ['-h', '-l', '40%']
        tm('join-pane', '-d', *split, '-s', existing[0], '-t', editor[0])
    tm('select-window', '-t', tm('display-message', '-p', '-t', existing[0], '#{window_id}'))
    tm('select-pane', '-t', existing[0])
    return 0
