#!/usr/bin/env python3
"""Extract only explicitly allowed regular binaries from checksum-verified assets."""
import argparse
from pathlib import Path, PurePosixPath
import shutil
import stat
import tarfile
import zipfile

ALLOWED = {'lazygit', 'lazydocker', 'yazi', 'ya'}
LIMIT = 200 * 1024 * 1024


def extract(archive, out, names):
    if not set(names) <= ALLOWED or len(names) != len(set(names)):
        raise ValueError('Nombre de binario no permitido')
    out.mkdir(parents=True, exist_ok=True)
    is_zip = archive.suffix == '.zip'
    with (zipfile.ZipFile(archive) if is_zip else tarfile.open(archive, 'r:gz')) as data:
        members = data.infolist() if is_zip else data.getmembers()
        for name in names:
            matches = [m for m in members if PurePosixPath(m.filename if is_zip else m.name).name == name]
            if len(matches) != 1:
                raise ValueError(f'Binario ausente o ambiguo: {name}')
            m = matches[0]
            if is_zip:
                kind = stat.S_IFMT(m.external_attr >> 16)
                regular = not m.is_dir() and kind in (0, stat.S_IFREG)
                size = m.file_size
                source = lambda: data.open(m)
            else:
                regular = m.isfile()
                size = m.size
                source = lambda: data.extractfile(m)
            if not regular or not 0 < size <= LIMIT:
                raise ValueError(f'Entrada no regular o tamaño inválido: {name}')
            # Fixed output filename; archive member paths never determine output paths.
            dest = out / name
            with source() as stream, dest.open('xb') as f:
                shutil.copyfileobj(stream, f)
            dest.chmod(0o755)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('names', nargs='+')
    args = parser.parse_args()
    extract(args.archive, args.out, args.names)
