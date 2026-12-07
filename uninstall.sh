#!/usr/bin/env bash
# Revierte las instalaciones registradas por install.sh. Ejecutar SIN sudo.
set -Eeuo pipefail
AX_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
if [[ ${1:-} == --help || ${1:-} == -h ]]; then
  cat <<'HELP'
Uso: bash uninstall.sh [--latest]
Revierte las instalaciones registradas por este repositorio, de mas nueva a mas antigua.
--latest revierte solo la ultima instalacion pendiente. No elimina paquetes DNF ni fuentes.
Si un archivo fue editado posteriormente, se detiene sin sobrescribirlo.
Ejecutar SIN sudo; se solicita sudo solo si se restaura la shell de inicio.
HELP
  exit 0
fi
[[ $# -eq 0 || ($# -eq 1 && $1 == --latest) ]] || {
  echo 'Consulta --help.' >&2
  exit 2
}
# shellcheck source=scripts/common.sh
source "$AX_ROOT/scripts/common.sh"
check_platform
state_root=${XDG_STATE_HOME:-$HOME/.local/state}
# fedora-dev-terminal: nombre del directorio de estado hasta la versión 1.3.0.
exec /usr/bin/python3 "$AX_ROOT/scripts/rollback.py" \
  --state "$state_root/axiz-dev-terminal" --state "$state_root/fedora-dev-terminal" "$@"
