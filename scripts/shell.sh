# shellcheck shell=bash
configure_shell() {
info 'Configurando Zsh, historial, completado, alias y prompt...'
/usr/bin/python3 "$FT_ROOT/scripts/configure_linux.py" --config-dir "$FT_CONFIG" \
  --backup-dir "$FT_BACKUP" --resources-dir "$FT_ROOT/config" --extra-bins "$FT_TEMP/extra-bins" > "$FT_BACKUP/linux-result.json"
ft_zshrc=$(/usr/bin/python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["zshrc"])' "$FT_BACKUP/linux-result.json")
printf 'Configuracion cargada desde: %s\n' "$ft_zshrc"

if [[ "$FT_KEEP_SHELL" -eq 0 ]]; then
  if [[ "$ft_previous_shell" == '/usr/bin/zsh' || "$ft_previous_shell" == '/bin/zsh' ]]; then
    FT_SHELL_STATUS='Zsh ya era la shell predeterminada'
  elif sudo usermod --shell /usr/bin/zsh -- "$ft_user"; then
    printf '%s\n' '/usr/bin/zsh' > "$FT_BACKUP/shell.after"
    FT_SHELL_STATUS='Zsh configurado como shell predeterminada'
  else
    warn 'No se pudo cambiar la shell predeterminada. Puedes abrir Zsh con: zsh'
    FT_SHELL_STATUS='cambio pendiente; inicia zsh manualmente'
  fi
else
  FT_SHELL_STATUS='shell anterior conservada por --keep-shell'
fi
}
