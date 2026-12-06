# shellcheck shell=bash
# Prefer DNF; use known immutable releases only when the requested CLI is absent.
prepare_extra_tools() {
  mkdir -p "$FT_TEMP/extra-bins"
  [[ ${FT_MINIMAL:-0} -eq 0 ]] || return 0
  export PATH="$HOME/.local/bin:$PATH"
  local arch go_arch lg_sha ld_sha ya_sha name url asset expected
  arch=$(uname -m)
  case "$arch" in
    x86_64) go_arch=x86_64; lg_sha=$FT_LAZYGIT_X86_SHA; ld_sha=$FT_LAZYDOCKER_X86_SHA; ya_sha=$FT_YAZI_X86_SHA ;;
    aarch64) go_arch=arm64; lg_sha=$FT_LAZYGIT_ARM_SHA; ld_sha=$FT_LAZYDOCKER_ARM_SHA; ya_sha=$FT_YAZI_ARM_SHA ;;
    *) return 0 ;;
  esac
  for name in lazygit lazydocker yazi; do
    if command -v "$name" >/dev/null; then continue; fi
    if [[ -e "$HOME/.local/bin/$name" || -L "$HOME/.local/bin/$name" ]]; then
      warn "Se conserva destino personal existente: $HOME/.local/bin/$name"
      continue
    fi
    local -a wanted=("$name")
    case "$name" in
      lazygit) asset="lazygit_${FT_LAZYGIT_VERSION}_linux_${go_arch}.tar.gz"; url="https://github.com/jesseduffield/lazygit/releases/download/v${FT_LAZYGIT_VERSION}/$asset"; expected=$lg_sha ;;
      lazydocker) asset="lazydocker_${FT_LAZYDOCKER_VERSION}_Linux_${go_arch}.tar.gz"; url="https://github.com/jesseduffield/lazydocker/releases/download/v${FT_LAZYDOCKER_VERSION}/$asset"; expected=$ld_sha ;;
      yazi) asset="yazi-${arch}-unknown-linux-musl.zip"; url="https://github.com/sxyazi/yazi/releases/download/v${FT_YAZI_VERSION}/$asset"; expected=$ya_sha
        if ! command -v ya >/dev/null && [[ ! -e "$HOME/.local/bin/ya" && ! -L "$HOME/.local/bin/ya" ]]; then wanted+=(ya); fi ;;
    esac
    info "Fallback upstream verificado para $name..."
    if fetch "$url" "$FT_TEMP/$asset" && verify_sha256 "$expected" "$FT_TEMP/$asset" && \
      /usr/bin/python3 "$FT_ROOT/scripts/extract_tools.py" "$FT_TEMP/$asset" "$FT_TEMP/extra-bins" "${wanted[@]}"; then
      printf 'Preparado %s para ~/.local/bin (instalacion registrada en manifiesto).\n' "$name"
    else
      local binary
      for binary in "${wanted[@]}"; do rm -f -- "$FT_TEMP/extra-bins/$binary"; done
      warn "No se pudo obtener o verificar $name. Se conserva el resto de la instalacion."
    fi
  done
}
