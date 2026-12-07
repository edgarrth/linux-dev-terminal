import os
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

archive_path, destination, backup = map(Path, sys.argv[1:])
names = [
    'JetBrainsMonoNerdFontMono-' + style + '.ttf'
    for style in ('Regular', 'Bold', 'Italic', 'BoldItalic')
]
with tarfile.open(archive_path, 'r:xz') as archive:
    # Solo bytes de los cuatro archivos esperados: sin extractall ni symlinks.
    candidates = {
        Path(m.name).name: m
        for m in archive.getmembers()
        if m.isfile() and Path(m.name).name in names
    }
    if set(candidates) != set(names):
        raise RuntimeError('El paquete descargado no contiene las cuatro fuentes esperadas.')
    payloads = {}
    for name in names:
        member = candidates[name]
        if member.size > 20_000_000:
            raise RuntimeError('Tamano inesperado de una fuente.')
        with archive.extractfile(member) as stream:
            data = stream.read()
        if data[:4] not in (b'\x00\x01\x00\x00', b'OTTO', b'true'):
            raise RuntimeError('El archivo descargado no parece una fuente TTF/OpenType.')
        payloads[name] = data
    for name, data in payloads.items():
        target = destination / name
        if target.is_symlink():
            raise RuntimeError('La fuente destino es un enlace simbolico: ' + str(target))
        if target.exists() and target.read_bytes() == data:
            continue
        if target.exists():
            font_backup = backup / 'linux-fonts'
            font_backup.mkdir(exist_ok=True)
            shutil.copy2(target, font_backup / name)
        fd, temporary = tempfile.mkstemp(prefix='.font-', dir=destination)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(data)
            os.chmod(temporary, 0o644)
            os.replace(temporary, target)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
