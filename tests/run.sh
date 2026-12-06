#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
if command -v shellcheck >/dev/null; then
  shellcheck -x --severity=error install.sh uninstall.sh tests/validate.sh tests/run.sh
else
  printf 'AVISO: ShellCheck no disponible; analisis omitido.\n'
fi
if command -v shfmt >/dev/null; then
  for file in install.sh uninstall.sh scripts/*.sh tests/*.sh; do
    shfmt -ln bash "$file" >/dev/null
  done
else
  printf 'AVISO: shfmt no disponible; analisis omitido.\n'
fi
bash tests/validate.sh
bash tests/tmux-smoke.sh
