# shellcheck shell=bash
# Solo en WSL: perfil "Axiz Dev" en Windows Terminal y Nerd Font para el usuario de Windows.
# La lógica está en windows_bridge.py; aquí solo se localiza PowerShell y se registra el estado.
configure_windows() {
  info 'Preparando Windows Terminal (WSL)...'
  local bridge=$AX_ROOT/scripts/windows_bridge.py ps=''
  local -a target=(--manual-only)
  if [[ $AX_SKIP_WINDOWS -eq 0 ]]; then
    ps=$(command -v powershell.exe || true)
    if [[ -z $ps && -x /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe ]]; then
      ps=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
    fi
    # Sin nombre de distribución o sin interoperabilidad solo se deja la copia manual.
    if [[ -n $ps && -n $AX_DISTRO ]] && command -v wslpath >/dev/null; then
      target=(--powershell "$ps")
    else
      warn 'Windows/PowerShell no es accesible desde esta sesion WSL. La parte Fedora quedo configurada.'
    fi
  fi
  if /usr/bin/python3 "$bridge" fragment "${target[@]}" --distro "${AX_DISTRO:-Fedora}" \
    --user "$AX_USER" --backup-dir "$AX_BACKUP" >/dev/null; then
    AX_WINDOWS_STATUS='perfil Axiz Dev disponible'
    [[ ${target[0]} == --powershell ]] || AX_WINDOWS_STATUS='fragmento preparado para instalacion manual'
  else
    warn 'No se pudo aplicar el perfil a Windows Terminal; se guardo el fragmento JSON para instalarlo manualmente.'
    AX_WINDOWS_STATUS='aplicacion manual pendiente'
  fi
  [[ ${target[0]} == --powershell && $AX_FONTS_READY -eq 1 ]] || return 0
  if /usr/bin/python3 "$bridge" font --powershell "$ps" --font-dir "$AX_FONTS" --backup-dir "$AX_BACKUP"; then
    AX_FONT_STATUS='instalada en Fedora y en Windows'
  else
    warn "Windows no completo la instalacion de fuentes. Detalles: $AX_BACKUP/windows-font-install.log"
    AX_FONT_STATUS='instalada en Fedora; instalacion manual en Windows pendiente'
  fi
}
