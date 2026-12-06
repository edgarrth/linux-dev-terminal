# Aceptación manual en Fedora WSL

**Estado inicial: pendiente de ejecutar en una máquina real.** Usa una distribución WSL de prueba o respalda tus dotfiles. No uses un ambiente productivo para probar el rollback por primera vez.

## Antes de ejecutar

- [ ] Confirmar Fedora, arquitectura y usuario: `cat /etc/os-release`, `uname -m`, `id -un`.
- [ ] Confirmar que WSL y Windows Terminal funcionan y que `powershell.exe` y `wslpath` son accesibles.
- [ ] Registrar shell de inicio, `.zshrc` y configuraciones personales; guardar copia aparte.
- [ ] Revisar `config/versions.env` y los archivos fuente; comprobar el SHA-256 del release si aplica.

## Instalación y funcionamiento

- [ ] Ejecutar `bash install.sh --keep-shell --skip-windows`; verificar que no modifica Windows ni la shell de inicio.
- [ ] Ejecutar `zsh` y comprobar prompt de dos líneas sin mensajes de error.
- [ ] Verificar `ll`, `lt`, `bat`, `rg`, `fd`, `fzf`, `z`, `zi`, `Ctrl+R`, `Ctrl+T`, `Alt+C` y sugerencias.
- [ ] Abrir un repositorio Git y un entorno virtual Python, verificar que los módulos aparecen al corresponder; verificar contexto cloud local solo si se dispone de las CLI/configuraciones apropiadas.
- [ ] Ejecutar `bash install.sh` y comprobar la shell de inicio nueva con `getent passwd "$(id -un)"`.
- [ ] Abrir Windows Terminal, seleccionar `Fedora Dev (...)`, verificar fuente, colores, iconos y que abre la distro y usuario correctos.
- [ ] Revisar `LEEME.txt`, manifiestos y recibos de la instalación, incluidos posibles avisos.
- [ ] Repetir instalación y comprobar que el bloque de `.zshrc` no se duplica y el GUID del perfil permanece estable.

## Restauración

- [ ] Ejecutar `bash uninstall.sh --latest` y verificar los cambios de esa ejecución.
- [ ] Ejecutar `bash uninstall.sh` y verificar que se restauran el `.zshrc` y la shell iniciales, y se elimina/restaura el fragmento de Windows según corresponda.
- [ ] Comprobar que se conservan historial, paquetes DNF, fuentes, demás perfiles y archivos personales.
- [ ] En una sesión de prueba, modificar `.zshrc` tras la instalación y verificar que rollback se detiene ante el conflicto sin sobrescribirlo. Revisar manualmente y recuperar.
- [ ] Registrar versión Fedora/WSL/Windows Terminal, arquitectura, fecha, resultado y captura real sin secretos ni rutas sensibles.

## Validaciones efectuadas al preparar el repositorio

- Bash `-n`, lectura de TOML y JSON, 13 pruebas Python (Zsh simulado en la prueba unitaria), ayuda, rechazo de opciones inválidas, generación y extracción del release, SHA-256 y repetibilidad de dos builds: aprobadas en el entorno de generación.
- Zsh real, Bats, ShellCheck, shfmt, ejecución del workflow Fedora y parser PowerShell: pendientes de correr en GitHub Actions o entorno con las herramientas instaladas.
- Interoperabilidad WSL y fuentes de Windows: pendientes de la aceptación manual anterior.
