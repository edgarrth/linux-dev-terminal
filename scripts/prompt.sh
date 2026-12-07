# shellcheck shell=bash
# Starship: se conserva una versión igual o posterior; si no, release verificada en ~/.local/bin.
install_starship() {
  info 'Preparando Starship...'
  export PATH="$HOME/.local/bin:$PATH"
  local want=${AX_STARSHIP_VERSION#v} have=''
  if command -v starship >/dev/null; then
    have=$(starship --version 2>/dev/null | awk 'NR == 1 { print $2 }')
  fi
  if [[ -n $have && $(printf '%s\n%s\n' "$want" "$have" | sort -V | head -n1) == "$want" ]]; then
    printf 'Se conserva Starship existente: %s\n' "$have"
    return 0
  fi
  local arch expected asset target=$HOME/.local/bin/starship temporary
  arch=$(uname -m)
  case "$arch" in
    x86_64) expected=$AX_STARSHIP_X86_SHA ;;
    aarch64) expected=$AX_STARSHIP_ARM_SHA ;;
    *) die "Arquitectura no soportada: $arch" ;;
  esac
  asset="starship-${arch}-unknown-linux-musl.tar.gz"
  fetch "https://github.com/starship/starship/releases/download/$AX_STARSHIP_VERSION/$asset" "$AX_TEMP/$asset"
  verify_sha256 "$expected" "$AX_TEMP/$asset" || die 'SHA-256 de Starship no coincide.'
  mkdir -p "$AX_TEMP/starship-bin"
  tar -xzf "$AX_TEMP/$asset" -C "$AX_TEMP/starship-bin" -- starship
  "$AX_TEMP/starship-bin/starship" --version
  [[ ! -d $target ]] || die 'El destino de Starship es un directorio.'
  # Información de rollback antes de reemplazar el binario (aunque sea un enlace).
  if [[ -e $target || -L $target ]]; then
    cp -a -- "$target" "$AX_BACKUP/starship.before"
    printf 'existing\n' >"$AX_BACKUP/starship.action"
  else
    printf 'new\n' >"$AX_BACKUP/starship.action"
  fi
  temporary=$(mktemp "$HOME/.local/bin/.starship.XXXXXX")
  install -m 0755 "$AX_TEMP/starship-bin/starship" "$temporary"
  sha256sum -- "$temporary" | cut -d' ' -f1 >"$AX_BACKUP/starship.installed.sha256"
  mv -fT -- "$temporary" "$target"
  hash -r
  command -v starship >/dev/null || die 'No se pudo instalar Starship.'
}

# Genera un prompt de prueba con el tema por defecto antes de modificar la configuración.
validate_prompt() {
  info 'Validando el prompt con Starship antes de cambiar la configuracion...'
  local log=$AX_BACKUP/starship-validation.log
  if ! (cd "$AX_TEMP" && STARSHIP_CONFIG="$AX_ROOT/themes/axiz-dark/starship.toml" \
    STARSHIP_CACHE="$AX_TEMP/starship-cache" starship prompt --status 0 >/dev/null 2>"$log"); then
    die "Starship no pudo generar el prompt. Revisa $log"
  fi
  if grep -Eqi 'error parsing|unknown key|error in module|failed to parse|invalid format' "$log"; then
    die "Starship encontro un error de configuracion. Revisa $log"
  fi
}
