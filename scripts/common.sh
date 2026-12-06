# shellcheck shell=bash
info() { printf '\n[INFO] %s\n' "$*"; }
warn() { printf '\n[AVISO] %s\n' "$*" >&2; FT_WARNINGS=$((FT_WARNINGS + 1)); }
die() { printf '\n[ERROR] %s\n' "$*" >&2; exit 1; }
cleanup() {
  if [[ -n "$FT_TEMP" && -d "$FT_TEMP" ]]; then
    rm -rf -- "$FT_TEMP"
  fi
}
on_error() {
  local ft_code=$?
  printf '\n[ERROR] La instalacion se detuvo en la linea %s (codigo %s).\n' "$1" "$ft_code" >&2
  if [[ -n "$FT_BACKUP" ]]; then
    printf 'Respaldos e informe parcial: %s\n' "$FT_BACKUP" >&2
  fi
  printf 'Corrige el error anterior y vuelve a ejecutar el mismo archivo.\n' >&2
  exit "$ft_code"
}
fetch() {
  curl --proto '=https' --tlsv1.2 --fail --location --silent --show-error \
    --retry 3 --connect-timeout 20 --max-time 240 --output "$2" "$1"
}

verify_environment() {
  [[ "$EUID" -ne 0 ]] || die 'Ejecuta el archivo como tu usuario normal, SIN sudo.'
  [[ -r /etc/os-release ]] || die 'No se encontro /etc/os-release.'
  # shellcheck disable=SC1091
  source /etc/os-release
  [[ "${ID:-}" == 'fedora' ]] || die 'Este instalador es para Fedora; no cambia otras distribuciones.'
  ft_kernel=$(</proc/sys/kernel/osrelease)
  [[ "${ft_kernel,,}" == *microsoft* ]] || die 'Ejecuta este archivo dentro de tu Fedora en WSL.'
  case "$(uname -m)" in x86_64|aarch64) ;; *) die "Arquitectura no soportada." ;; esac
  command -v sudo >/dev/null || die 'Tu usuario necesita sudo para instalar paquetes de Fedora.'
  command -v dnf >/dev/null || die 'No se encontro DNF.'
  [[ -n "${HOME:-}" && -d "$HOME" && -w "$HOME" ]] || die 'Tu directorio personal no es accesible.'

  ft_user=$(id -un)
  ft_distro=${WSL_DISTRO_NAME:-Fedora}
  ft_config_root=${XDG_CONFIG_HOME:-$HOME/.config}
  ft_state_root=${XDG_STATE_HOME:-$HOME/.local/state}
  ft_data_root=${XDG_DATA_HOME:-$HOME/.local/share}
  for ft_path in "$ft_config_root" "$ft_state_root" "$ft_data_root"; do
    [[ "$ft_path" == /* ]] || die 'Las rutas XDG deben ser absolutas.'
  done
  # Preserve any unrelated command named axiz.
  if [[ -L "$HOME/.local/bin/axiz" ]] || { [[ -e "$HOME/.local/bin/axiz" ]] && ! grep -Fqx '# Managed by axiz-dev-terminal' "$HOME/.local/bin/axiz"; }; then
    die 'Ya existe ~/.local/bin/axiz ajeno al instalador. Respalda o renombra ese archivo antes de continuar.'
  fi
  FT_CONFIG="$ft_config_root/fedora-dev-terminal"
  FT_STATE="$ft_state_root/fedora-dev-terminal"
  FT_FONTS="$ft_data_root/fonts/fedora-dev-terminal"
}

verify_sha256() {
  local expected="$1" file="$2" actual
  actual=$(sha256sum -- "$file") || return 1
  [[ "${actual%% *}" == "$expected" ]]
}
