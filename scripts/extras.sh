# shellcheck shell=bash
# LazyGit, Lazydocker y Yazi no están en los repositorios oficiales de Fedora. Si faltan, se
# prepara su release oficial con SHA-256 fijado (config/versions.sh); configure_linux.py la instala.
prepare_extra_tools() {
  mkdir -p "$AX_TEMP/extra-bins"
  [[ $AX_MINIMAL -eq 0 ]] || return 0
  export PATH="$HOME/.local/bin:$PATH"
  local arch go_arch name asset url expected binary
  arch=$(uname -m)
  case "$arch" in
    x86_64) go_arch=x86_64 ;;
    aarch64) go_arch=arm64 ;;
    *) return 0 ;;
  esac
  for name in lazygit lazydocker yazi; do
    command -v "$name" >/dev/null && continue
    if [[ -e $HOME/.local/bin/$name || -L $HOME/.local/bin/$name ]]; then
      warn "Se conserva destino personal existente: $HOME/.local/bin/$name"
      continue
    fi
    local -a wanted=("$name")
    case "$name:$arch" in
      lazygit:*)
        asset="lazygit_${AX_LAZYGIT_VERSION}_linux_${go_arch}.tar.gz"
        url="https://github.com/jesseduffield/lazygit/releases/download/v${AX_LAZYGIT_VERSION}/$asset"
        expected=$AX_LAZYGIT_X86_SHA
        [[ $arch == x86_64 ]] || expected=$AX_LAZYGIT_ARM_SHA
        ;;
      lazydocker:*)
        asset="lazydocker_${AX_LAZYDOCKER_VERSION}_Linux_${go_arch}.tar.gz"
        url="https://github.com/jesseduffield/lazydocker/releases/download/v${AX_LAZYDOCKER_VERSION}/$asset"
        expected=$AX_LAZYDOCKER_X86_SHA
        [[ $arch == x86_64 ]] || expected=$AX_LAZYDOCKER_ARM_SHA
        ;;
      yazi:*)
        asset="yazi-${arch}-unknown-linux-musl.zip"
        url="https://github.com/sxyazi/yazi/releases/download/v${AX_YAZI_VERSION}/$asset"
        expected=$AX_YAZI_X86_SHA
        [[ $arch == x86_64 ]] || expected=$AX_YAZI_ARM_SHA
        # ya (gestor de paquetes de Yazi) viene en el mismo archivo.
        if ! command -v ya >/dev/null && [[ ! -e $HOME/.local/bin/ya && ! -L $HOME/.local/bin/ya ]]; then
          wanted+=(ya)
        fi
        ;;
    esac
    info "Descargando release verificada de $name..."
    if fetch "$url" "$AX_TEMP/$asset" && verify_sha256 "$expected" "$AX_TEMP/$asset" &&
      /usr/bin/python3 "$AX_ROOT/scripts/extract_tools.py" "$AX_TEMP/$asset" "$AX_TEMP/extra-bins" "${wanted[@]}"; then
      printf 'Preparado %s para ~/.local/bin (registrado en el manifiesto).\n' "$name"
    else
      for binary in "${wanted[@]}"; do rm -f -- "$AX_TEMP/extra-bins/$binary"; done
      warn "No se pudo obtener o verificar $name. Se conserva el resto de la instalacion."
    fi
  done
}
