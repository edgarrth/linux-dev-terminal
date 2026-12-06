# shellcheck shell=bash
install_starship() {
info 'Preparando Starship...'
export PATH="$HOME/.local/bin:$PATH"
ft_keep_starship=0
if command -v starship >/dev/null && ft_starship_version=$(starship --version 2>/dev/null); then
  if /usr/bin/python3 - "$ft_starship_version" "$FT_STARSHIP_VERSION" <<'PY_STARSHIP_VERSION'
import re, sys
match = re.search(r'\bstarship\s+(\d+)\.(\d+)\.(\d+)', sys.argv[1])
sys.exit(0 if match and tuple(map(int, match.groups())) >= tuple(map(int, sys.argv[2].lstrip('v').split('.'))) else 1)
PY_STARSHIP_VERSION
  then
    ft_keep_starship=1
    printf 'Se conserva Starship existente: %s\n' "$ft_starship_version"
  fi
fi
if [[ "$ft_keep_starship" -eq 0 ]]; then
  local asset expected architecture
  architecture=$(uname -m)
  case "$architecture" in
    x86_64) expected="$FT_STARSHIP_X86_SHA" ;;
    aarch64) expected="$FT_STARSHIP_ARM_SHA" ;;
    *) die "Arquitectura no soportada: $architecture" ;;
  esac
  asset="starship-${architecture}-unknown-linux-musl.tar.gz"
  fetch "https://github.com/starship/starship/releases/download/$FT_STARSHIP_VERSION/$asset" "$FT_TEMP/$asset"
  verify_sha256 "$expected" "$FT_TEMP/$asset" || die 'SHA-256 de Starship no coincide.'
  mkdir -p "$FT_TEMP/starship-bin"
  tar -xzf "$FT_TEMP/$asset" -C "$FT_TEMP/starship-bin" -- starship
  "$FT_TEMP/starship-bin/starship" --version
  [[ ! -d "$HOME/.local/bin/starship" ]] || die "El destino Starship es un directorio."
  if [[ -e "$HOME/.local/bin/starship" || -L "$HOME/.local/bin/starship" ]]; then
    cp -a -- "$HOME/.local/bin/starship" "$FT_BACKUP/starship.before"
  fi
  ft_binary_temp=$(mktemp "$HOME/.local/bin/.starship.XXXXXX")
  install -m 0755 "$FT_TEMP/starship-bin/starship" "$ft_binary_temp"
  # Keep rollback information before replacing the binary (even if it was a symlink).
  if [[ -e "$FT_BACKUP/starship.before" || -L "$FT_BACKUP/starship.before" ]]; then
    printf 'existing\n' > "$FT_BACKUP/starship.action"
  else
    printf 'new\n' > "$FT_BACKUP/starship.action"
  fi
  sha256sum -- "$ft_binary_temp" | cut -d' ' -f1 > "$FT_BACKUP/starship.installed.sha256"
  mv -fT -- "$ft_binary_temp" "$HOME/.local/bin/starship"
  hash -r
fi
command -v starship >/dev/null || die 'No se pudo instalar Starship.'
}

validate_prompt() {
info 'Validando el prompt con Starship antes de cambiar la configuracion...'
if ! (cd "$FT_TEMP" && STARSHIP_CONFIG="$FT_ROOT/config/starship.toml" \
  STARSHIP_CACHE="$FT_TEMP/starship-cache" starship prompt --status 0 \
  > "$FT_TEMP/prompt-preview.txt" 2> "$FT_BACKUP/starship-validation.log"); then
  die "Starship no pudo generar el prompt. Revisa $FT_BACKUP/starship-validation.log"
fi
if rg -qi 'error parsing|unknown key|error in module|failed to parse|invalid format' "$FT_BACKUP/starship-validation.log"; then
  die "Starship encontro un error de configuracion. Revisa $FT_BACKUP/starship-validation.log"
fi
}
