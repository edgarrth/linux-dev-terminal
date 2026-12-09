# shellcheck shell=bash
# LEEME.txt en el respaldo y resumen final. Las instrucciones de Windows solo aparecen en WSL.
write_report() {
  local font_arg old_shell_arg user_arg
  printf -v font_arg '%q' "$AX_FONTS"
  printf -v old_shell_arg '%q' "$AX_PREVIOUS_SHELL"
  printf -v user_arg '%q' "$AX_USER"
  {
    cat <<END_REPORT
AXIZ DEV TERMINAL $AX_VERSION
Usuario: $AX_USER
Sistema: ${PRETTY_NAME:-Fedora}
Configuracion Zsh: $AX_ZSHRC
Recursos propios: $AX_CONFIG
Fuente: $AX_FONT_STATUS
Shell anterior: $AX_PREVIOUS_SHELL
Shell: $AX_SHELL_STATUS
Alias de terminal: $AX_ALIASES_STATUS (cambia aliases en $AX_CONFIG/axiz/user.toml)
Windows Terminal: $AX_WINDOWS_STATUS

USO
1. Abre una terminal nueva (o ejecuta: zsh) y selecciona la fuente
   JetBrainsMono Nerd Font Mono en tu emulador de terminal para ver los iconos.
2. axiz doctor diagnostica las herramientas; axiz home muestra la bienvenida.
3. axiz abre el menu de los 8 espacios; Alt+0..8 y Alt+M funcionan desde Zsh.
4. axiz ide setup prepara el editor; axiz dev abre un proyecto y Ctrl+B F1/F2/F3
   alterna los clientes de programacion.
5. Ctrl+R busca historial, Ctrl+T archivos y Alt+C carpetas; ll / la / lt listan
   archivos, bat muestra codigo y z / zi saltan a directorios visitados.
END_REPORT
    if is_wsl; then
      cat <<END_WSL

WINDOWS (solo WSL; si la automatizacion no se completo)
Perfil: abre Windows Terminal y selecciona "Axiz Dev (${AX_DISTRO:-Fedora})".
Fuente: abre la carpeta en el Explorador y elige "Instalar" en los cuatro .ttf:
  explorer.exe "\$(wslpath -w $font_arg)"
Perfil manual: copia windows-terminal-fragment.json de este respaldo en
  %LOCALAPPDATA%\\Microsoft\\Windows Terminal\\Fragments\\FedoraWslDev
conservando un solo fragmento por distro/usuario. Si WSL_DISTRO_NAME no estaba
definido, ajusta --distribution con el nombre que muestra: wsl.exe --list --quiet
Para retirar el perfil usa la ruta fragment_path de windows-bridge-result.json.
END_WSL
    fi
    cat <<END_ROLLBACK

RESPALDOS Y REVERSION
Ejecuta bash uninstall.sh desde el repositorio para revertir los cambios gestionados.
linux-manifest.json identifica cada archivo cambiado y su copia anterior (*.before).
Si .zshrc era un enlace simbolico, se conservo el enlace y se respaldo su destino.
Para dejar de cargar AXiZ basta con eliminar el bloque entre
# >>> axiz-dev-terminal >>> y # <<< axiz-dev-terminal <<< de $AX_ZSHRC.
Para volver a la shell anterior:
  sudo usermod --shell $old_shell_arg -- $user_arg

VERSIONES
$(starship --version 2>/dev/null | head -n1)
$(zsh --version)
$(fzf --version)
END_ROLLBACK
  } >"$AX_BACKUP/LEEME.txt"

  info 'Instalacion terminada. Resumen:'
  printf '  Shell: %s\n' "$AX_SHELL_STATUS"
  printf '  Fuente: %s\n' "$AX_FONT_STATUS"
  if is_wsl; then
    printf '  Windows Terminal: %s\n' "$AX_WINDOWS_STATUS"
  fi
  printf '  Configuracion: %s\n' "$AX_CONFIG"
  printf '  Respaldos e instrucciones: %s\n' "$AX_BACKUP"
  if [[ -d ${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal ]]; then
    printf '\nInstalacion anterior detectada en %s: sus preferencias se copiaron.\n' \
      "${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal"
    printf 'Cuando verifiques la nueva instalacion puedes borrar esa carpeta.\n'
  fi
  if is_wsl; then
    printf '\nAbre el perfil "Axiz Dev (%s)" en Windows Terminal, o ejecuta: zsh\n' "${AX_DISTRO:-Fedora}"
  else
    printf '\nAbre una terminal nueva o ejecuta: zsh\n'
  fi
  if [[ $AX_WARNINGS -gt 0 ]]; then
    printf '\nHay %s aviso(s). Consulta los mensajes anteriores y %s/LEEME.txt.\n' "$AX_WARNINGS" "$AX_BACKUP"
  fi
}
