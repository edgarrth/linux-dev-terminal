#!/usr/bin/env bash
# shellcheck shell=bash
set -Eeuo pipefail
FT_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
FT_VERSION=$(<"$FT_ROOT/VERSION")
# shellcheck source=config/versions.env
source "$FT_ROOT/config/versions.env"
FT_SKIP_WINDOWS=0
FT_KEEP_SHELL=0
FT_MINIMAL=0
FT_WITH_CLOUD=0
FT_WITH_CLIENTS=0
FT_WARNINGS=0
FT_TEMP=''
FT_BACKUP=''
FT_FONT_STATUS='pendiente'
FT_WINDOWS_STATUS='pendiente'
FT_SHELL_STATUS='sin cambios'
usage() {
  printf 'Axiz Dev Terminal para Fedora WSL - version %s\n' "$FT_VERSION"
  cat <<'HELP'

Uso:
  bash install.sh
  bash install.sh --skip-windows
  bash install.sh --keep-shell

Opciones:
  --skip-windows  Configura Fedora y descarga la fuente; no modifica Windows.
  --minimal      Solo herramientas base, Fastfetch, tmux y btop.
  --with-cloud   Compatibilidad: añade clientes cloud si se usa --minimal.
  --with-clients Instala clientes Python adicionales con uv tool (PyPI).
  --keep-shell   Conserva la shell de inicio de sesion. El perfil Axiz Dev
                 seguira abriendo Zsh, o puedes iniciarlo con: zsh
  -h, --help     Muestra esta ayuda y termina sin modificar nada.

Instala desde DNF:
  zsh, zsh-autosuggestions, zsh-syntax-highlighting, eza, bat, fzf,
  zoxide, ripgrep, fd-find, fastfetch, tmux, btop y dependencias basicas.
Por defecto intenta instalar herramientas de los ocho layouts desde DNF.
Los clientes no disponibles se reportan mediante axiz doctor.
--with-clients añade Harlequin, Posting y Hugging Face CLI en entornos uv aislados.
Si faltan LazyGit, Lazydocker o Yazi en DNF, usa releases oficiales con SHA-256 fijado.
Los fallos opcionales generan avisos.
Incluye AXiZ Home, temas, atajos Alt+0..8, menú y ocho workspaces bajo demanda.
Instala Starship (version fijada en config/versions.env) en ~/.local/bin si falta o es anterior a esa version.
Conserva una version igual o posterior que ya tengas disponible.
Configura AXiZ Dark, prompt de dos lineas, Git, lenguajes,
entorno virtual, hora y contexto local de AWS/Kubernetes/Terraform.
Developer: axiz ide setup prepara LazyVim (Neovim >= 0.11.2).
Detecta Conda existente; Codex, Claude, agy y Agent Deck son clientes externos.
No instala runtimes de desarrollo, Docker Engine, clústeres, servidores de BD,
Ollama, vLLM ni modelos de IA.
Python 3 se instala como dependencia del instalador si hace falta.

En Windows, intenta instalar JetBrainsMono Nerd Font Mono para tu usuario
y crear un perfil independiente Axiz Dev mediante un fragmento oficial
de Windows Terminal. Requiere interoperabilidad WSL/PowerShell habilitada.
No instala Windows Terminal ni cambia el perfil predeterminado de esa app.

Ejecuta SIN sudo. Se pedira sudo para DNF y para cambiar tu shell a Zsh.
Los archivos modificados se respaldan con fecha. Repetir el instalador
actualiza su configuracion propia, sin duplicar el bloque de .zshrc.
Al finalizar, abre el perfil Axiz Dev en Windows Terminal.
No es necesario reiniciar WSL ni cerrar sus procesos.
HELP
}
# shellcheck source=scripts/common.sh
source "$FT_ROOT/scripts/common.sh"
# shellcheck source=scripts/backup.sh
source "$FT_ROOT/scripts/backup.sh"
# shellcheck source=scripts/packages.sh
source "$FT_ROOT/scripts/packages.sh"
# shellcheck source=scripts/extras.sh
source "$FT_ROOT/scripts/extras.sh"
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
    --minimal) FT_MINIMAL=1 ;;
    --with-cloud) FT_WITH_CLOUD=1 ;;
    --with-clients) FT_WITH_CLIENTS=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Opcion desconocida: $ft_arg. Consulta --help." ;;
  esac
done

verify_environment
prepare_backup
info "Axiz Dev $FT_VERSION | ${PRETTY_NAME:-Fedora} | usuario: $ft_user"
printf 'Respaldos: %s\n' "$FT_BACKUP"
install_packages
install_starship
prepare_extra_tools
validate_prompt
configure_shell
install_optional_clients
install_fonts
configure_windows
write_report
