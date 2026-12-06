#!/usr/bin/env python3
"""Add an isolated Windows Terminal fragment from Fedora WSL (stdlib only).

No settings.json parsing or rewriting is necessary: Microsoft documents the
per-user Fragments mechanism for adding profiles and color schemes. A manual
JSON copy and a receipt are always saved under --backup-dir.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import uuid


CONFIG = Path(__file__).resolve().parents[1] / 'config/windows'


def load_json(name):
    return json.loads((CONFIG / name).read_text(encoding='utf-8'))



def make_fragment(distro, username):
    for label, value in (("distro", distro), ("user", username)):
        if not value or any(ord(char) < 32 for char in value):
            raise ValueError("Valor invalido para " + label)
    # Explicit stable GUID: regenerating this file never duplicates a profile.
    guid = "{" + str(uuid.uuid5(
        uuid.UUID("f65ddb7e-706b-4499-8a50-40313caf510a"),
        "FedoraWslDev/" + distro + "/" + username,
    )) + "}"
    profile = load_json('profile.template.json')
    profile.update({
        'guid': guid,
        'name': 'Axiz Dev (' + distro + ')',
        'commandline': subprocess.list2cmdline([
            'wsl.exe', '--distribution', distro, '--user', username,
            '--cd', '~', '--exec', '/usr/bin/zsh', '-l',
        ]),
    })
    return {'profiles': [profile], 'schemes': [load_json(name) for name in ('catppuccin-mocha.json', 'axiz-dark.json', 'tokyo-night.json')]}



_NO_EXPECTATION = object()


def atomic_write(path, data, expected=_NO_EXPECTATION):
    """Write via sibling temp file; never partially truncate an existing file."""
    path = Path(path)
    if path.is_symlink():
        raise RuntimeError("Se omite un fragmento que es enlace simbolico: " + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".fedora-dev-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if expected is not _NO_EXPECTATION:
            current = path.read_bytes() if path.exists() else None
            if current != expected:
                raise RuntimeError("El fragmento cambio durante la instalacion; se conserva sin modificar.")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def terminal_detected(local_appdata):
    return any(path.exists() for path in (
        local_appdata / "Packages/Microsoft.WindowsTerminal_8wekyb3d8bbwe",
        local_appdata / "Packages/Microsoft.WindowsTerminalPreview_8wekyb3d8bbwe",
        local_appdata / "Microsoft/Windows Terminal/settings.json",
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-appdata", help="LOCALAPPDATA convertido con wslpath -u")
    parser.add_argument("--distro", required=True)
    parser.add_argument("--user", required=True)
    parser.add_argument("--backup-dir", required=True)
    parser.add_argument("--manual-only", action="store_true")
    args = parser.parse_args()
    backup_dir = Path(args.backup_dir).expanduser().resolve()
    backup_dir.mkdir(parents=True, exist_ok=True)
    fragment = make_fragment(args.distro, args.user)
    data = (json.dumps(fragment, ensure_ascii=False, indent=4) + "\n").encode("utf-8")
    manual_file = backup_dir / "windows-terminal-fragment.json"
    atomic_write(manual_file, data)
    receipt = {
        "status": "manual", "manual_file": str(manual_file),
        "profile_name": fragment["profiles"][0]["name"],
        "profile_guid": fragment["profiles"][0]["guid"],
        "fragment_path": None, "previous_backup": None,
        "changed": False, "terminal_detected": False,
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    exit_code = 0
    try:
        if args.manual_only or not args.local_appdata:
            receipt["message"] = "JSON preparado para aplicarlo manualmente en Windows."
        else:
            local_appdata = Path(args.local_appdata)
            if not local_appdata.is_absolute() or not local_appdata.is_dir():
                raise RuntimeError("LOCALAPPDATA no es un directorio accesible desde WSL.")
            receipt["terminal_detected"] = terminal_detected(local_appdata)
            filename = fragment["profiles"][0]["guid"].strip("{}") + ".json"
            target = local_appdata / "Microsoft/Windows Terminal/Fragments/FedoraWslDev" / filename
            if target.is_symlink():
                raise RuntimeError("El fragmento destino es un enlace simbolico; se conserva.")
            previous = target.read_bytes() if target.exists() else None
            receipt["fragment_path"] = str(target)
            if previous != data:
                if previous is not None:
                    previous_file = backup_dir / ("windows-terminal-fragment.previous-" + str(time.time_ns()) + ".json")
                    with previous_file.open("xb") as stream:
                        stream.write(previous)
                    receipt["previous_backup"] = str(previous_file)
                    receipt["previous_sha256"] = hashlib.sha256(previous).hexdigest()
                atomic_write(target, data, expected=previous)
                receipt["changed"] = True
            receipt["status"] = "installed"
            receipt["message"] = "Perfil preparado. Abre Windows Terminal y selecciona " + receipt["profile_name"] + "."
            if not receipt["terminal_detected"]:
                receipt["message"] += " No se detecto una instalacion estandar; si aun no tienes Windows Terminal, instalalo desde Microsoft Store."
    except (OSError, RuntimeError, ValueError) as error:
        receipt["status"] = "manual"
        receipt["message"] = str(error) + " Usa la copia JSON manual."
        exit_code = 3
    # Receipt supports exact manual rollback without touching other profiles.
    atomic_write(backup_dir / "windows-bridge-result.json",
                 (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(json.dumps(receipt, ensure_ascii=False))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
