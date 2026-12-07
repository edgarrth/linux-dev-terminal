"""Pantalla Home: banner, inventario local de herramientas y alerta de contexto de producción."""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shutil
import subprocess

from .common import CONFIG, color, is_production, settings
from .workspace import MODES

BANNER_WIDTH = 44


def banner(compact=False):
    width = shutil.get_terminal_size((100, 30)).columns
    if width < 48 or compact:
        print(
            color('cdd6f4', 'AX')
            + color('e5484d', 'i')
            + color('cdd6f4', 'Z')
            + '  |  ENGINEERING WORKSPACE'
        )
        print('Innovation Services S.A.C.')
        return
    try:
        start, end = map(int, settings()['red_columns'])
        if not 0 <= start < end <= BANNER_WIDTH:
            raise ValueError
    except (TypeError, ValueError):
        start, end = 26, 33
    indent = ' ' * max(0, (min(width, 200) - BANNER_WIDTH) // 2)
    for line in (CONFIG / 'banner.txt').read_text().splitlines():
        line = line.ljust(BANNER_WIDTH)
        print(
            indent
            + color('cdd6f4', line[:start])
            + color('e5484d', line[start:end])
            + color('cdd6f4', line[end:])
        )
    print(indent + 'INNOVATION SERVICES S.A.C.'.center(BANNER_WIDTH))
    print(color('cba6f7', 'AXIZ ENGINEERING WORKSPACE'.center(min(width, 200))))
    print('Architecture · Cloud · AI · Platforms'.center(min(width, 200)))


def capture(command, timeout=1.5):
    """Salida corta y saneada de un comando local; cadena vacía si no existe o falla."""
    if not shutil.which(command[0]):
        return ''
    try:
        p = subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired):
        return ''
    return re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', p.stdout.strip())[:160] if p.returncode == 0 else ''


def info(full=False):
    print(color('89b4fa', ' ── SYSTEM ──'), flush=True)
    if shutil.which('fastfetch'):
        cmd = ['fastfetch', '--config', str(CONFIG.parent / 'fastfetch/config.json')]
        if shutil.get_terminal_size((100, 30)).columns < 85:
            cmd += ['--logo', 'none']
        try:
            subprocess.run(cmd, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            print('Fastfetch no disponible en este momento.')
    else:
        print('Fastfetch no instalado. Ejecuta axiz doctor.')
    print(color('89b4fa', ' ── DEV TOOLCHAIN ──'))
    commands = [
        ('Python', ['python3', '--version']),
        ('Git', ['git', '--version']),
        ('Node.js', ['node', '--version']),
        ('Java', ['java', '--version']),
        ('AWS CLI', ['aws', '--version']),
        ('Docker CLI', ['docker', '--version']),
        ('kubectl', ['kubectl', 'version', '--client', '--output=yaml']),
    ]
    if full:
        commands += [
            ('Go', ['go', 'version']),
            ('Rust', ['rustc', '--version']),
            ('Starship', ['starship', '--version']),
            ('Neovim', ['nvim', '--version']),
        ]
    # Solo versiones locales: sin autenticación ni llamadas al daemon Docker.
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda row: capture(row[1], timeout=1.0), commands))
    for (label, _), result in zip(commands, results, strict=True):
        if result:
            print(f'  {label:<10} {result}')
    tools = ('nvim', 'terraform', 'tofu', 'helm', 'hf', 'ollama', 'harlequin', 'posting', 'uv')
    present = [tool for tool in tools if shutil.which(tool)]
    if present:
        print('  ' + ' · '.join(present))


def context_alert():
    """'PROD AWS/K8s' según nombres locales de perfil y contexto; sin llamadas a AWS ni al clúster."""
    profile = os.getenv('AWS_PROFILE') or os.getenv('AWS_DEFAULT_PROFILE') or ''
    kube_files = os.getenv('KUBECONFIG') or str(Path.home() / '.kube/config')
    kube = ''
    if any(Path(x).is_file() for x in kube_files.split(os.pathsep)):
        kube = capture(['kubectl', 'config', 'current-context'], timeout=0.4)
    matches = [
        name for name, value in (('AWS', profile), ('K8s', kube)) if value and is_production(value)
    ]
    return 'PROD ' + '/'.join(matches) if matches else ''


def home():
    cfg = settings()
    size = shutil.get_terminal_size((100, 30))
    if cfg['banner'] and not os.getenv('AXIZ_NO_BANNER'):
        banner()
    if cfg['system_info'] and not os.getenv('AXIZ_NO_INFO') and size.lines >= 28:
        info()
    if cfg['shortcuts']:
        print(color('89b4fa', ' ── ENGINEERING WORKSPACES ──'))
        rows = [
            f'Alt+{i}  {label:<15} axiz {key}'
            for i, (key, (label, _)) in enumerate(MODES.items(), 1)
        ]
        if size.columns >= 80:
            for left, right in zip(rows[::2], rows[1::2], strict=True):
                print('  ' + left.ljust(38) + right)
        else:
            for row in rows:
                print('  ' + row)
        print('  Alt+0  Home            Alt+M  Menu · axiz')
        print()
