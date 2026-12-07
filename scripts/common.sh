# shellcheck shell=bash
# Utilidades y detección de plataforma compartidas por install.sh y uninstall.sh.

info() { printf '\n[INFO] %s\n' "$*"; }
warn() {
  printf '\n[AVISO] %s\n' "$*" >&2
  AX_WARNINGS=$((${AX_WARNINGS:-0} + 1))
}
die() {
  printf '\n[ERROR] %s\n' "$*" >&2
  exit 1
}

cleanup() {
  if [[ -n ${AX_TEMP:-} && -d $AX_TEMP ]]; then
    rm -rf -- "$AX_TEMP"
  fi
}

on_error() {
  local code=$?
  printf '\n[ERROR] La instalacion se detuvo en la linea %s (codigo %s).\n' "$1" "$code" >&2
  if [[ -n ${AX_BACKUP:-} ]]; then
    printf 'Respaldos e informe parcial: %s\n' "$AX_BACKUP" >&2
  fi
  printf 'Corrige el error anterior y vuelve a ejecutar el mismo archivo.\n' >&2
  exit "$code"
}

fetch() {
  curl --proto '=https' --tlsv1.2 --fail --location --silent --show-error \
    --retry 3 --connect-timeout 20 --max-time 240 --output "$2" "$1"
}

verify_sha256() {
  local expected=$1 file=$2 actual
  actual=$(sha256sum -- "$file") || return 1
  [[ ${actual%% *} == "$expected" ]]
}

# Fedora y derivados que declaran ID_LIKE=fedora (Fedora Remix for WSL, Nobara...).
# RHEL, CentOS, Rocky o Alma también incluyen "fedora" en ID_LIKE, pero no comparten sus repositorios.
is_fedora() {
  [[ ${ID:-} == fedora ]] && return 0
  [[ " ${ID_LIKE:-} " == *' fedora '* && " ${ID_LIKE:-} " != *' rhel '* ]]
}

# WSL no es un requisito: solo habilita la integración opcional con Windows Terminal.
is_wsl() {
  [[ -n ${WSL_DISTRO_NAME:-} ]] || compgen -G '/proc/sys/fs/binfmt_misc/WSLInterop*' >/dev/null
}

# Comprobaciones comunes a la instalación y la desinstalación. Carga /etc/os-release.
check_platform() {
  [[ $EUID -ne 0 ]] || die 'Ejecuta el archivo como tu usuario normal, SIN sudo.'
  [[ -r /etc/os-release ]] || die 'No se encontro /etc/os-release.'
  # shellcheck disable=SC1091
  source /etc/os-release
  is_fedora || die "Se requiere Fedora o una distribucion basada en Fedora (ID=${ID:-desconocido})."
  [[ ! -e /run/ostree-booted ]] ||
    die 'Fedora Atomic (Silverblue, Kinoite...) no admite dnf install: ejecuta el instalador dentro de toolbox o distrobox.'
}

verify_environment() {
  check_platform
  case "$(uname -m)" in x86_64 | aarch64) ;; *) die 'Arquitectura no soportada (x86_64 o aarch64).' ;; esac
  command -v sudo >/dev/null || die 'Tu usuario necesita sudo para instalar paquetes de Fedora.'
  command -v dnf >/dev/null || die 'No se encontro DNF.'
  [[ -n ${HOME:-} && -d $HOME && -w $HOME ]] || die 'Tu directorio personal no es accesible.'

  AX_USER=$(id -un)
  AX_DISTRO=${WSL_DISTRO_NAME:-}
  local config_root=${XDG_CONFIG_HOME:-$HOME/.config}
  local state_root=${XDG_STATE_HOME:-$HOME/.local/state}
  local data_root=${XDG_DATA_HOME:-$HOME/.local/share}
  local path
  for path in "$config_root" "$state_root" "$data_root"; do
    [[ $path == /* ]] || die 'Las rutas XDG deben ser absolutas.'
  done
  # Nunca se reemplaza un comando axiz ajeno al instalador.
  local launcher=$HOME/.local/bin/axiz
  if [[ -L $launcher ]] || { [[ -e $launcher ]] && ! grep -Fqx '# Managed by axiz-dev-terminal' "$launcher"; }; then
    die 'Ya existe ~/.local/bin/axiz ajeno al instalador. Respalda o renombra ese archivo antes de continuar.'
  fi
  AX_CONFIG=$config_root/axiz-dev-terminal
  AX_STATE=$state_root/axiz-dev-terminal
  AX_FONTS=$data_root/fonts/axiz-dev-terminal
}
