# shellcheck shell=bash
# Paquetes de los repositorios DNF configurados (nunca COPR, curl | sh ni binarios arbitrarios).

# Base: siempre se instala; un fallo detiene la instalación.
AX_BASE_PACKAGES=(zsh zsh-autosuggestions zsh-syntax-highlighting eza bat fzf zoxide ripgrep fd-find
  git python3 tar gzip xz fontconfig ca-certificates shadow-utils fastfetch tmux btop less
  iproute unzip jq openssh-clients)
# Herramientas de los workspaces disponibles en Fedora. Las ausentes solo generan un aviso.
# lazygit, lazydocker y yazi pueden faltar según la versión: extras.sh usa entonces su release.
# Las rutas /usr/bin/* dejan que DNF elija el paquete que provee el comando en cada versión.
AX_EXTRA_PACKAGES=(lazygit lazydocker yazi atuin neovim gcc make tree-sitter-cli git-delta direnv
  yq gh glow hyperfine /usr/bin/tldr gum k9s helm awscli2 /usr/bin/kubectl ncdu lnav
  /usr/bin/psql /usr/bin/mysql /usr/bin/redis-cli kcat grpcurl httpie nvtop uv go-task ShellCheck)

package_installed() {
  case "$1" in
    /usr/bin/*) [[ -x $1 ]] && return 0 ;;
    lazygit | lazydocker | yazi)
      if command -v "$1" >/dev/null || [[ -x $HOME/.local/bin/$1 ]]; then
        return 0
      fi
      ;;
  esac
  rpm -q --quiet --whatprovides -- "$1" 2>/dev/null
}

missing_packages() {
  local package
  for package in "$@"; do
    if ! package_installed "$package"; then
      printf '%s\n' "$package"
    fi
  done
}

install_packages() {
  local -a base=("${AX_BASE_PACKAGES[@]}") extras=() pending=()
  command -v curl >/dev/null || base+=(/usr/bin/curl)
  mapfile -t pending < <(missing_packages "${base[@]}")
  if [[ ${#pending[@]} -gt 0 ]]; then
    info 'Instalando paquetes base desde los repositorios configurados en Fedora...'
    sudo dnf install -y "${pending[@]}"
  fi
  /usr/bin/python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' ||
    die 'Se requiere Python 3.11 o posterior.'

  if [[ $AX_MINIMAL -eq 0 ]]; then
    extras=("${AX_EXTRA_PACKAGES[@]}")
  elif [[ $AX_WITH_CLIENTS -eq 1 ]]; then
    extras=(uv)
  fi
  mapfile -t pending < <(missing_packages "${extras[@]}")
  [[ ${#pending[@]} -gt 0 ]] || return 0
  info 'Instalando herramientas de los workspaces (segun disponibilidad en DNF)...'
  local package
  # DNF5 admite --skip-unavailable; si falla, se intenta paquete por paquete.
  if ! sudo dnf install -y --skip-unavailable "${pending[@]}"; then
    for package in "${pending[@]}"; do
      package_installed "$package" || sudo dnf install -y "$package" || true
    done
  fi
  for package in "${pending[@]}"; do
    case "$package" in
      lazygit | lazydocker | yazi) ;;
      /usr/bin/*) [[ -x $package ]] || warn "Cliente no disponible en DNF: $package" ;;
      *) rpm -q --quiet --whatprovides "$package" || warn "Paquete no disponible en DNF: $package. Consulta axiz doctor." ;;
    esac
  done
}

# Clientes opcionales de PyPI. Nunca reemplazan comandos ni entornos existentes.
install_optional_clients() {
  [[ $AX_WITH_CLIENTS -eq 1 ]] || return 0
  if ! command -v uv >/dev/null; then
    warn 'uv no disponible: no se instalaron los clientes opcionales.'
    return 0
  fi
  export PATH="$HOME/.local/bin:$PATH"
  local entry cli spec
  for entry in 'harlequin|harlequin[postgres,mysql]' 'posting|posting' 'hf|huggingface_hub' 'pgcli|pgcli' 'mycli|mycli'; do
    cli=${entry%%|*}
    spec=${entry#*|}
    if command -v "$cli" >/dev/null || [[ -e $HOME/.local/bin/$cli || -L $HOME/.local/bin/$cli ]]; then
      continue
    fi
    info "Instalando cliente opcional $cli en un entorno uv aislado..."
    uv tool install "$spec" || warn "Cliente $cli no instalado. Revisa el README."
  done
}
