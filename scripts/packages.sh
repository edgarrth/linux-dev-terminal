# shellcheck shell=bash
install_packages() {
  sudo -v
  info 'Instalando paquetes base desde los repositorios configurados en Fedora...'
  ft_packages=(zsh zsh-autosuggestions zsh-syntax-highlighting eza bat fzf zoxide
               ripgrep fd-find git python3 tar gzip xz fontconfig ca-certificates shadow-utils
               fastfetch tmux btop less)
  if ! command -v curl >/dev/null; then ft_packages+=(/usr/bin/curl); fi
  sudo dnf install -y "${ft_packages[@]}"
  /usr/bin/python3 -c 'import sys; assert sys.version_info >= (3, 11), "Se requiere Python 3.11 o posterior"'
  # Only official/configured DNF repositories; do not add COPR, curl-pipe-shell or arbitrary binaries.
  local -a extras=()
  if [[ ${FT_MINIMAL:-0} -eq 0 ]]; then
    extras+=(lazygit atuin neovim gcc make unzip tree-sitter-cli yazi git-delta direnv jq yq gh glow hyperfine tealdeer gum lazydocker
      k9s helm stern awscli2 /usr/bin/kubectl ncdu lnav iproute
      /usr/bin/psql /usr/bin/mysql /usr/bin/redis-cli kcat grpcurl httpie websocat hurl k6 nvtop uv watchexec go-task tflint ShellCheck shfmt)
  fi
  if [[ ${FT_WITH_CLOUD:-0} -eq 1 && ${FT_MINIMAL:-0} -eq 1 ]]; then extras+=(k9s awscli2 /usr/bin/kubectl helm); fi
  if [[ ${#extras[@]} -gt 0 ]]; then
    info 'Instalando herramientas adicionales (segun disponibilidad en DNF)...'
    # DNF5 supports --skip-unavailable, while older versions may not. Fallback individually.
    if ! sudo dnf install -y --skip-unavailable "${extras[@]}"; then
      for package in "${extras[@]}"; do
        sudo dnf install -y "$package" || warn "Paquete opcional no instalado: $package"
      done
    fi
    for package in "${extras[@]}"; do
      case "$package" in
        lazygit|lazydocker|yazi) continue ;;
        /usr/bin/*) [[ -x "$package" ]] || warn "Cliente no disponible: $package"; continue ;;
      esac
      rpm -q --quiet "$package" || warn "Paquete opcional ausente: $package. Consulta axiz doctor."
    done
  fi
}

# PyPI clients are an explicit opt-in. Never overwrite pre-existing commands or tool environments.
install_optional_clients() {
  [[ ${FT_WITH_CLIENTS:-0} -eq 1 ]] || return 0
  if ! command -v uv >/dev/null; then
    warn 'uv no disponible: instala los clientes siguiendo el README.'
    return 0
  fi
  local entry cli spec
  export PATH="$HOME/.local/bin:$PATH"
  for entry in 'harlequin|harlequin[postgres,mysql]' 'posting|posting' 'hf|huggingface_hub' 'pgcli|pgcli' 'mycli|mycli'; do
    cli=${entry%%|*}; spec=${entry#*|}
    if command -v "$cli" >/dev/null || [[ -e "$HOME/.local/bin/$cli" || -L "$HOME/.local/bin/$cli" ]]; then
      continue
    fi
    info "Instalando cliente opcional $cli en entorno uv aislado..."
    uv tool install "$spec" || warn "Cliente $cli no instalado. Revisa el README."
  done
}
