#!/usr/bin/env python3
"""Build a reproducible, self-extracting installer from the modular sources."""
import base64
import gzip
import hashlib
import io
from pathlib import Path
import tarfile
import textwrap

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / 'VERSION').read_text().strip()
OUT = ROOT / 'dist'


def build():
    files = [ROOT / 'install.sh', ROOT / 'uninstall.sh', ROOT / 'VERSION',
             ROOT / 'LICENSE']
    for folder in ('scripts', 'config', 'bin', 'layouts', 'themes'):
        files += [p for p in (ROOT / folder).rglob('*') if p.is_file()
                  and '__pycache__' not in p.parts and p.suffix != '.pyc'
                  and not any(part.startswith('.') for part in p.relative_to(ROOT).parts)
                  and p.name not in ('developer.local.json', 'lazy-lock.json', 'lazyvim.json', 'AGENTS.md', 'CLAUDE.md', 'CLAUDE.local.md', 'GEMINI.md')
                  and p.relative_to(ROOT).as_posix() not in ('config/axiz/user.toml', 'config/axiz/theme', 'config/axiz/connections.toml')]
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w', format=tarfile.USTAR_FORMAT) as archive:
        for path in sorted(files):
            data = path.read_bytes()
            info = tarfile.TarInfo(path.relative_to(ROOT).as_posix())
            info.size = len(data)
            info.mode = 0o755 if path.name in ('install.sh', 'uninstall.sh') else 0o644
            info.mtime = 0
            archive.addfile(info, io.BytesIO(data))
    compressed = gzip.compress(buffer.getvalue(), mtime=0)
    payload = '\n'.join(textwrap.wrap(base64.b64encode(compressed).decode('ascii'), width=76))
    sha = hashlib.sha256(compressed).hexdigest()
    prefix = '''#!/usr/bin/env bash
# Axiz Dev Terminal - generated release {version} (do not edit).
# Sources: scripts/, config/, bin/, themes/, layouts/, install.sh, uninstall.sh. MIT license.
set -Eeuo pipefail
umask 077
bundle_dir=$(mktemp -d)
trap 'rm -rf -- "$bundle_dir"' EXIT
base64 -d > "$bundle_dir/payload.tar.gz" <<'FEDORA_DEV_PAYLOAD'
'''.format(version=VERSION)
    suffix = '''\nFEDORA_DEV_PAYLOAD
printf '%s  %s\\n' '{sha}' "$bundle_dir/payload.tar.gz" | sha256sum -c - >/dev/null
mkdir "$bundle_dir/repo"
tar -xzf "$bundle_dir/payload.tar.gz" -C "$bundle_dir/repo"
if [[ ${{1:-}} == --uninstall ]]; then
  shift
  bash "$bundle_dir/repo/uninstall.sh" "$@"
else
  bash "$bundle_dir/repo/install.sh" "$@"
fi
'''.format(sha=sha)
    OUT.mkdir(exist_ok=True)
    output = OUT / f'axiz-dev-terminal-v{VERSION}.sh'
    output.write_text(prefix + payload + suffix, encoding='utf-8', newline='\n')
    output.chmod(0o755)
    (OUT / (output.name + '.sha256')).write_text(f'{hashlib.sha256(output.read_bytes()).hexdigest()}  {output.name}\n')
    print(output)


if __name__ == '__main__':
    build()
