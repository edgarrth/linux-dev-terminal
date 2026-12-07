"""Rutas, preferencias y primitivas de terminal compartidas por la CLI y los inspectores."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

# config/axiz en el checkout; <instalación>/axiz una vez instalado.
CONFIG = Path(__file__).resolve().parents[1]
# layouts/, themes/ y VERSION: en la raíz del checkout o junto a axiz/ en la instalación.
RESOURCES = CONFIG.parent if (CONFIG.parent / 'layouts').is_dir() else CONFIG.parents[1]
THEMES = ('axiz-dark', 'catppuccin-mocha', 'tokyo-night')


def settings():
    """settings.toml con los valores de user.toml que tengan el mismo tipo."""
    values = tomllib.loads((CONFIG / 'settings.toml').read_text())
    user = CONFIG / 'user.toml'
    if user.is_file():
        try:
            for key, value in tomllib.loads(user.read_text()).items():
                if key in values and type(value) is type(values[key]):
                    values[key] = value
        except (OSError, ValueError) as err:
            print(f'Axiz: configuración personal inválida: {err}', file=sys.stderr)
    return values


def theme_name():
    try:
        name = (CONFIG / 'theme').read_text().strip()
    except OSError:
        return THEMES[0]
    return name if name in THEMES else THEMES[0]


def color(hexcode, text):
    if not sys.stdout.isatty() or os.getenv('NO_COLOR') is not None:
        return text
    r, g, b = bytes.fromhex(hexcode.lstrip('#'))
    return f'\033[38;2;{r};{g};{b}m{text}\033[0m'


def clean(value):
    return re.sub(
        r'[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]', '', str(value)
    ).replace('\r', '')


def choose(title, entries):
    """Selección por índice: las etiquetas que vienen de APIs remotas nunca se convierten en comandos."""
    entries = list(entries)
    if not entries:
        print('No hay resultados.')
        return None
    lines = [
        f'{i + 1:>4}  {clean(label).replace(chr(10), " ")}' for i, (label, _) in enumerate(entries)
    ]
    if shutil.which('fzf') and sys.stdin.isatty() and sys.stdout.isatty():
        theme = os.getenv('AXIZ_THEME', THEMES[0])
        style = RESOURCES / 'themes' / theme / 'fzf-options.txt'
        # Solo la paleta incluida en el tema; nunca opciones execute/bind arbitrarias.
        palette = ''
        if theme in THEMES and style.is_file():
            palette = next((w for w in style.read_text().split() if w.startswith('--color=')), '')
        env = {
            **os.environ,
            'FZF_DEFAULT_OPTS': '--layout=reverse --border --height=90% ' + palette,
            'FZF_DEFAULT_OPTS_FILE': '',
        }
        p = subprocess.run(
            ['fzf', '--prompt', clean(title) + ' > ', '--no-multi'],
            input='\n'.join(lines) + '\n',
            text=True,
            stdout=subprocess.PIPE,
            env=env,
        )
        if p.returncode:
            return None
        value = p.stdout.strip().split(maxsplit=1)[0] if p.stdout.strip() else ''
    else:
        print('\n' + title + '\n' + '\n'.join(lines))
        try:
            value = input('Número (Enter: volver): ').strip()
        except EOFError:
            return None
    if value.isdecimal() and 1 <= int(value) <= len(entries):
        return entries[int(value) - 1][1]
    return None


def ask(label, default=''):
    try:
        return input(f'{label}' + (f' [{default}]' if default else '') + ': ').strip() or default
    except EOFError:
        return ''


def confirm(message):
    return ask(message + ' [escribe SI]').upper() == 'SI'


def run(args, *, timeout=45, env=None, allow_failure=False):
    if not shutil.which(args[0]):
        raise RuntimeError(f'{args[0]} no instalado; consulta axiz doctor y README.')
    p = subprocess.run(
        args, capture_output=True, text=True, errors='replace', timeout=timeout, env=env
    )
    if p.returncode and not allow_failure:
        # No se repiten los argumentos (pueden contener datos del usuario).
        raise RuntimeError(
            f'{args[0]} devolvió código {p.returncode}. Revisa acceso, permisos y versión de la CLI.'
        )
    return p.stdout


def jsonrun(args, **kwargs):
    return json.loads(run(args, **kwargs))


def launch(args, env=None):
    if not shutil.which(args[0]):
        raise RuntimeError(f'{args[0]} no instalado; consulta el README.')
    return subprocess.call(args, env=env)


def show(data):
    text = clean(
        data
        if isinstance(data, str)
        else json.dumps(data, ensure_ascii=False, indent=2, default=str)
    )
    if shutil.which('less') and sys.stdin.isatty() and sys.stdout.isatty():
        subprocess.run(
            ['less', '-X', '-F'],
            input=text + '\n',
            text=True,
            env={**os.environ, 'LESS': '', 'LESSOPEN': '', 'LESSCLOSE': ''},
        )
    else:
        print(text)


def attempt(fn, *args):
    try:
        return fn(*args)
    except (
        RuntimeError,
        ValueError,
        OSError,
        subprocess.SubprocessError,
        KeyError,
        TypeError,
    ) as err:
        print('AXiZ:', clean(str(err)), file=sys.stderr)
        if sys.stdin.isatty():
            ask('Enter para continuar')
        return None


def profiles(section):
    path = CONFIG / 'connections.toml'
    if not path.is_file():
        return {}
    return tomllib.loads(path.read_text()).get(section, {})


def select_profile(section):
    data = profiles(section)
    if not data:
        print(f'Sin perfiles [{section}]. Configura {CONFIG / "connections.toml"} según README.')
        return None
    key = choose(
        section, [(f'{name} · {p.get("environment", "UNKNOWN")}', name) for name, p in data.items()]
    )
    if key is None:
        return None
    p = data[key]
    if not isinstance(p, dict):
        raise ValueError('Perfil inválido.')
    scope(str(p.get('environment', 'UNKNOWN')), key)
    print(f'Perfil: {clean(key)} | entorno: {clean(p.get("environment", "UNKNOWN"))}')
    return key, p


def safe_arg(value):
    value = str(value)
    if not value or value.startswith('-') or any(ord(c) < 32 for c in value):
        raise ValueError('Argumento vacío o inválido.')
    return value


def is_production(value):
    """Heurística por nombre (production_pattern); no sustituye permisos reales."""
    try:
        return bool(re.search(settings()['production_pattern'], str(value)))
    except re.error:
        return False


def scope(*labels):
    if any(is_production(label) for label in labels):
        msg = 'ATENCIÓN · posible entorno de PRODUCCIÓN · verifica permisos y destino'
        print('\033[1;31m' + msg + '\033[0m' if sys.stdout.isatty() else msg)
