#!/usr/bin/env python3
"""Integración opcional con Windows desde WSL (solo biblioteca estándar).

fragment: crea el perfil "Axiz Dev" de Windows Terminal mediante un fragmento JSON por usuario,
          el mecanismo documentado por Microsoft; no lee ni reescribe settings.json.
font:     instala la Nerd Font para el usuario de Windows con config/windows/install-font.ps1.

Siempre deja en --backup-dir una copia manual del fragmento y un recibo para el rollback.
"""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid

CONFIG = Path(__file__).resolve().parents[1] / 'config/windows'
# Identificadores estables de versiones anteriores: cambiarlos duplicaría el perfil en Windows Terminal.
FRAGMENT_FOLDER = 'FedoraWslDev'
GUID_NAMESPACE = uuid.UUID('f65ddb7e-706b-4499-8a50-40313caf510a')
FONT_FAMILY = 'JetBrainsMono Nerd Font Mono'


def load_json(name):
    return json.loads((CONFIG / name).read_text(encoding='utf-8'))


def make_fragment(distro, username):
    for label, value in (('distro', distro), ('user', username)):
        if not value or any(ord(char) < 32 for char in value):
            raise ValueError('Valor invalido para ' + label)
    # GUID determinista: regenerar el fragmento nunca duplica el perfil.
    guid = '{' + str(uuid.uuid5(GUID_NAMESPACE, f'{FRAGMENT_FOLDER}/{distro}/{username}')) + '}'
    command = [
        'wsl.exe',
        '--distribution',
        distro,
        '--user',
        username,
        '--cd',
        '~',
        '--exec',
        '/usr/bin/zsh',
        '-l',
    ]
    profile = load_json('profile.template.json')
    profile.update(
        {
            'guid': guid,
            'name': f'Axiz Dev ({distro})',
            'commandline': subprocess.list2cmdline(command),
        }
    )
    schemes = [
        load_json(name) for name in ('catppuccin-mocha.json', 'axiz-dark.json', 'tokyo-night.json')
    ]
    return {'profiles': [profile], 'schemes': schemes}


def atomic_write(path, data, *, replace=True):
    """Escribe mediante un temporal hermano; nunca deja un archivo a medio escribir."""
    path = Path(path)
    if path.is_symlink():
        raise RuntimeError('Se omite un fragmento que es enlace simbolico: ' + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.axiz-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if replace:
            os.replace(temporary, path)
        else:
            try:
                os.link(temporary, path)
            except FileExistsError:
                return False
        return True
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def powershell_output(powershell, command):
    script = '[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false); ' + command
    result = subprocess.run(
        [powershell, '-NoProfile', '-NonInteractive', '-Command', script],
        capture_output=True,
        check=True,
        timeout=120,
    )
    return result.stdout.decode('utf-8').replace('\r', '').strip()


def wslpath(option, path):
    return subprocess.run(
        ['wslpath', option, str(path)], capture_output=True, text=True, check=True
    ).stdout.strip()


def discover_local_appdata(powershell):
    path = Path(wslpath('-u', powershell_output(powershell, '[Console]::Write($env:LOCALAPPDATA)')))
    if not path.is_dir():
        raise RuntimeError('LOCALAPPDATA no es un directorio accesible desde WSL.')
    return path


def terminal_detected(local_appdata):
    return any(
        path.exists()
        for path in (
            local_appdata / 'Packages/Microsoft.WindowsTerminal_8wekyb3d8bbwe',
            local_appdata / 'Packages/Microsoft.WindowsTerminalPreview_8wekyb3d8bbwe',
            local_appdata / 'Microsoft/Windows Terminal/settings.json',
        )
    )


def has_profile(path, guid):
    if path.is_symlink() or not path.is_file():
        return False
    try:
        fragment = json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return False
    profiles = fragment.get('profiles') if isinstance(fragment, dict) else None
    return isinstance(profiles, list) and any(
        isinstance(profile, dict) and str(profile.get('guid')).casefold() == guid.casefold()
        for profile in profiles
    )


def install_fragment(args, backup_dir):
    fragment = make_fragment(args.distro, args.user)
    data = (json.dumps(fragment, ensure_ascii=False, indent=4) + '\n').encode('utf-8')
    manual_file = backup_dir / 'windows-terminal-fragment.json'
    atomic_write(manual_file, data)
    profile = fragment['profiles'][0]
    receipt = {
        'status': 'manual',
        'manual_file': str(manual_file),
        'profile_name': profile['name'],
        'profile_guid': profile['guid'],
        'fragment_path': None,
        'previous_backup': None,
        'changed': False,
        'terminal_detected': False,
        'sha256': hashlib.sha256(data).hexdigest(),
    }
    exit_code = 0
    try:
        if args.manual_only:
            receipt['message'] = 'JSON preparado para aplicarlo manualmente en Windows.'
        else:
            local_appdata = (
                Path(args.local_appdata)
                if args.local_appdata
                else discover_local_appdata(args.powershell)
            )
            if not local_appdata.is_absolute() or not local_appdata.is_dir():
                raise RuntimeError('LOCALAPPDATA no es un directorio accesible desde WSL.')
            receipt['terminal_detected'] = terminal_detected(local_appdata)
            target = (
                local_appdata
                / 'Microsoft/Windows Terminal/Fragments'
                / FRAGMENT_FOLDER
                / (profile['guid'].strip('{}') + '.json')
            )
            if target.is_symlink() or (target.exists() and not target.is_file()):
                raise RuntimeError('El fragmento destino no es un archivo regular; se conserva.')
            manual_target = target.with_name(manual_file.name)
            if not target.exists() and has_profile(manual_target, profile['guid']):
                target = manual_target
            receipt['fragment_path'] = str(target)
            if not target.exists():
                receipt['changed'] = atomic_write(target, data, replace=False)
            receipt['status'] = 'installed'
            receipt['message'] = (
                f'Perfil preparado. Abre Windows Terminal y selecciona {profile["name"]}.'
                if receipt['changed']
                else f'Se conserva el perfil existente {profile["name"]}.'
            )
            if not receipt['terminal_detected']:
                receipt['message'] += (
                    ' No se detecto una instalacion estandar; si aun no tienes Windows Terminal, instalalo desde Microsoft Store.'
                )
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        receipt['status'] = 'manual'
        receipt['message'] = f'{error} Usa la copia JSON manual.'
        exit_code = 3
    # El recibo permite un rollback exacto sin tocar otros perfiles.
    atomic_write(
        backup_dir / 'windows-bridge-result.json',
        (json.dumps(receipt, ensure_ascii=False, indent=2) + '\n').encode('utf-8'),
    )
    print(json.dumps(receipt, ensure_ascii=False))
    return exit_code


def install_font(args, backup_dir):
    """Ejecuta install-font.ps1 y verifica su recibo (complete.json) antes de darlo por instalado."""
    payload = {'font_dir': wslpath('-w', args.font_dir), 'backup_dir': wslpath('-w', backup_dir)}
    # WSLENV exporta la variable a powershell.exe; se reemplaza una entrada previa con flags.
    shared = [
        p
        for p in os.environ.get('WSLENV', '').split(':')
        if p and p.split('/')[0] != 'AXIZ_WINDOWS_CONFIG'
    ]
    env = {
        **os.environ,
        'AXIZ_WINDOWS_CONFIG': base64.b64encode(json.dumps(payload).encode()).decode(),
        'WSLENV': ':'.join(shared + ['AXIZ_WINDOWS_CONFIG']),
    }
    script = (CONFIG / 'install-font.ps1').read_text(encoding='utf-8')
    # Windows PowerShell puede dejar bloques multilínea sin ejecutar con -Command -.
    encoded = base64.b64encode(script.encode('utf-16-le')).decode('ascii')
    with (backup_dir / 'windows-font-install.log').open('wb') as log:
        subprocess.run(
            [args.powershell, '-NoProfile', '-NonInteractive', '-EncodedCommand', encoded],
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=600,
        )
    receipt = json.loads(
        (backup_dir / 'windows-fonts/complete.json').read_text(encoding='utf-8-sig')
    )
    files = receipt.get('files', [])
    if not (
        receipt.get('status') == 'installed'
        and receipt.get('font_family') == FONT_FAMILY
        and receipt.get('font_count') == len(files) == 4
        and all(item.get('verified') is True for item in files)
    ):
        raise RuntimeError('El recibo de la fuente de Windows no confirma la instalacion.')
    return 0


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest='command', required=True)
    fragment = sub.add_parser('fragment', help='Perfil de Windows Terminal')
    fragment.add_argument('--distro', required=True)
    fragment.add_argument('--user', required=True)
    fragment.add_argument('--backup-dir', required=True, type=Path)
    target = fragment.add_mutually_exclusive_group(required=True)
    target.add_argument(
        '--manual-only', action='store_true', help='Solo la copia manual en --backup-dir'
    )
    target.add_argument('--powershell', help='powershell.exe para localizar LOCALAPPDATA')
    target.add_argument('--local-appdata', help='LOCALAPPDATA ya convertido con wslpath -u')
    font = sub.add_parser('font', help='Nerd Font para el usuario de Windows')
    font.add_argument('--powershell', required=True)
    font.add_argument('--font-dir', required=True, type=Path)
    font.add_argument('--backup-dir', required=True, type=Path)
    args = parser.parse_args()
    backup_dir = args.backup_dir.expanduser().resolve()
    backup_dir.mkdir(parents=True, exist_ok=True)
    if args.command == 'fragment':
        return install_fragment(args, backup_dir)
    try:
        return install_font(args, backup_dir)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        print(f'Fuente de Windows no instalada: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
