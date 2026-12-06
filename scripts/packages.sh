# shellcheck shell=bash
install_packages() {
  sudo -v
  info 'Instalando paquetes desde los repositorios configurados en Fedora...'
  ft_packages=(zsh zsh-autosuggestions zsh-syntax-highlighting eza bat fzf zoxide
               ripgrep fd-find git python3 tar gzip xz fontconfig ca-certificates shadow-utils)
  # Fedora puede traer curl-minimal; conserva ese proveedor si ya existe.
  if ! command -v curl >/dev/null; then
    ft_packages+=(/usr/bin/curl)
  fi
  sudo dnf install -y "${ft_packages[@]}"
  python3 -c 'import sys; assert sys.version_info >= (3, 11), "Se requiere Python 3.11 o posterior"'
}
