# shellcheck shell=bash
# Archivos de AXiZ, bloque de .zshrc y Zsh como shell de inicio.

# Decide al inicio si se activan los alias y funciones de terminal (commands.zsh). La respuesta
# se guarda en user.toml (aliases); al reinstalar se conserva, salvo --aliases o --no-aliases.
choose_aliases() {
  local answer=''
  [[ -z $AX_ALIASES ]] || return 0
  if grep -Eq '^[[:space:]]*aliases[[:space:]]*=' "$AX_CONFIG/axiz/user.toml" 2>/dev/null; then
    AX_ALIASES_STATUS='se conserva la eleccion anterior (aliases en user.toml)'
    return 0
  fi
  if [[ -t 0 ]]; then
    read -r -p 'Instalar los alias y funciones de terminal (gt:, dk:, kc:...)? [s/N] ' answer || true
  fi
  case $answer in
    [sSyY]*) AX_ALIASES=1 ;;
    *) AX_ALIASES=0 ;;
  esac
}

configure_shell() {
  info 'Configurando Zsh, historial, completado, alias y prompt...'
  local -a options=()
  if [[ -n $AX_ALIASES ]]; then
    options=(--aliases "$AX_ALIASES")
    AX_ALIASES_STATUS=$([[ $AX_ALIASES == 1 ]] && echo 'activados' || echo 'no activados')
  fi
  /usr/bin/python3 "$AX_ROOT/scripts/configure_linux.py" --config-dir "$AX_CONFIG" \
    --backup-dir "$AX_BACKUP" --resources-dir "$AX_ROOT/config" \
    --extra-bins "$AX_TEMP/extra-bins" "${options[@]}" >"$AX_BACKUP/linux-result.json"
  AX_ZSHRC=$(/usr/bin/python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["zshrc"])' "$AX_BACKUP/linux-result.json")
  printf 'Configuracion cargada desde: %s\n' "$AX_ZSHRC"

  if [[ $AX_KEEP_SHELL -eq 1 ]]; then
    AX_SHELL_STATUS='shell anterior conservada por --keep-shell'
  elif [[ $AX_PREVIOUS_SHELL == /usr/bin/zsh || $AX_PREVIOUS_SHELL == /bin/zsh ]]; then
    AX_SHELL_STATUS='Zsh ya era la shell predeterminada'
  elif sudo usermod --shell /usr/bin/zsh -- "$AX_USER"; then
    printf '%s\n' /usr/bin/zsh >"$AX_BACKUP/shell.after"
    AX_SHELL_STATUS='Zsh configurado como shell predeterminada'
  else
    warn 'No se pudo cambiar la shell predeterminada. Puedes abrir Zsh con: zsh'
    AX_SHELL_STATUS='cambio pendiente; inicia zsh manualmente'
  fi
}
