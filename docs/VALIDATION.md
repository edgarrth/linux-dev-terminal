# Validación de v1.1.0

Entorno de preparación: Debian 13, Python 3.13.5 y Bash; sin Fedora WSL, sudo/DNF de destino, Windows Terminal, Zsh, tmux ni PowerShell.

## Comprobaciones realizadas

- 25 pruebas unitarias Python: 25 correctas (13 heredadas + 12 nuevas).
- Sintaxis Bash de instalador, módulos, desinstalador y pruebas.
- Parseo TOML/JSON; generación de tres temas; logo Braille y CLI persistente; menú y ayuda sin dependencias externas.
- Actualización del bloque de `.zshrc` v1.0.0, idempotencia, enlaces simbólicos, conservación de preferencias y rechazo de un `axiz` ajeno.
- Instalación de un binario de prueba en el manifiesto y rollback; extracción restringida de TAR/ZIP, rechazo de enlaces simbólicos en ZIP.
- Conservación de cambios personales y respaldo anterior; generación, identidad y restauración del fragmento de Windows con directorios simulados.
- Layouts tmux amplios y compactos, reutilización de sesión y no inicio de K9s/Lazydocker por defecto: simulación de subprocess, no prueba de renderizado.
- Configuración Atuin local y alerta de producción basada en el nombre de perfil; no se ejecutaron consultas cloud.
- Release autocontenido: sintaxis, ayuda/ayuda de uninstall, integridad SHA-256 y dos builds con el mismo hash.

## Pendiente

- Ejecución real de CI en GitHub, incluidos Zsh, Bats, ShellCheck, shfmt, tmux, Fastfetch y Starship en Fedora, y parser PowerShell.
- Descargar/ejecutar los assets reales upstream en Fedora, comprobar firmas DNF, instalación de paquetes y compatibilidad de todas las versiones opcionales.
- Aceptación manual del perfil, fuente, logo, prompt, atajos y layouts en Windows Terminal/WSL. Las imágenes de concepto no constituyen evidencias de ejecución.

El pipeline incluye un smoke test con tmux real y TUIs simuladas; no requiere credenciales, clústeres ni Docker daemon accesible para ese test. El contenedor Fedora de CI solo verifica Linux; no sustituye WSL real.
