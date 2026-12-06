# shellcheck shell=bash
write_report() {
# Genera ejemplos de recuperacion con argumentos escapados para Bash.
printf -v ft_font_arg '%q' "$FT_FONTS"
printf -v ft_old_shell_arg '%q' "$ft_previous_shell"
printf -v ft_user_arg '%q' "$ft_user"
cat > "$FT_BACKUP/LEEME.txt" <<END_REPORT
AXIZ DEV TERMINAL $FT_VERSION
Usuario: $ft_user
Distribucion WSL: $ft_distro
Configuracion Zsh: $ft_zshrc
Recursos propios: $FT_CONFIG
Fuente descargada: $FT_FONTS
Shell anterior: $ft_previous_shell
Shell: $FT_SHELL_STATUS
Windows Terminal: $FT_WINDOWS_STATUS
Fuente: $FT_FONT_STATUS

USO
1. Abre Windows Terminal y selecciona Axiz Dev ($ft_distro).
2. Si la fuente no aparece, cierra la app al terminar tus sesiones y vuelve a abrirla.
3. Desde una sesion Fedora existente, puedes iniciar Zsh con: zsh
4. ll / la / lt muestran archivos; bat archivo muestra codigo.
5. Ctrl+R busca historial (Atuin si está activo; si no, fzf), Ctrl+T busca archivos, Alt+C busca carpetas.
6. Tras visitar un directorio, z parte-del-nombre vuelve a el; zi es interactivo.
7. axiz abre el menu de 8 espacios; Alt+0..8, Alt+M funcionan desde Zsh.
   axiz doctor diagnostica los paquetes y axiz theme permite elegir temas.
8. Para preparar el editor de desarrollo: axiz ide setup.
   axiz dev abre proyectos; Ctrl+B F1/F2/F3 alterna los clientes de programación.
9. La rama Git aparece dentro de un repositorio. El entorno virtual y los
   lenguajes aparecen cuando corresponda. No se crean datos de ejemplo.

WINDOWS MANUAL (solo si la automatizacion no se completo)
Abre esta carpeta en el Explorador desde Fedora:
  explorer.exe "\$(wslpath -w $ft_font_arg)"
Selecciona los cuatro .ttf y elige Instalar para tu usuario Windows.
Para el perfil, abre desde Win+R:
  %LOCALAPPDATA%\Microsoft\Windows Terminal\Fragments\FedoraWslDev
Crea la carpeta si no existe y copia alli el archivo
windows-terminal-fragment.json de este respaldo, conservando un solo fragmento
para esta distro/usuario. Luego abre Windows Terminal.
Si WSL_DISTRO_NAME no estaba definido, revisa --distribution en el JSON y usa
el nombre exacto que muestra wsl.exe --list --quiet.

RESPALDOS / CAMBIOS
Ejecuta bash uninstall.sh desde el repositorio para revertir los cambios gestionados.
linux-manifest.json identifica cada archivo cambiado y su copia anterior.
zshrc.before existe si habia un .zshrc y fue modificado. Si era un enlace
simbolico, el instalador conserva el enlace y respalda su destino.
Los archivos *.before se crean solo cuando se modifica un archivo existente.
Para dejar de cargar esta configuracion, elimina exclusivamente el bloque
entre # >>> fedora-dev-terminal >>> y # <<< fedora-dev-terminal <<< de $ft_zshrc.
Para volver a la shell anterior, ejecuta como usuario normal:
  sudo usermod --shell $ft_old_shell_arg -- $ft_user_arg
El perfil Axiz Dev sigue abriendo Zsh; para retirarlo usa la ruta fragment_path
de windows-bridge-result.json. No elimines otros perfiles ni toda la carpeta.
La fuente Windows, si se instalo, se administra en Configuracion > Fuentes.

VERSIONES
$(starship --version)
$(zsh --version)
$(fzf --version)
END_REPORT

info 'Instalacion terminada. Resumen:'
printf '  Fedora: Zsh + plugins + Starship + eza + bat + fzf + zoxide + rg + fd + fastfetch + tmux + btop\n'
printf '  Shell: %s\n' "$FT_SHELL_STATUS"
printf '  Windows Terminal: %s\n' "$FT_WINDOWS_STATUS"
printf '  Fuente: %s\n' "$FT_FONT_STATUS"
printf '  Configuracion: %s\n' "$FT_CONFIG"
printf '  Respaldos e instrucciones: %s\n' "$FT_BACKUP"
printf '\nAbre el perfil "Axiz Dev (%s)" en Windows Terminal.\n' "$ft_distro"
printf 'Para probar Zsh en esta pestana, ejecuta: zsh\n'
if [[ "$FT_WARNINGS" -gt 0 ]]; then
  printf '\nHay %s aviso(s). Consulta los mensajes anteriores y %s/LEEME.txt.\n' "$FT_WARNINGS" "$FT_BACKUP"
fi
}
