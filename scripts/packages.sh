# shellcheck shell=bash
install_packages() {
  sudo -v
  info 'Instalando paquetes base desde los repositorios configurados en Fedora...'
  ft_packages=(zsh zsh-autosuggestions zsh-syntax-highlighting eza bat fzf zoxide
               ripgrep fd-find git python3 tar gzip xz fontconfig ca-certificates shadow-utils
               fastfetch tmux btop)
  if ! command -v curl >/dev/null; then ft_packages+=(/usr/bin/curl); fi
  sudo dnf install -y "${ft_packages[@]}"
  python3 -c 'import sys; assert sys.version_info >= (3, 11), "Se requiere Python 3.11 o posterior"'
  # Only official/configured DNF repositories; do not add COPR, curl-pipe-shell or arbitrary binaries.
  local -a extras=()
  if [[ ${FT_MINIMAL:-0} -eq 0 ]]; then
    extras+=(lazygit atuin neovim yazi git-delta direnv jq yq gh glow hyperfine tealdeer gum lazydocker)
  fi
  if [[ ${FT_WITH_CLOUD:-0} -eq 1 ]]; then extras+=(k9s); fi
  if [[ ${#extras[@]} -gt 0 ]]; then
    info 'Instalando herramientas adicionales (segun disponibilidad en DNF)...'
    # DNF5 supports --skip-unavailable, while older versions may not. Fallback individually.
    if ! sudo dnf install -y --skip-unavailable "${extras[@]}"; then
      for package in "${extras[@]}"; do
        sudo dnf install -y "$package" || warn "Paquete opcional no instalado: $package"
      done
    fi
    for package in "${extras[@]}"; do
      case "$package" in lazygit|lazydocker|yazi) continue ;; esac
      rpm -q --quiet "$package" || warn "Paquete opcional ausente: $package. Consulta axiz doctor."
    done
  fi
}
