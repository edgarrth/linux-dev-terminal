#!/usr/bin/env python3
"""Actualiza solo recursos propios y un bloque marcado de .zshrc, con manifiesto para rollback."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib

NAME = 'axiz-dev-terminal'
BEGIN = f'# >>> {NAME} >>>'
END = f'# <<< {NAME} <<<'
# Nombre usado hasta la versión 1.3.0: su bloque de .zshrc y sus preferencias se migran.
LEGACY_NAME = 'fedora-dev-terminal'
LAUNCHER_MARK = b'# Managed by axiz-dev-terminal\n'
# Preferencias del usuario: nunca se sobrescriben ni se registran en el manifiesto.
PERSONAL = ('user.toml', 'theme', 'connections.toml', 'developer.local.json')
SKIPPED = PERSONAL + ('lazy-lock.json', 'lazyvim.json', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md')


def zshrc_path():
    marker = '__AXIZ_ZDOTDIR__'
    result = subprocess.run(
        ['/usr/bin/zsh', '-c', f'print -r -- "{marker}${{ZDOTDIR:-$HOME}}"'],
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    matches = [
        line[len(marker) :] for line in result.stdout.splitlines() if line.startswith(marker)
    ]
    if len(matches) != 1 or not Path(matches[0]).is_absolute():
        raise RuntimeError('No se pudo determinar ZDOTDIR. Revisa ~/.zshenv.')
    return Path(matches[0]) / '.zshrc'


def remove_block(text, name):
    """Quita el bloque marcado `name` (si existe); falla si los marcadores están incompletos."""
    begins = list(re.finditer(rf'(?m)^# >>> {re.escape(name)} >>>[ \t]*$', text))
    ends = list(re.finditer(rf'(?m)^# <<< {re.escape(name)} <<<[ \t]*$', text))
    if len(begins) != len(ends) or len(begins) > 1:
        raise ValueError('El bloque gestionado de .zshrc esta incompleto o duplicado.')
    if not begins:
        return text
    start, stop = begins[0].start(), ends[0].end()
    if start >= stop:
        raise ValueError('Los marcadores del bloque gestionado de .zshrc estan invertidos.')
    if text[stop : stop + 1] == '\n':
        stop += 1
    return text[:start] + text[stop:]


def updated_zshrc(original, config_dir):
    # El bloque se coloca al final: el usuario puede haber agregado widgets desde la última instalación.
    text = remove_block(remove_block(original, NAME), LEGACY_NAME).rstrip('\n')
    block = (
        f'{BEGIN}\n'
        f'export AXIZ_DIR={shlex.quote(str(config_dir))}\n'
        'if [[ -r "$AXIZ_DIR/shell.zsh" ]]; then\n'
        '  source "$AXIZ_DIR/shell.zsh"\n'
        'fi\n'
        f'{END}\n'
    )
    return text + ('\n\n' if text else '') + block


def atomic_write(path, content, mode, *, replace=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.axiz-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, mode)
        if replace:
            os.replace(temporary, path)
        else:
            try:
                os.link(temporary, path)
            except FileExistsError:
                pass
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def migrate_preferences(config_dir):
    """Copia (sin borrar el original) las preferencias de una instalación con el nombre anterior."""
    legacy = config_dir.parent / LEGACY_NAME / 'axiz'
    for name in PERSONAL:
        source, target = legacy / name, config_dir / 'axiz' / name
        if source.is_file() and not source.is_symlink() and not target.exists():
            atomic_write(target, source.read_bytes(), 0o600)
            print(f'Preferencia migrada: {target}', file=sys.stderr)


def initialize_compose_env(config_dir):
    # Los volúmenes pueden sobrevivir a la desinstalación. Conserva sus credenciales.
    path = config_dir / 'compose/.env'
    if not path.exists():
        values = (
            f'AXIZ_POSTGRES_PASSWORD={secrets.token_hex(24)}\n'
            f'AXIZ_MONGO_PASSWORD={secrets.token_hex(24)}\n'
            f'AXIZ_MONGOEXPRESS_PASSWORD={secrets.token_hex(24)}\n'
            f'AXIZ_KAFKA_CLUSTER_ID={secrets.token_urlsafe(16)}\n'
        )
        atomic_write(path, values.encode(), 0o600, replace=False)


def set_preference(config_dir, key, value):
    """Guarda `key = true|false` en user.toml conservando el resto del archivo del usuario."""
    path = config_dir / 'axiz/user.toml'
    path = path.resolve() if path.exists() else path
    text = path.read_text(encoding='utf-8') if path.is_file() else ''
    if tomllib.loads(text).get(key) is value:
        return
    line = f'{key} = {"true" if value else "false"}'
    pattern = rf'(?m)^[ \t]*{re.escape(key)}[ \t]*=.*$'
    if re.search(pattern, text):
        text = re.sub(pattern, line, text, count=1)
    else:
        text += ('\n' if text and not text.endswith('\n') else '') + line + '\n'
    tomllib.loads(text)  # No se escribe un user.toml inválido.
    atomic_write(path, text.encode('utf-8'), 0o600)


def validate(resource):
    content = resource.read_bytes()
    if resource.suffix == '.toml':
        tomllib.loads(content.decode('utf-8'))
    elif resource.suffix == '.json':
        json.loads(content)
    elif resource.suffix == '.py':
        compile(content, str(resource), 'exec')
    return content


def resource_files(source):
    for resource in sorted(source.rglob('*')):
        relative = resource.relative_to(source)
        hidden = any(part.startswith('.') for part in relative.parts)
        if (
            resource.is_file()
            and not hidden
            and resource.name not in SKIPPED
            and resource.suffix != '.pyc'
        ):
            yield relative, validate(resource)


def configure(
    config_dir,
    backup_dir,
    resources_dir,
    zshrc,
    bin_dir=None,
    extra_bins=None,
    aliases=None,
    *,
    apps_dir=None,
):
    config_dir = config_dir.absolute()
    repo = resources_dir.parent
    bin_dir = (bin_dir or Path.home() / '.local/bin').absolute()
    apps_dir = (apps_dir or Path.home() / 'Apps').absolute()
    launcher = bin_dir / 'axiz'
    if launcher.is_symlink() or (
        launcher.exists() and (not launcher.is_file() or LAUNCHER_MARK not in launcher.read_bytes())
    ):
        raise ValueError(
            f'Ya existe un comando axiz ajeno al instalador: {launcher}. Renómbralo o respáldalo manualmente.'
        )
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_dir.chmod(0o700)
    if zshrc.is_symlink() and not zshrc.exists():
        raise ValueError(f'Enlace .zshrc sin destino: {zshrc}')
    target = zshrc.resolve()
    updated = updated_zshrc(
        target.read_text(encoding='utf-8') if target.exists() else '', config_dir
    )
    # Archivos de shell (shell.zsh, env.zsh, commands.zsh, dk-clean.sh...) en la raíz de AXIZ_DIR.
    shell_files = sorted((resources_dir / 'zsh').glob('*.*sh'))
    cli = validate(repo / 'bin/axiz')
    # Valida antes de reemplazar cualquier archivo del usuario.
    subprocess.run(['/usr/bin/zsh', '-n'], input=updated.encode(), check=True)
    for script in shell_files:
        interpreter = '/usr/bin/zsh' if script.suffix == '.zsh' else '/usr/bin/bash'
        subprocess.run([interpreter, '-n', str(script)], check=True)
    launcher_data = (
        '#!/usr/bin/env bash\n'
        + LAUNCHER_MARK.decode()
        + 'exec /usr/bin/python3 -B '
        + shlex.quote(str(config_dir / 'axiz/cli.py'))
        + ' "$@"\n'
    ).encode()
    # (destino, contenido, nombre del respaldo, modo si el archivo es nuevo)
    changes = [
        (config_dir / script.name, script.read_bytes(), f'{script.name}.before', 0o600)
        for script in shell_files
    ]
    changes += [
        (config_dir / 'axiz/cli.py', cli, 'axiz-cli.before', 0o600),
        (config_dir / 'VERSION', (repo / 'VERSION').read_bytes(), 'version.before', 0o600),
    ]
    # Todo se copia a almacenamiento persistente: la release extraída puede borrarse tras instalar.
    sources = [
        (resources_dir / name, name) for name in ('axiz', 'fastfetch', 'atuin', 'delta', 'nvim')
    ]
    sources += [(repo / name, name) for name in ('themes', 'layouts')]
    for source, name in sources:
        for relative, content in resource_files(source):
            backup_name = f'{name}/{relative}'.replace('/', '__') + '.before'
            changes.append((config_dir / name / relative, content, backup_name, 0o600))
    for relative, content in resource_files(resources_dir / 'compose'):
        backup_name = f'compose/{relative}'.replace('/', '__') + '.before'
        changes.append((apps_dir / relative, content, backup_name, 0o600))
    for binary in sorted(extra_bins.iterdir()) if extra_bins else []:
        if (
            binary.name not in ('lazygit', 'lazydocker', 'yazi', 'ya')
            or not binary.is_file()
            or binary.is_symlink()
        ):
            raise ValueError(f'Binario extra inválido: {binary}')
        dest = bin_dir / binary.name
        if dest.exists() or dest.is_symlink():
            raise ValueError(f'Destino apareció durante la instalación; no se sobrescribe: {dest}')
        changes.append((dest, binary.read_bytes(), f'extra-{binary.name}.before', 0o755))
    changes += [
        (launcher, launcher_data, 'axiz-launcher.before', 0o755),
        (zshrc, updated.encode('utf-8'), 'zshrc.before', 0o600),
    ]
    manifest = {'zshrc': str(zshrc), 'config_dir': str(config_dir), 'files': []}
    for logical, content, backup_name, default_mode in changes:
        if logical.is_symlink() and not logical.exists():
            raise ValueError(f'Enlace sin destino: {logical}')
        destination = logical.resolve()
        if destination.exists() and destination.read_bytes() == content:
            if logical == launcher and not os.access(destination, os.X_OK):
                raise ValueError(f'El launcher no tiene permisos de ejecución: {logical}')
            continue
        existed = destination.exists()
        mode = stat.S_IMODE(destination.stat().st_mode) if existed else default_mode
        backup = backup_dir / backup_name
        if existed:
            shutil.copy2(destination, backup)
            backup.chmod(0o600)
        manifest['files'].append(
            {
                'logical_path': str(logical),
                'path': str(destination),
                'existed': existed,
                'backup': str(backup) if existed else None,
                'mode': mode,
                'installed_sha256': hashlib.sha256(content).hexdigest(),
                'previous_sha256': hashlib.sha256(backup.read_bytes()).hexdigest()
                if existed
                else None,
            }
        )
        # Registra primero para que un fallo deje información de recuperación.
        atomic_write(
            backup_dir / 'linux-manifest.json',
            json.dumps(manifest, ensure_ascii=False, indent=2).encode(),
            0o600,
        )
        atomic_write(destination, content, mode)
    atomic_write(
        backup_dir / 'linux-manifest.json',
        json.dumps(manifest, ensure_ascii=False, indent=2).encode(),
        0o600,
    )
    migrate_preferences(config_dir)
    initialize_compose_env(config_dir)
    if aliases is not None:
        set_preference(config_dir, 'aliases', aliases)
    print(json.dumps({'zshrc': str(zshrc), 'changed': len(manifest['files'])}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config-dir', type=Path, required=True)
    parser.add_argument('--backup-dir', type=Path, required=True)
    parser.add_argument('--resources-dir', type=Path, required=True)
    parser.add_argument('--zshrc', type=Path)
    parser.add_argument('--bin-dir', type=Path)
    parser.add_argument('--extra-bins', type=Path)
    parser.add_argument(
        '--aliases', choices=['0', '1'], help='Activar alias de terminal (1) o no (0)'
    )
    args = parser.parse_args()
    configure(
        args.config_dir,
        args.backup_dir,
        args.resources_dir,
        args.zshrc or zshrc_path(),
        args.bin_dir,
        args.extra_bins,
        None if args.aliases is None else args.aliases == '1',
    )


if __name__ == '__main__':
    main()
