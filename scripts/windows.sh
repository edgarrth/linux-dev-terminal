# shellcheck shell=bash
configure_windows() {
info 'Preparando Windows Terminal...'
ft_ps=''
ft_localappdata=''
if [[ "$FT_SKIP_WINDOWS" -eq 0 ]]; then
  if command -v powershell.exe >/dev/null; then
    ft_ps=$(command -v powershell.exe)
  elif [[ -x /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe ]]; then
    ft_ps='/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'
  fi
  if [[ -n "$ft_ps" ]] && command -v wslpath >/dev/null; then
    # Salida UTF-8 para nombres de usuario y rutas con caracteres no ASCII.
    if ft_appdata_win=$("$ft_ps" -NoProfile -NonInteractive -Command \
      '[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false); [Console]::Write($env:LOCALAPPDATA)' 2>"$FT_BACKUP/windows-discovery.log"); then
      ft_appdata_win=${ft_appdata_win//$'\r'/}
      if [[ -n "$ft_appdata_win" ]]; then
        if ft_localappdata=$(wslpath -u "$ft_appdata_win" 2>>"$FT_BACKUP/windows-discovery.log") &&
           [[ -d "$ft_localappdata" ]]; then
          :
        else
          ft_localappdata=''
          warn 'No se pudo acceder a LOCALAPPDATA desde WSL; se preparara el tema para instalacion manual.'
        fi
      fi
    fi
  fi
fi

if [[ -n "$ft_localappdata" && -n "${WSL_DISTRO_NAME:-}" ]]; then
  if /usr/bin/python3 "$FT_ROOT/scripts/windows_bridge.py" --local-appdata "$ft_localappdata" \
    --distro "$ft_distro" --user "$ft_user" --backup-dir "$FT_BACKUP" > "$FT_BACKUP/windows-bridge.stdout.json"; then
    FT_WINDOWS_STATUS='perfil Fedora Dev creado'
  else
    warn 'No se pudo aplicar el perfil a Windows Terminal; se guardo el fragmento JSON para instalarlo manualmente.'
    FT_WINDOWS_STATUS='aplicacion manual pendiente'
  fi
  if [[ "$ft_fonts_ready" -eq 1 ]]; then
    if ft_font_win=$(wslpath -w "$FT_FONTS" 2>>"$FT_BACKUP/windows-discovery.log") &&
       ft_backup_win=$(wslpath -w "$FT_BACKUP" 2>>"$FT_BACKUP/windows-discovery.log") &&
       [[ -n "$ft_font_win" && -n "$ft_backup_win" ]]; then
      ft_font_payload=$(/usr/bin/python3 - "$ft_font_win" "$ft_backup_win" <<'PY_WIN_CONFIG'
import base64, json, sys
print(base64.b64encode(json.dumps({'font_dir': sys.argv[1], 'backup_dir': sys.argv[2]}).encode()).decode())
PY_WIN_CONFIG
      )
      # Reemplaza una entrada anterior para evitar flags /p o /l sobre base64.
      ft_font_wslenv=$(/usr/bin/python3 - "${WSLENV:-}" <<'PY_WIN_ENV'
import sys
parts = [part for part in sys.argv[1].split(':') if part and part.split('/')[0] != 'FEDORA_DEV_WINDOWS_CONFIG']
print(':'.join(parts + ['FEDORA_DEV_WINDOWS_CONFIG']))
PY_WIN_ENV
      )
      if FEDORA_DEV_WINDOWS_CONFIG="$ft_font_payload" \
        WSLENV="$ft_font_wslenv" \
        "$ft_ps" -NoProfile -NonInteractive -Command - < "$FT_ROOT/config/windows/install-font.ps1" \
        > "$FT_BACKUP/windows-font-install.log" 2>&1 &&
        /usr/bin/python3 - "$FT_BACKUP/windows-fonts/complete.json" <<'PY_WIN_VERIFY'
import json, pathlib, sys
try:
    receipt = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    assert receipt['status'] == 'installed'
    assert receipt['font_family'] == 'JetBrainsMono Nerd Font Mono'
    assert receipt['font_count'] == 4 and len(receipt['files']) == 4
    assert all(item.get('verified') is True for item in receipt['files'])
except (OSError, ValueError, KeyError, TypeError, AssertionError):
    sys.exit(1)
PY_WIN_VERIFY
      then
        FT_FONT_STATUS='JetBrainsMono Nerd Font Mono instalada en Fedora y Windows'
      else
        warn "Windows no completo o no pudo verificar la instalacion de fuentes. Detalles: $FT_BACKUP/windows-font-install.log"
        FT_FONT_STATUS='instalada en Fedora; instalacion manual en Windows pendiente'
      fi
    else
      warn 'No se pudieron convertir las rutas de fuentes para Windows; aplica los TTF manualmente.'
      FT_FONT_STATUS='instalada en Fedora; instalacion manual en Windows pendiente'
    fi
  fi
else
  /usr/bin/python3 "$FT_ROOT/scripts/windows_bridge.py" --manual-only --distro "$ft_distro" \
    --user "$ft_user" --backup-dir "$FT_BACKUP" > "$FT_BACKUP/windows-bridge.stdout.json"
  FT_WINDOWS_STATUS='fragmento preparado para instalacion manual'
  if [[ "$FT_SKIP_WINDOWS" -eq 0 ]]; then
    warn 'Windows/PowerShell no es accesible desde esta sesion WSL. La parte Fedora quedo configurada.'
  fi
fi
}
