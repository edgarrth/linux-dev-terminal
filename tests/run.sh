#!/usr/bin/env bash
# Suite completa: análisis estático, pruebas y smoke de tmux. Las herramientas ausentes se omiten
# con un aviso; en CI (Fedora) están todas instaladas.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
shell_files=(install.sh uninstall.sh scripts/*.sh tests/*.sh config/versions.sh config/zsh/*.sh)

if command -v shellcheck >/dev/null; then
  # -x sigue los módulos cargados con source, donde se declara el estado compartido.
  shellcheck -x --severity=warning install.sh uninstall.sh tests/*.sh config/zsh/*.sh
else
  printf 'AVISO: ShellCheck no disponible; analisis omitido.\n'
fi
if command -v shfmt >/dev/null; then
  shfmt -d "${shell_files[@]}" # Estilo definido en .editorconfig.
else
  printf 'AVISO: shfmt no disponible; formato de shell no verificado.\n'
fi
if command -v ruff >/dev/null; then
  ruff format --check .
  ruff check .
else
  printf 'AVISO: ruff no disponible; formato y lint de Python no verificados.\n'
fi
bash tests/validate.sh
bash tests/tmux-smoke.sh
