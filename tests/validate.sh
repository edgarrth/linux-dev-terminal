#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
for file in install.sh uninstall.sh scripts/*.sh tests/*.sh; do bash -n "$file"; done
if command -v zsh >/dev/null; then
  for file in config/zsh/*.zsh; do zsh -n "$file"; done
else
  printf 'AVISO: zsh no disponible; validacion de sintaxis Zsh omitida.\n'
fi
if command -v luac >/dev/null; then
  luac -p config/nvim/init.lua
elif command -v luac5.4 >/dev/null; then
  luac5.4 -p config/nvim/init.lua
fi
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 bin/axiz --version
python3 bin/axiz help >/dev/null
python3 bin/axiz banner >/dev/null
bash install.sh --help >/dev/null
bash uninstall.sh --help >/dev/null
if bash install.sh --not-valid >/dev/null 2>&1; then
  echo 'Error: opcion desconocida aceptada' >&2
  exit 1
fi
python3 tools/build-release.py
artifact="dist/axiz-dev-terminal-v$(<VERSION).sh"
bash -n "$artifact"
bash "$artifact" --help >/dev/null
bash "$artifact" --uninstall --help >/dev/null
(cd dist && sha256sum -c -- *.sha256)
first=$(sha256sum "$artifact")
python3 tools/build-release.py
[[ $(sha256sum "$artifact") == "$first" ]]
if command -v bats >/dev/null; then bats tests/install.bats; else echo 'AVISO: Bats no instalado; pruebas Bats omitidas.'; fi
