# shellcheck shell=bash
# Archivos de AXiZ, bloque de .zshrc y Zsh como shell de inicio.
configure_shell() {
  info 'Configurando Zsh, historial, completado, alias y prompt...'
  /usr/bin/python3 "$AX_ROOT/scripts/configure_linux.py" --config-dir "$AX_CONFIG" \
    --backup-dir "$AX_BACKUP" --resources-dir "$AX_ROOT/config" \
    --extra-bins "$AX_TEMP/extra-bins" >"$AX_BACKUP/linux-result.json"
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
