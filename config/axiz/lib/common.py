"""Small terminal primitives shared by the inspectors."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

CONFIG = Path(__file__).resolve().parents[1]


def clean(value):
    return re.sub(r'[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]', '', str(value)).replace('\r', '')


def choose(title, entries):
    """Select by index; labels from remote APIs never become commands."""
    entries = list(entries)
    if not entries:
        print('No hay resultados.'); return None
    lines = [f'{i+1:>4}  {clean(label).replace(chr(10), " ")}' for i, (label, _) in enumerate(entries)]
    if shutil.which('fzf') and sys.stdin.isatty() and sys.stdout.isatty():
        theme = os.getenv('AXIZ_THEME','axiz-dark')
        style = CONFIG.parent/'themes'/theme/'fzf-options.txt' if theme in ('axiz-dark','catppuccin-mocha','tokyo-night') else None
        # Only trusted bundled palette, not arbitrary fzf execute/bind options.
        palette = next((word for word in style.read_text().split() if word.startswith('--color=')), '') if style and style.is_file() else ''
        env = {**os.environ, 'FZF_DEFAULT_OPTS': '--layout=reverse --border --height=90% '+palette, 'FZF_DEFAULT_OPTS_FILE': ''}
        p = subprocess.run(['fzf', '--prompt', clean(title)+' > ', '--no-multi'], input='\n'.join(lines)+'\n', text=True, stdout=subprocess.PIPE, env=env)
        if p.returncode: return None
        value = p.stdout.strip().split(maxsplit=1)[0] if p.stdout.strip() else ''
    else:
        print('\n'+title+'\n'+'\n'.join(lines))
        try: value = input('Número (Enter: volver): ').strip()
        except EOFError: return None
    if value.isdecimal() and 1 <= int(value) <= len(entries): return entries[int(value)-1][1]
    return None


def ask(label, default=''):
    try: return input(f'{label}'+(f' [{default}]' if default else '')+': ').strip() or default
    except EOFError: return ''


def confirm(message):
    return ask(message+' [escribe SI]').upper() == 'SI'


def run(args, *, timeout=45, env=None, allow_failure=False):
    if not shutil.which(args[0]): raise RuntimeError(f'{args[0]} no instalado; consulta axiz doctor y README.')
    p = subprocess.run(args, capture_output=True, text=True, errors='replace', timeout=timeout, env=env)
    if p.returncode and not allow_failure:
        # Avoid echoing command arguments (may contain user-provided data).
        raise RuntimeError(f'{args[0]} devolvió código {p.returncode}. Revisa acceso, permisos y versión de la CLI.')
    return p.stdout


def jsonrun(args, **kwargs):
    return json.loads(run(args, **kwargs))


def launch(args, env=None):
    if not shutil.which(args[0]): raise RuntimeError(f'{args[0]} no instalado; consulta el README.')
    return subprocess.call(args, env=env)


def show(data):
    text = clean(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=2, default=str))
    if shutil.which('less') and sys.stdin.isatty() and sys.stdout.isatty():
        subprocess.run(['less', '-X', '-F'], input=text+'\n', text=True, env={**os.environ, 'LESS': '', 'LESSOPEN': '', 'LESSCLOSE': ''})
    else: print(text)


def attempt(fn, *args):
    try: return fn(*args)
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError, KeyError, TypeError) as err:
        print('AXiZ:', clean(str(err)), file=sys.stderr)
        if sys.stdin.isatty(): ask('Enter para continuar')
        return None


def profiles(section):
    path = CONFIG / 'connections.toml'
    if not path.is_file(): return {}
    return tomllib.loads(path.read_text()).get(section, {})


def select_profile(section):
    data = profiles(section)
    if not data:
        print(f'Sin perfiles [{section}]. Configura {CONFIG / "connections.toml"} según README.'); return None
    key = choose(section, [(f'{name} · {p.get("environment", "UNKNOWN")}', name) for name,p in data.items()])
    if key is None: return None
    p = data[key]
    if not isinstance(p,dict): raise ValueError('Perfil inválido.')
    scope(str(p.get('environment','UNKNOWN')),key)
    print(f'Perfil: {clean(key)} | entorno: {clean(p.get("environment", "UNKNOWN"))}')
    return key, p


def safe_arg(value):
    value = str(value)
    if not value or value.startswith('-') or any(ord(c)<32 for c in value): raise ValueError('Argumento vacío o inválido.')
    return value


def scope(*labels):
    pattern=r'(?i)(^|[^a-z0-9])(prod|production|prd)([^a-z0-9]|$)'
    if any(re.search(pattern,str(label)) for label in labels):
        msg='ATENCIÓN · posible entorno de PRODUCCIÓN · verifica permisos y destino'
        print('\033[1;31m'+msg+'\033[0m' if sys.stdout.isatty() else msg)
