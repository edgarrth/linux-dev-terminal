# Fedora WSL Dev Terminal

Terminal de desarrollo para Fedora en WSL, con Zsh, Starship, Catppuccin Mocha, JetBrainsMono Nerd Font y herramientas modernas de línea de comandos. Un solo punto de entrada para instalar, archivos independientes para mantener y personalizar.

![Vista ilustrativa de Fedora WSL Dev Terminal](assets/preview.png)

*La imagen es una ilustración generada del diseño objetivo, no una captura de una ejecución real. El prompt muestra los módulos que correspondan al directorio y al entorno activo.*

## Características

| Componente | Función |
|---|---|
| Zsh + autosuggestions + syntax highlighting | Historial compartido, completado, sugerencias y resaltado interactivo. |
| Starship + Catppuccin Mocha | Prompt en dos líneas, Git, versiones de lenguajes, entorno virtual, hora y contexto local cloud. |
| eza | Listados con iconos, información Git y árbol de directorios. |
| bat | Lectura de código con resaltado de sintaxis. |
| fzf + fd + ripgrep | Búsqueda y selección interactiva de archivos, carpetas y comandos. |
| zoxide | Navegación inteligente entre directorios. |
| JetBrainsMono Nerd Font Mono | Tipografía e iconos para Fedora y, cuando sea posible, Windows. |
| Windows Terminal | Perfil separado `Fedora Dev (nombre de distro)` con el esquema de colores y la fuente, sin alterar `settings.json` ni el perfil predeterminado. |

## Requisitos

- Fedora en WSL (no una máquina Linux convencional); x86_64 o aarch64.
- Una versión soportada de Fedora con DNF, repositorios accesibles y Python 3.11+ disponible mediante DNF. Fedora 44 es la distribución de referencia del workflow; las demás versiones requieren verificación.
- Usuario Linux normal con acceso a `sudo`, red HTTPS y espacio libre en el directorio personal.
- Para automatizar el aspecto en Windows: Windows Terminal instalado, WSL interop habilitado, `powershell.exe`, `wslpath` y acceso a `%LOCALAPPDATA%`.
- Git para clonar (o descarga el ZIP y extráelo). No se requiere Docker, un gestor de plugins Zsh, ni un entorno de desarrollo para la instalación.

## Instalación

Después de publicar el repositorio en GitHub:

```bash
git clone https://github.com/TU_USUARIO/fedora-wsl-dev-terminal.git
cd fedora-wsl-dev-terminal
bash install.sh
```

Si tienes el ZIP, extráelo y ejecuta `bash install.sh` dentro de la carpeta `fedora-wsl-dev-terminal`. **No ejecutes el instalador con sudo**; lo invocará solo para las operaciones que lo necesitan.

| Opción | Resultado |
|---|---|
| `bash install.sh` | Configuración completa; intenta establecer Zsh como shell de inicio. |
| `bash install.sh --keep-shell` | Conserva la shell de inicio. El perfil Fedora Dev abre Zsh explícitamente. |
| `bash install.sh --skip-windows` | No modifica Windows; instala Fedora, descarga fuentes Linux y prepara el JSON manual. |
| `bash install.sh --keep-shell --skip-windows` | Solo configuración Linux, sin cambio de shell de inicio. |
| `bash install.sh --help` | Ayuda sin efectos. |

El instalador distingue las fases Linux y Windows. Un error de paquetes o Starship detiene el proceso; si falla una descarga de fuentes o la interoperabilidad Windows, informa el estado y conserva la configuración que pudo completar. No inicia ni detiene WSL o Windows Terminal.

### Instalar desde GitHub Releases

Una vez publicado un tag `v1.0.0`, el workflow genera `fedora-wsl-dev-terminal-v1.0.0.sh` y su `.sha256`. Descarga ambos desde la sección Releases, revisa la versión y verifica la integridad antes de ejecutar:

```bash
sha256sum -c fedora-wsl-dev-terminal-v1.0.0.sh.sha256
bash fedora-wsl-dev-terminal-v1.0.0.sh
```

Este archivo contiene los módulos y configuraciones del repositorio; no descarga código del propio repositorio en tiempo de ejecución. Sí usa DNF y descarga las dependencias externas necesarias. Las fuentes y los binarios no están incluidos. Conserva el instalador o el repositorio para poder restaurar los cambios más adelante.

### Primer uso

Abre el selector de perfiles de Windows Terminal y elige **Fedora Dev (tu distribución)**. Si ya tenías una sesión abierta, ejecuta `zsh` para probar la configuración Linux. Si los iconos no aparecen, cierra Windows Terminal después de finalizar tus sesiones y vuelve a abrirlo; revisa que el perfil utilice `JetBrainsMono Nerd Font Mono`.

```bash
ll                  # listado detallado e iconos
la                  # incluye archivos ocultos
lt                  # árbol de directorios
bat README.md       # lectura con resaltado
rg 'starship'       # buscar texto en el proyecto
fd '\.py$'          # localizar archivos Python
z parte-del-nombre  # navegar a un directorio visitado
zi                  # selección interactiva de directorios
```

- `Ctrl+R`: historial con búsqueda interactiva.
- `Ctrl+T`: archivos con vista previa de bat; `Alt+C`: directorios.
- En Zsh, las sugerencias suelen aceptarse con la flecha derecha; el resaltado ayuda a distinguir comandos y argumentos.

Los alias personales existentes se conservan. AWS, Kubernetes y Terraform se muestran solo cuando el contexto local y la configuración lo permiten; **no se instalan sus CLI ni SDK de lenguajes, ni se realizan consultas cloud desde el prompt**.

## Arquitectura del repositorio

```text
fedora-wsl-dev-terminal/
├── install.sh                        # Orquestación y opciones
├── uninstall.sh                      # Rollback seguro
├── VERSION                           # Versión del proyecto
├── scripts/
│   ├── common.sh                     # Entorno, logging y verificación SHA-256
│   ├── backup.sh                     # Respaldos y registro por ejecución
│   ├── packages.sh                   # DNF y dependencias
│   ├── prompt.sh                     # Instalar/validar Starship
│   ├── shell.sh                      # Configurar Zsh y shell de inicio
│   ├── fonts.sh                      # Descargar fuentes y caché Linux
│   ├── windows.sh                    # Puente WSL/Windows
│   ├── report.sh                     # Informe y recuperación
│   ├── configure_linux.py            # Escritura segura y manifiesto Linux
│   ├── extract_fonts.py              # Extracción de TTF por lista permitida
│   ├── windows_bridge.py             # Perfil JSON y GUID estable
│   └── rollback.py                   # Restauración con comprobación de integridad
├── config/
│   ├── versions.env                  # Versiones y SHA-256 externos
│   ├── starship.toml                 # Prompt y paleta
│   ├── zsh/
│   │   ├── fedora-dev.zsh             # Shell y plugins
│   │   └── aliases.zsh                # Alias independientes
│   └── windows/
│       ├── install-font.ps1          # Registro de fuentes por usuario Windows
│       ├── profile.template.json     # Apariencia del perfil
│       └── catppuccin-mocha.json      # Esquema de colores
├── tools/build-release.py            # Genera el .sh autocontenido
├── tests/                            # Pruebas Python, Bats y validaciones
├── docs/WSL-TEST.md                   # Aceptación manual en WSL
├── assets/preview.png                # Vista ilustrativa
├── .github/workflows/                 # CI y publicación de releases
├── README.md
├── CHANGELOG.md
├── THIRD_PARTY.md
└── LICENSE
```

Flujo: validar entorno → respaldar → DNF → Starship y validación → Zsh → fuentes → perfil Windows → informe. Los módulos Bash se cargan únicamente desde `install.sh`; no es necesario ejecutarlos individualmente. Python 3 (biblioteca estándar) se usa para modificar JSON y archivos de configuración de forma controlada. No se necesita instalar paquetes de pip.

## Personalizar y actualizar

Edita `config/starship.toml`, `config/zsh/aliases.zsh`, `config/zsh/fedora-dev.zsh` o `config/windows/` y vuelve a ejecutar `bash install.sh`. El instalador copia esos recursos a tu directorio personal y respalda las versiones anteriores. Conserva tus cambios duraderos en los archivos fuente (por ejemplo, en un fork). No uses `git pull` sin revisar qué cambios se aplicarán a tu shell.

Versiones de Starship y Nerd Fonts: revisa `config/versions.env`. Para cambiar una versión externa, actualiza conjuntamente la versión y los hashes de cada arquitectura/archivo desde el release oficial y ejecuta las pruebas. El instalador verifica SHA-256 antes de extraer nuevos archivos; conserva Starship si ya existe una versión igual o superior y reutiliza la caché de fuentes de la versión registrada. Los paquetes DNF siguen la versión de los repositorios de tu Fedora; por tanto, no son totalmente reproducibles entre distintas versiones de Fedora.

No se ejecuta `curl | sh`. El instalador tampoco modifica políticas de ejecución de PowerShell, instala CLI cloud o cambia el archivo principal de Windows Terminal.

## Respaldos, diagnóstico y desinstalación

Por defecto:

| Ruta | Contenido |
|---|---|
| `~/.config/fedora-dev-terminal/` | Configuración instalada: `starship.toml`, `shell.zsh`, `aliases.zsh`. |
| `~/.zshrc` (o `$ZDOTDIR/.zshrc`) | Bloque marcado que carga los recursos. Los enlaces simbólicos existentes se conservan. |
| `~/.local/state/fedora-dev-terminal/backups/` | Respaldos con fecha, manifiestos, logs e informe `LEEME.txt`. |
| `~/.local/share/fonts/fedora-dev-terminal/` | Fuentes instaladas para Linux. |
| `%LOCALAPPDATA%\Microsoft\Windows Terminal\Fragments\FedoraWslDev\` | Fragmento JSON por usuario/distribución, con GUID estable. |

Las rutas XDG personalizadas se respetan si son absolutas. No ejecutes instalación y desinstalación simultáneamente.

```bash
bash uninstall.sh           # Revierte las ejecuciones registradas por este repositorio
bash uninstall.sh --latest  # Revierte solo la última ejecución pendiente
```

Con el release autocontenido:

```bash
bash fedora-wsl-dev-terminal-v1.0.0.sh --uninstall
```

El rollback conserva los respaldos, paquetes DNF, fuentes Linux/Windows e historial (pueden ser compartidos con otros proyectos). Revierte los archivos registrados, el binario Starship si lo instaló o reemplazó el proyecto, la shell de inicio y el fragmento de Windows que el instalador modificó. Si un archivo cambió desde la instalación, se detiene sin sobrescribirlo; algunos pasos anteriores pueden haberse restaurado. Revisa los manifiestos, conserva tus ediciones y resuelve el conflicto manualmente. En una migración desde el instalador monolítico anterior, solo se revierten las ejecuciones registradas por este repositorio; las modificaciones de la versión anterior requieren sus propias instrucciones de respaldo.

Si Windows no está accesible, consulta `LEEME.txt`, `windows-terminal-fragment.json` y `windows-font-install.log` (cuando exista) en el respaldo más reciente. Puedes copiar manualmente el fragmento al directorio indicado e instalar los cuatro TTF desde el Explorador de Windows. No compartas los respaldos en GitHub: pueden contener rutas y configuraciones personales.

## Desarrollo, CI y releases

Ejecuta las pruebas locales (Python 3.11+, Bash; instala Zsh, Bats, ShellCheck y shfmt si deseas todas las comprobaciones):

```bash
bash tests/validate.sh
shellcheck -x --severity=error install.sh uninstall.sh tests/validate.sh
python3 tools/build-release.py
```

El workflow `CI` realiza pruebas unitarias sin modificar la máquina, validación de Bash/Zsh, análisis de ShellCheck a nivel de error, parseo de shfmt, build reproducible, comprobación en contenedor Fedora 44 y parseo PowerShell en un runner Windows. El contenedor no es WSL y el parser PowerShell no instala fuentes. Consulta [la lista de aceptación WSL](docs/WSL-TEST.md) para la prueba real que queda pendiente.

La licencia propuesta es MIT, con créditos y dependencias en [THIRD_PARTY.md](THIRD_PARTY.md). Para publicar, crea un repositorio vacío, inicializa Git y sube la rama `main`:

```bash
git init -b main
git add .
git commit -m 'Initial release: Fedora WSL Dev Terminal'
git remote add origin https://github.com/TU_USUARIO/fedora-wsl-dev-terminal.git
git push -u origin main
```

Cuando CI y la prueba real WSL hayan pasado, crea un tag coherente con `VERSION`:

```bash
git tag -a v1.0.0 -m 'Fedora WSL Dev Terminal v1.0.0'
git push origin v1.0.0
```

`release.yml` vuelve a ejecutar CI, valida que el tag coincida con `VERSION`, genera el instalador con checksum y lo publica en GitHub Releases. El workflow no sobrescribe releases existentes. `dist/` es un resultado generado y no se versiona. Para distribuir una versión nueva, actualiza `VERSION`, `CHANGELOG.md` y las referencias de ejemplo y crea un nuevo tag.
