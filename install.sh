#!/usr/bin/env bash
# Instalador de AXiZ Dev Terminal para Fedora (nativo o WSL). Ejecutar SIN sudo.
set -Eeuo pipefail
AX_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
AX_VERSION=$(<"$AX_ROOT/VERSION")
# shellcheck source=config/versions.sh
source "$AX_ROOT/config/versions.sh"

# Opciones de línea de comandos.
AX_SKIP_WINDOWS=0
AX_KEEP_SHELL=0
AX_MINIMAL=0
AX_WITH_CLIENTS=0
AX_ALIASES='' # 1 con --full o --aliases, 0 con --no-aliases; vacío: preguntar

# Estado compartido por los módulos de scripts/ (MAYÚSCULAS = compartido; minúsculas = local).
AX_WARNINGS=0
AX_TEMP=''
AX_BACKUP=''
AX_USER=''
AX_DISTRO=''
AX_CONFIG=''
AX_STATE=''
AX_FONTS=''
AX_PREVIOUS_SHELL=''
AX_ZSHRC=''
AX_FONTS_READY=0
AX_FONT_STATUS='pendiente'
AX_SHELL_STATUS='sin cambios'
AX_ALIASES_STATUS='sin cambios'
AX_WINDOWS_STATUS='no aplica (sin WSL)'

usage() {
  printf 'Axiz Dev Terminal %s para Fedora (nativo o WSL)\n' "$AX_VERSION"
  cat <<'HELP'

Uso:
  bash install.sh [opciones]

Opciones:
  --full          Instala las herramientas de los workspaces, los clientes
                  opcionales y los alias de terminal sin preguntar.
  --with-clients  Añade Harlequin, Posting, Hugging Face CLI, pgcli y mycli en
                  entornos uv aislados (PyPI).
  --minimal       Solo la base, con Zsh, Starship, fzf, eza, bat, zoxide, ripgrep,
                  fd, Fastfetch, tmux, btop, iproute, unzip, jq y openssh-clients.
  --keep-shell    Conserva la shell de inicio de sesion; Zsh se abre con: zsh
  --aliases       Instala los alias y funciones de terminal (gt:, dk:, kc:...) sin preguntar.
  --no-aliases    No los instala (o los desactiva si ya estaban) sin preguntar.
  --skip-windows  En WSL, no modifica Windows (deja el perfil para instalarlo a mano).
  -h, --help      Muestra esta ayuda y termina sin modificar nada.

Funciona en Fedora y derivados (ID o ID_LIKE=fedora): instalacion nativa, Fedora
WSL, Fedora Remix for WSL, toolbox y distrobox. Requiere x86_64 o aarch64.

Instala desde los repositorios DNF configurados las herramientas de los ocho
workspaces; las ausentes se notifican sin detener la instalacion. LazyGit,
Lazydocker y Yazi se descargan de su release oficial (SHA-256 fijado en
config/versions.sh) si DNF no las ofrece, igual que Starship y la Nerd Font.
axiz doctor separa lo instalado por AXiZ de los clientes externos opcionales.

En WSL, ademas, instala la fuente en Windows y crea el perfil "Axiz Dev" en
Windows Terminal mediante un fragmento JSON, sin cambiar el perfil predeterminado.

Ejecuta SIN sudo: se pedira sudo para DNF y para cambiar tu shell a Zsh.
Los archivos modificados se respaldan y se revierten con: bash uninstall.sh
Repetir el instalador actualiza su configuracion sin duplicarla.
HELP
}

# shellcheck source=scripts/common.sh
source "$AX_ROOT/scripts/common.sh"
# shellcheck source=scripts/backup.sh
source "$AX_ROOT/scripts/backup.sh"
# shellcheck source=scripts/packages.sh
source "$AX_ROOT/scripts/packages.sh"
# shellcheck source=scripts/extras.sh
source "$AX_ROOT/scripts/extras.sh"
# shellcheck source=scripts/prompt.sh
source "$AX_ROOT/scripts/prompt.sh"
# shellcheck source=scripts/shell.sh
source "$AX_ROOT/scripts/shell.sh"
# shellcheck source=scripts/fonts.sh
source "$AX_ROOT/scripts/fonts.sh"
# shellcheck source=scripts/windows.sh
source "$AX_ROOT/scripts/windows.sh"
# shellcheck source=scripts/report.sh
source "$AX_ROOT/scripts/report.sh"

for arg in "$@"; do
  case "$arg" in
    --skip-windows) AX_SKIP_WINDOWS=1 ;;
    --keep-shell) AX_KEEP_SHELL=1 ;;
    --full)
      AX_MINIMAL=0
      AX_WITH_CLIENTS=1
      AX_ALIASES=1
      ;;
    --minimal) AX_MINIMAL=1 ;;
    --with-clients) AX_WITH_CLIENTS=1 ;;
    --aliases) AX_ALIASES=1 ;;
    --no-aliases) AX_ALIASES=0 ;;
    -h | --help)
      usage
      exit 0
      ;;
    *) die "Opcion desconocida: $arg. Consulta --help." ;;
  esac
done

trap cleanup EXIT
trap 'on_error "$LINENO"' ERR
verify_environment
choose_aliases
prepare_backup
info "Axiz Dev $AX_VERSION | ${PRETTY_NAME:-Fedora} | usuario: $AX_USER"
printf 'Respaldos: %s\n' "$AX_BACKUP"
install_packages
install_starship
prepare_extra_tools
validate_prompt
configure_shell
install_optional_clients
install_fonts
if is_wsl; then
  configure_windows
fi
write_report
