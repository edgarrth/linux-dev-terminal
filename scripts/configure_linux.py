#!/usr/bin/env python3
"""Actualiza solo recursos propios y un bloque marcado de .zshrc."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import subprocess
import tempfile
import tomllib

BEGIN = '# >>> fedora-dev-terminal >>>'
END = '# <<< fedora-dev-terminal <<<'


def zshrc_path():
    marker = '__FEDORA_DEV_ZDOTDIR__'
    result = subprocess.run(
        ['/usr/bin/zsh', '-c', 'print -r -- "__FEDORA_DEV_ZDOTDIR__${ZDOTDIR:-$HOME}"'],
        text=True, capture_output=True, check=True, timeout=15,
    )
    matches = [line[len(marker):] for line in result.stdout.splitlines()
               if line.startswith(marker)]
    if len(matches) != 1 or not Path(matches[0]).is_absolute():
        raise RuntimeError('No se pudo determinar ZDOTDIR. Revisa ~/.zshenv.')
    return Path(matches[0]) / '.zshrc'


def updated_zshrc(original, config_dir):
    begin_matches = list(re.finditer(r'(?m)^' + re.escape(BEGIN) + r'[ \t]*$', original))
    end_matches = list(re.finditer(r'(?m)^' + re.escape(END) + r'[ \t]*$', original))
    if len(begin_matches) != len(end_matches) or len(begin_matches) > 1:
        raise ValueError('El bloque gestionado de .zshrc esta incompleto o duplicado.')
    if begin_matches and begin_matches[0].start() >= end_matches[0].start():
        raise ValueError('Los marcadores del bloque gestionado de .zshrc estan invertidos.')
    block = (f'{BEGIN}\n'
             f'export FEDORA_DEV_TERMINAL_DIR={shlex.quote(str(config_dir))}\n'
             'if [[ -r "$FEDORA_DEV_TERMINAL_DIR/shell.zsh" ]]; then\n'
             '  source "$FEDORA_DEV_TERMINAL_DIR/shell.zsh"\n'
             'fi\n'
             f'{END}')
    if begin_matches:
        # Retira solo nuestro bloque y vuelve a colocarlo al final: el usuario
        # puede haber agregado otros widgets desde la instalacion anterior.
        start = begin_matches[0].start()
        stop = end_matches[0].end()
        if stop < len(original) and original[stop] == '\n':
            stop += 1
        original = original[:start] + original[stop:]
    return original.rstrip('\n') + ('\n\n' if original.rstrip('\n') else '') + block + '\n'


def atomic_write(path, content, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.fedora-dev-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def configure(config_dir, backup_dir, resources_dir, zshrc):
    config_dir = config_dir.absolute()
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_dir.chmod(0o700)
    if zshrc.is_symlink() and not zshrc.exists():
        raise ValueError(f'Enlace .zshrc sin destino: {zshrc}')
    target = zshrc.resolve()
    original = target.read_text(encoding='utf-8') if target.exists() else ''
    updated = updated_zshrc(original, config_dir)
    starship = (resources_dir / 'starship.toml').read_bytes()
    tomllib.loads(starship.decode('utf-8'))
    shell = (resources_dir / 'zsh/fedora-dev.zsh').read_bytes()
    aliases = (resources_dir / 'zsh/aliases.zsh').read_bytes()
    # Valida antes de reemplazar cualquier archivo del usuario.
    subprocess.run(['/usr/bin/zsh', '-n'], input=updated, text=True, check=True)
    subprocess.run(['/usr/bin/zsh', '-n'], input=shell.decode('utf-8'), text=True, check=True)
    subprocess.run(['/usr/bin/zsh', '-n'], input=aliases.decode('utf-8'), text=True, check=True)
    changes = [
        (config_dir / 'starship.toml', starship, 'starship.toml.before'),
        (config_dir / 'aliases.zsh', aliases, 'aliases.zsh.before'),
        (config_dir / 'shell.zsh', shell, 'shell.zsh.before'),
        (zshrc, updated.encode('utf-8'), 'zshrc.before'),
    ]
    manifest = {'zshrc': str(zshrc), 'config_dir': str(config_dir), 'files': []}
    for logical, content, backup_name in changes:
        if logical.is_symlink() and not logical.exists():
            raise ValueError(f'Enlace sin destino: {logical}')
        destination = logical.resolve()
        if destination.exists() and destination.read_bytes() == content:
            continue
        existed = destination.exists()
        mode = stat.S_IMODE(destination.stat().st_mode) if existed else 0o600
        backup = backup_dir / backup_name
        if existed:
            shutil.copy2(destination, backup)
            backup.chmod(0o600)
        record = {
            'logical_path': str(logical), 'path': str(destination),
            'existed': existed, 'backup': str(backup) if existed else None,
            'mode': mode, 'installed_sha256': hashlib.sha256(content).hexdigest(),
            'previous_sha256': hashlib.sha256(backup.read_bytes()).hexdigest() if existed else None,
        }
        manifest['files'].append(record)
        # Registra primero para que un fallo deje informacion de recuperacion.
        atomic_write(backup_dir / 'linux-manifest.json',
                     json.dumps(manifest, ensure_ascii=False, indent=2).encode('utf-8'), 0o600)
        atomic_write(destination, content, mode)
    atomic_write(backup_dir / 'linux-manifest.json',
                 json.dumps(manifest, ensure_ascii=False, indent=2).encode('utf-8'), 0o600)
    print(json.dumps({'zshrc': str(zshrc), 'changed': len(manifest['files'])}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config-dir', type=Path, required=True)
    parser.add_argument('--backup-dir', type=Path, required=True)
    parser.add_argument('--resources-dir', type=Path, required=True)
    parser.add_argument('--zshrc', type=Path)
    args = parser.parse_args()
    configure(args.config_dir, args.backup_dir, args.resources_dir,
              args.zshrc if args.zshrc else zshrc_path())


if __name__ == '__main__':
    main()
