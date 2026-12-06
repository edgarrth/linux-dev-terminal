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
- [ ] Abrir Windows Terminal, seleccionar `Axiz Dev (...)`, verificar fuente, colores, iconos y que abre la distro y usuario correctos.
- [ ] Revisar `LEEME.txt`, manifiestos y recibos de la instalación, incluidos posibles avisos.
- [ ] Repetir instalación y comprobar que el bloque de `.zshrc` no se duplica y el GUID del perfil permanece estable.

## Validación Axiz v1.1.0

- [ ] Ejecutar `axiz doctor`, resolver avisos de paquetes y comprobar `axiz --version`.
- [ ] Abrir una pestaña nueva: comprobar logo Braille con i roja, Fastfetch y prompt. Comprobar también que no aparece en panes tmux ni ejecución no interactiva.
- [ ] Comprobar `axiz theme axiz-dark`, `exec zsh`, volver a Mocha y elegir el esquema Windows; verificar que no duplica perfiles de v1.0.0.
- [ ] Probar `axiz workspace` en una ventana amplia y una pequeña; comprobar el banner dedicado (si hay espacio), Git, btop, shell y ventanas adicionales. Detach y repetir desde el mismo directorio.
- [ ] Probar `axiz dev`, `axiz cloud`, `axiz ops`, `axiz git`, `axiz monitor`, `axiz files` y `axiz delta diff` en un repositorio de prueba.
- [ ] Verificar que `axiz cloud`/`axiz ops` no conectan sin `--live`; probar `--live` únicamente en un entorno de pruebas autorizado.
- [ ] Verificar Atuin (`Ctrl+R`), fzf (`Ctrl+T`, `Alt+C`), y que auto-sync y update-check están deshabilitados para el perfil Axiz.
- [ ] Probar `direnv` en un proyecto desechable; comprobar que el hook es opt-in y `.envrc` requiere aprobación expresa.
- [ ] Probar `AWS_PROFILE=demo-prod axiz context-alert` sin credenciales y confirmar el aviso; no utilizar perfiles productivos para esta prueba.
- [ ] Probar instalación y rollback desde el release autocontenido; comprobar que los archivos persistentes no dependen del checkout temporal.

## Restauración

- [ ] Ejecutar `bash uninstall.sh --latest` y verificar los cambios de esa ejecución.
- [ ] Ejecutar `bash uninstall.sh` y verificar que se restauran el `.zshrc` y la shell iniciales, y se elimina/restaura el fragmento de Windows según corresponda.
- [ ] Comprobar que se conservan historial, paquetes DNF, fuentes, demás perfiles y archivos personales.
- [ ] En una sesión de prueba, modificar `.zshrc` tras la instalación y verificar que rollback se detiene ante el conflicto sin sobrescribirlo. Revisar manualmente y recuperar.
- [ ] Registrar versión Fedora/WSL/Windows Terminal, arquitectura, fecha, resultado y captura real sin secretos ni rutas sensibles.

## Validaciones efectuadas

Consulta `VALIDATION.md` para la evidencia y limitaciones de las verificaciones de v1.1.0.
