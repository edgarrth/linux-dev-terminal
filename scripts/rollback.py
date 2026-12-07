#!/usr/bin/env python3
"""Rollback conservador de los cambios registrados, del más nuevo al más antiguo. No elimina dependencias."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import subprocess
import sys
import tempfile

from configure_linux import atomic_write


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def restore_file(path, installed, previous=None, mode=0o600, previous_hash=None):
    """Restaura solo si el contenido actual coincide con lo instalado o con el estado anterior."""
    if path.is_symlink():
        raise RuntimeError(f'Enlace inesperado; se conserva: {path}')
    before = previous.read_bytes() if previous is not None else None
    if before is not None and previous_hash and digest(before) != previous_hash:
        raise RuntimeError(f'Respaldo modificado: {previous}')
    current = path.read_bytes() if path.exists() else None
    if current == before:
        return  # Ya revertido, o la escritura falló antes de cambiar el archivo.
    if current is None or digest(current) != installed:
        raise RuntimeError(f'Archivo modificado tras la instalacion; se conserva: {path}')
    if before is None:
        path.unlink()
    else:
        atomic_write(path, before, mode)
    print(f'Restaurado: {path}')


def restore_linux(folder):
    manifest = folder / 'linux-manifest.json'
    if not manifest.exists():
        return
    for record in reversed(read_json(manifest)['files']):
        logical = Path(record['logical_path'])
        target = Path(record['path'])
        if logical.resolve() != target:
            raise RuntimeError(f'Cambio el destino del archivo; se conserva: {logical}')
        restore_file(
            target,
            record['installed_sha256'],
            Path(record['backup']) if record['existed'] else None,
            record['mode'],
            record.get('previous_sha256'),
        )


def restore_windows(folder):
    receipt = folder / 'windows-bridge-result.json'
    if not receipt.exists():
        return
    data = read_json(receipt)
    if not data.get('changed') or not data.get('fragment_path'):
        return
    path = Path(data['fragment_path'])
    # Que Windows no esté montado no prueba que el perfil se haya eliminado.
    if not path.parent.is_dir():
        raise RuntimeError(f'Carpeta Windows inaccesible: {path.parent}')
    previous = Path(data['previous_backup']) if data.get('previous_backup') else None
    restore_file(path, data['sha256'], previous, 0o644, data.get('previous_sha256'))


def restore_starship(folder, home):
    action = folder / 'starship.action'
    if not action.exists():
        return
    installed = (folder / 'starship.installed.sha256').read_text().strip()
    path = home / '.local/bin/starship'
    previous = folder / 'starship.before'
    if action.read_text().strip() == 'new':
        restore_file(path, installed)
        return
    if previous.is_symlink():
        if path.is_symlink() and os.readlink(path) == os.readlink(previous):
            return
        if not path.is_file() or path.is_symlink() or digest(path.read_bytes()) != installed:
            raise RuntimeError(f'Binario Starship modificado; se conserva: {path}')
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            temporary = Path(temp) / 'starship'
            temporary.symlink_to(os.readlink(previous))
            os.replace(temporary, path)
        print(f'Restaurado: {path}')
    else:
        restore_file(path, installed, previous, previous.stat().st_mode & 0o777)


def restore_shell(folder, username):
    after = folder / 'shell.after'
    if not after.exists():
        return
    previous = (folder / 'shell.before').read_text().strip()
    current = pwd.getpwnam(username).pw_shell
    if current == previous:
        return
    if current != after.read_text().strip():
        raise RuntimeError('La shell de inicio cambio posteriormente; no se modifica.')
    if not previous.startswith('/') or not Path(previous).is_file():
        raise RuntimeError(f'Shell anterior no disponible: {previous}')
    subprocess.run(['sudo', 'usermod', '--shell', previous, '--', username], check=True)
    print(f'Shell restaurada: {previous}')


def pending(*states):
    """Instalaciones sin revertir de uno o varios directorios de estado, de la más nueva a la más antigua."""
    folders = [p for state in states for p in pending_in(state)]
    return sorted(folders, key=created, reverse=True)


def created(folder):
    marker = folder / 'created-ns'
    return int(marker.read_text()) if marker.exists() else folder.stat().st_mtime_ns


def pending_in(state):
    directory = state / 'backups'
    if not directory.is_dir():
        return []
    return [
        p
        for p in directory.iterdir()
        if p.is_dir()
        and not p.is_symlink()
        and (p / 'repo-version').is_file()
        and not (p / 'rolled-back').exists()
    ]


def rollback(folder, username, home):
    if (folder / 'user.txt').read_text().strip() != username:
        raise RuntimeError(f'Respaldo de otro usuario: {folder}')
    print(f'Revirtiendo: {folder}')
    # Cada paso se puede reintentar; los respaldos se conservan incluso tras revertir.
    restore_windows(folder)
    restore_linux(folder)
    restore_shell(folder, username)
    restore_starship(folder, home)
    atomic_write(folder / 'rolled-back', b'completed\n', 0o600)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state', type=Path, action='append', required=True, help='Repetible')
    parser.add_argument('--latest', action='store_true')
    args = parser.parse_args()
    if not all(state.is_absolute() for state in args.state):
        parser.error('--state debe ser absoluto')
    username = pwd.getpwuid(os.getuid()).pw_name
    home = Path.home()
    folders = pending(*args.state)
    if not folders:
        print('No hay instalaciones pendientes registradas por el repositorio.')
    try:
        for folder in folders[:1] if args.latest else folders:
            rollback(folder, username, home)
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        print(
            f'Rollback detenido: {exc}\nLos respaldos se conservan. Revisa el conflicto antes de reintentar.',
            file=sys.stderr,
        )
        return 1
    print('Paquetes DNF, fuentes Linux/Windows e historial se conservan deliberadamente.')
    print('Reinicia la terminal para cargar la configuracion restaurada.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
