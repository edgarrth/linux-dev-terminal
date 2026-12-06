#!/usr/bin/env bash
# shellcheck shell=bash
set -Eeuo pipefail
FT_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
FT_VERSION=$(<"$FT_ROOT/VERSION")
# shellcheck source=config/versions.env
source "$FT_ROOT/config/versions.env"
FT_SKIP_WINDOWS=0
FT_KEEP_SHELL=0
FT_WARNINGS=0
FT_TEMP=''
FT_BACKUP=''
FT_FONT_STATUS='pendiente'
FT_WINDOWS_STATUS='pendiente'
FT_SHELL_STATUS='sin cambios'
usage() {
  cat <<'HELP'
Instalador de terminal para Fedora WSL - version 1.0.0

Uso:
  bash install.sh
  bash install.sh --skip-windows
  bash install.sh --keep-shell

Opciones:
  --skip-windows  Configura Fedora y descarga la fuente; no modifica Windows.
  --keep-shell   Conserva la shell de inicio de sesion. El perfil Fedora Dev
                 seguira abriendo Zsh, o puedes iniciarlo con: zsh
  -h, --help     Muestra esta ayuda y termina sin modificar nada.

Instala desde DNF:
  zsh, zsh-autosuggestions, zsh-syntax-highlighting, eza, bat, fzf,
  zoxide, ripgrep, fd-find y dependencias basicas.
Instala Starship (version fijada en config/versions.env) en ~/.local/bin si falta o es anterior a esa version.
Conserva una version igual o posterior que ya tengas disponible.
Configura Catppuccin Mocha, prompt de dos lineas, Git, lenguajes,
entorno virtual, hora y contexto local de AWS/Kubernetes/Terraform.
No instala SDK adicionales (Node.js, Java, Go o Rust) ni CLI cloud.
Python 3 se instala como dependencia del instalador si hace falta.

En Windows, intenta instalar JetBrainsMono Nerd Font Mono para tu usuario
y crear un perfil independiente Fedora Dev mediante un fragmento oficial
de Windows Terminal. Requiere interoperabilidad WSL/PowerShell habilitada.
No instala Windows Terminal ni cambia el perfil predeterminado de esa app.

Ejecuta SIN sudo. Se pedira sudo para DNF y para cambiar tu shell a Zsh.
Los archivos modificados se respaldan con fecha. Repetir el instalador
actualiza su configuracion propia, sin duplicar el bloque de .zshrc.
Al finalizar, abre el perfil Fedora Dev en Windows Terminal.
No es necesario reiniciar WSL ni cerrar sus procesos.
HELP
}
# shellcheck source=scripts/common.sh
source "$FT_ROOT/scripts/common.sh"
# shellcheck source=scripts/backup.sh
source "$FT_ROOT/scripts/backup.sh"
# shellcheck source=scripts/packages.sh
source "$FT_ROOT/scripts/packages.sh"
# shellcheck source=scripts/prompt.sh
source "$FT_ROOT/scripts/prompt.sh"
# shellcheck source=scripts/shell.sh
source "$FT_ROOT/scripts/shell.sh"
# shellcheck source=scripts/fonts.sh
source "$FT_ROOT/scripts/fonts.sh"
# shellcheck source=scripts/windows.sh
source "$FT_ROOT/scripts/windows.sh"
# shellcheck source=scripts/report.sh
source "$FT_ROOT/scripts/report.sh"
trap cleanup EXIT
trap 'on_error "$LINENO"' ERR
for ft_arg in "$@"; do
  case "$ft_arg" in
    --skip-windows) FT_SKIP_WINDOWS=1 ;;
    --keep-shell) FT_KEEP_SHELL=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Opcion desconocida: $ft_arg. Consulta --help." ;;
  esac
done

verify_environment
prepare_backup
info "Fedora Dev $FT_VERSION | ${PRETTY_NAME:-Fedora} | usuario: $ft_user"
printf 'Respaldos: %s\n' "$FT_BACKUP"
install_packages
install_starship
validate_prompt
configure_shell
install_fonts
configure_windows
write_report
