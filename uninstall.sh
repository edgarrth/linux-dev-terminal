#!/usr/bin/env bash
# shellcheck shell=bash
set -Eeuo pipefail
FT_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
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
[[ $# -eq 0 || ( $# -eq 1 && $1 == --latest ) ]] || { echo 'Consulta --help.' >&2; exit 2; }
[[ $EUID -ne 0 ]] || { echo 'Ejecuta sin sudo.' >&2; exit 1; }
# shellcheck disable=SC1091
source /etc/os-release
[[ ${ID:-} == fedora ]] || { echo 'Solo Fedora.' >&2; exit 1; }
ft_kernel=$(</proc/sys/kernel/osrelease)
[[ ${ft_kernel,,} == *microsoft* ]] || { echo 'Solo Fedora WSL.' >&2; exit 1; }
exec /usr/bin/python3 "$FT_ROOT/scripts/rollback.py" --state "${XDG_STATE_HOME:-$HOME/.local/state}/fedora-dev-terminal" "$@"
