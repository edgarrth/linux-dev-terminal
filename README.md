# AXiZ Dev Terminal

**Architecture · Cloud · AI · Platforms**

Entorno de ingeniería para **Fedora WSL + Windows Terminal**, con branding AXiZ, Zsh, Starship, temas coordinados y workspaces tmux bajo demanda. Un solo punto de entrada, recursos modulares, instalación reproducible de los componentes upstream fijados y restauración conservadora.

![Axiz Standard: concepto visual](assets/preview-standard.png)

> Las tres imágenes de este README son **conceptos ilustrativos generados**, no capturas de la instalación real. El banner de producción es texto Unicode Braille generado a partir del logotipo suministrado; el tamaño, las métricas y las versiones de los programas dependen del equipo. Las TUIs conservan sus interfaces reales.

## 1. Qué incluye

| Componente | Función |
|---|---|
| Axiz CLI y banner | Menú fzf, logo AXiZ con la i roja, información local y workspaces. |
| Windows Terminal + JetBrainsMono Nerd Font Mono | Perfil independiente, colores, iconos y opacidad 96 %. |
| Starship + Zsh | Prompt de dos líneas, contexto Git, Python, Node.js, Java, Go, Rust, .NET, AWS, Kubernetes, Terraform, hora, tiempo y estado del último comando. |
| Fastfetch | Resumen del sistema real, sin IP local ni datos inventados. |
| tmux | Sesiones persistentes por proyecto y modo; paneles adaptados a la ventana. |
| LazyGit, btop, Yazi, Neovim | Git, monitor de recursos, explorador y editor dentro de la terminal. |
| Atuin, fzf, zoxide, eza, bat, ripgrep, fd | Historial local, búsqueda, navegación, iconos y lectura de código. |
| Git Delta, direnv, jq, yq, gh, Glow, Hyperfine, tldr, Gum | Utilidades de desarrollo, automatización y productividad. |
| Lazydocker, K9s | Operaciones con Docker y Kubernetes; K9s es opcional en la instalación. |

El instalador **no** instala motores Docker, clústeres, AWS CLI, kubectl, Terraform ni SDK de lenguajes. Si ya los tienes, el prompt los utiliza cuando corresponde. Tampoco reemplaza tu configuración de Neovim, Git, tmux, Yazi, btop o LazyGit por defecto: las invocaciones `axiz` usan configuraciones propias (Neovim conserva la personal).

## 2. Requisitos

- Fedora en WSL, x86_64 o aarch64; una versión soportada con repositorios DNF activos. Fedora 44 es la referencia de CI; otras versiones deben probarse.
- Usuario normal con `sudo`, red HTTPS, Python 3.11+ disponible mediante DNF y espacio en el directorio personal.
- Para el perfil visual automático: Windows Terminal instalado, WSL interop, `powershell.exe`, `wslpath` y acceso a `%LOCALAPPDATA%`.
- Fuente JetBrainsMono Nerd Font Mono para glifos e iconos. Los caracteres Braille del logo necesitan un terminal Unicode.

## 3. Instalación y actualización desde v1.0.0

Después de publicar el repositorio:

```bash
git clone https://github.com/TU_USUARIO/axiz-dev-terminal.git
cd axiz-dev-terminal
bash install.sh --with-cloud
```

Si descargas el ZIP, extráelo y ejecuta el mismo `install.sh`. **No uses `sudo bash install.sh`.** El instalador solicita sudo únicamente para DNF y el cambio de shell de inicio.

| Opción | Resultado |
|---|---|
| `bash install.sh` | Base + herramientas adicionales de desarrollo, incluyendo LazyGit, Yazi y Lazydocker. |
| `bash install.sh --with-cloud` | Lo anterior, intentando además instalar K9s mediante DNF. |
| `bash install.sh --minimal` | Base + Fastfetch, tmux y btop; omite instalación de extras, conserva los ya existentes. |
| `bash install.sh --keep-shell` | No cambia la shell de inicio de sesión. |
| `bash install.sh --skip-windows` | No modifica Windows; descarga fuente para Linux y genera el JSON manual. |
| `bash install.sh --help` | Ayuda sin modificaciones. |

Las opciones pueden combinarse. Primero se intentan los paquetes DNF; LazyGit, Lazydocker y Yazi tienen fallback upstream fijado por versión y SHA-256 si el comando no existe. Los demás extras son dependientes del repositorio Fedora y su arquitectura. Un fallo de un extra se informa; no impide utilizar los componentes base. `axiz doctor` permite identificar faltantes. Las previsualizaciones de archivos/imágenes en Yazi dependen además de sus utilidades auxiliares y del protocolo gráfico disponible en tu terminal.

**Migración v1.0.0:** ejecuta el nuevo instalador sobre la instalación existente. No necesitas desinstalar primero. Se conservan los mismos directorios `fedora-dev-terminal` y el GUID del perfil Windows (ahora **Axiz Dev (tu distribución)**). Se reemplaza únicamente el bloque gestionado de `.zshrc`, con respaldos. Si ya existe un `~/.local/bin/axiz` ajeno a este proyecto, se rechaza la instalación en vez de sobrescribirlo.

### Instalador autocontenido (GitHub Releases)

```bash
sha256sum -c axiz-dev-terminal-v1.1.0.sh.sha256
bash axiz-dev-terminal-v1.1.0.sh --with-cloud
```

La extracción temporal contiene los scripts/configuraciones, no los binarios ni fuentes. Todo lo necesario para la CLI y sus layouts se instala en almacenamiento persistente; puedes eliminar el ZIP o la copia temporal después. Conserva una copia del release/repositorio para restaurar cambios. El checksum verifica integridad; verifica también la procedencia del release antes de ejecutarlo.

## 4. Primer uso: Standard

Abre el perfil **Axiz Dev (tu distribución)** en Windows Terminal. Si ya estás dentro de Fedora, prueba `zsh` o abre una nueva pestaña. El logo, Fastfetch y el prompt se muestran en el inicio interactivo; no se ejecuta el banner dentro de cada pane de tmux, por SSH ni en scripts no interactivos. En terminales bajas se reduce la información de inicio.

```bash
axiz --version
axiz doctor
axiz banner
axiz info --full
axiz                  # menú interactivo mediante fzf
```

Si necesitas volver a mostrar el logo, ejecuta `axiz banner`. El logotipo se imprime con Unicode/ANSI, sin imágenes incrustadas. `tools/build-banner.py` permite regenerar el arte a partir de `assets/axiz-logo.webp` (Pillow solo para mantener el banner, no para instalarlo).

## 5. Workspaces

![Axiz Workspace: concepto de paneles](assets/preview-workspace.png)

Ejecuta los comandos desde un proyecto o pasa la ruta de un proyecto existente. Cada modo conserva una sesión tmux identificada por modo y ruta; repetir el comando recupera esa sesión sin duplicarla. Se utiliza un servidor aislado por tema para no modificar tus sesiones tmux personales.

| Comando | Paneles principales | Ventanas adicionales |
|---|---|---|
| `axiz workspace` | LazyGit + btop + shell; logo superior dedicado si hay suficiente altura | Archivos, logs, cloud |
| `axiz dev` | Neovim + LazyGit + shell | Archivos, pruebas/terminal |
| `axiz cloud` | Shell de infraestructura + panel de instrucciones K9s + shell | Infra y logs |
| `axiz ops` | btop + panel de instrucciones Docker + logs/shell | Shell y archivos |

```bash
cd ~/proyectos/mi-proyecto
axiz workspace
# Otra sesión:
axiz dev ~/proyectos/otro-proyecto
# Solicitud explícita de interfaces conectadas:
axiz cloud --live     # inicia K9s si está instalado y el contexto es válido
axiz ops --live       # inicia Lazydocker si está instalado y el daemon es accesible
axiz sessions         # sesiones del tema actual
axiz workspace --detached   # crear sesión sin adjuntar cliente
```

- Por defecto, K9s/Lazydocker no se conectan al abrir un layout. En su panel aparece una instrucción; tú decides ejecutar `k9s`/`lazydocker`. La opción `--live` aplica al crear una sesión nueva; en una sesión ya existente puedes ejecutar las herramientas manualmente. No se inicia sesión AWS, no se invoca Terraform apply, ni se lanzan cambios al clúster.
- Para `workspace`/`ops`/`cloud`, se necesitan aproximadamente **164 columnas y 40 filas** para el layout multipanel; `dev` admite desde 140 columnas y 40 filas. El banner dedicado de workspace requiere al menos 62 filas. Por debajo se crean ventanas independientes con nombres de las herramientas, evitando paneles ilegibles. La distribución se decide al crear la sesión; tmux permite cambiarla después.
- Si una herramienta falta o finaliza, su pane vuelve a una shell. LazyGit necesita un repositorio Git para mostrar un proyecto. btop muestra solo los recursos expuestos por WSL; no se garantiza GPU o sensores de Windows.
- Si ya estás en un tmux, sal/detach primero para abrir otro workspace, evitando sesiones anidadas.

| Atajo | Acción |
|---|---|
| `Ctrl+B` y flechas | Seleccionar pane. |
| `Ctrl+B` y `Z` | Maximizar o restaurar pane. |
| `Ctrl+B` y `%` / `"` | Dividir pane. |
| `Ctrl+B` y `N` / `P` | Cambiar ventana. |
| `Ctrl+B` y `D` | Desconectar sin cerrar la sesión. |
| `Ctrl+B` y `W` | Seleccionar ventana/sesión. |

Para terminar una sesión completa, cierra sus panes o usa `Ctrl+B`, `:` y `kill-session` **solo cuando hayas guardado tu trabajo**. El instalador/desinstalador no termina tus sesiones ni procesos.

## 6. Cloud, programación y comandos

![Axiz Cloud: concepto ilustrativo](assets/preview-cloud.png)

| Comando | Acción |
|---|---|
| `axiz git` | LazyGit con tema Axiz. |
| `axiz monitor` | btop con tema Axiz. |
| `axiz files` | Yazi con tema Axiz. |
| `axiz editor` | Neovim con tu configuración personal. |
| `axiz kube` | K9s (acción explícita de acceso a Kubernetes). |
| `axiz docker` | Lazydocker (acción explícita de acceso al daemon configurado). |
| `axiz delta diff` / `axiz delta log -p` | Git Delta solo para esa invocación; no cambia `~/.gitconfig`. |
| `axiz doctor` | Comprueba disponibilidad de herramientas; falta de una base devuelve error. |
| `axiz theme` | Ver tema activo y opciones. |
| `axiz update /ruta/checkout` | Ejecuta el instalador de una copia local que tú revisaste. |
| `axiz help` | Lista de comandos y opciones. |

El prompt muestra los módulos de runtimes instalados cuando se detecta un proyecto compatible; perfiles AWS y contextos Kubernetes se leen localmente. Se resalta `PROD` cuando el nombre coincide con `production_pattern`, por defecto `prod`, `production` o `prd` como tokens. Esto es un **aviso visual basado en nombres**, no un control de autorización ni garantía de que se detecten todos los ambientes productivos; configura el patrón de tu organización. No muestra credenciales en el banner.

Usa también:

```bash
ll; lt                   # archivos con iconos / árbol
bat README.md            # código / configuración resaltados
rg 'class ' src          # búsqueda de contenido
z nombre                 # navegación por directorios visitados
zi                       # navegación interactiva
```

`Ctrl+R`: Atuin local si está disponible y activo, fzf si no. `Ctrl+T`: archivos con preview de bat; `Alt+C`: directorios. `Atuin` usa un perfil Axiz y base local aislados, sin auto-sync ni update-check; una integración personal preexistente detectada no se sustituye. No se importa ni elimina tu historial anterior. Los filtros de secretos son una defensa adicional, no garantizan que ninguna credencial llegue al historial; evita escribir credenciales literales. `direnv` se instala pero su hook es **opt-in**; el instalador nunca ejecuta `direnv allow`.

## 7. Temas y personalización

```bash
axiz theme catppuccin-mocha   # predeterminado
axiz theme axiz-dark          # grafito / rojo y violeta Axiz
axiz theme tokyo-night        # azul oscuro / violeta
exec zsh                      # cargar tema en la shell
```

Los temas coordinan Starship, fzf y las invocaciones Axiz de tmux, LazyGit, btop y Yazi. La selección se guarda localmente. Cada tema usa un servidor tmux separado: vuelve al tema anterior para recuperar sus sesiones. Windows Terminal registra los tres esquemas (`Catppuccin Mocha (Fedora Dev)`, `Axiz Dark (Axiz Dev)`, `Tokyo Night (Axiz Dev)`); selecciona el esquema correspondiente manualmente en la apariencia de tu perfil si cambias el tema. El banner mantiene siempre los colores de la marca. Los programas que ejecutes fuera de `axiz` usan su configuración habitual.

La instalación vive en `${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal`. Para preferencias personales permanentes, crea `axiz/user.toml` allí, solo con los valores que quieras sobrescribir:

```toml
banner = true
system_info = true
atuin = true
direnv = false
production_pattern = '(?i)(^|[^a-z0-9])(prod|production|prd)([^a-z0-9]|$)'
```

Por ejemplo, cambia `direnv = true` para activar el hook en una nueva shell y luego autoriza `.envrc` individualmente tras revisarlo. Para omitir el banner temporalmente: `AXIZ_NO_BANNER=1 AXIZ_NO_INFO=1 zsh`. Las preferencias `axiz/user.toml` y `axiz/theme` no se sobrescriben ni empaquetan en releases.

Para contribuir al proyecto, edita los archivos base `config/starship.toml`, `config/tmux/axiz.conf`, `config/lazygit/config.yml`, `config/btop/` y `config/yazi/`, y ejecuta `python3 tools/build-themes.py` para generar las variantes de `themes/` y Windows. Revisa y versiona tanto los archivos base como los generados.

## 8. Arquitectura

```text
axiz-dev-terminal/
├── install.sh / uninstall.sh     # Orquestación y rollback
├── VERSION / CHANGELOG.md
├── bin/axiz                      # CLI Python 3 (stdlib)
├── scripts/                      # DNF, upstream, respaldos, Windows, validación
├── config/                       # Recursos base y branding
│   ├── axiz/                     # Banner Braille y ajustes por defecto
│   ├── fastfetch/ atuin/ delta/
│   ├── tmux/ lazygit/ btop/ yazi/
│   ├── zsh/ windows/ starship.toml
│   └── versions.env              # Versiones y SHA-256 upstream
├── themes/                       # Configs generadas por tema
├── layouts/                      # JSON declarativo de los cuatro workspaces
├── tools/                        # Build de release, temas y logo
├── tests/                        # Unitarias y smoke tmux
├── docs/                         # Aceptación WSL y estado de validación
├── assets/                       # Logo suministrado e ilustraciones
└── .github/workflows/             # CI y release por tag
```

El código es MIT; el branding Axiz no implica otorgar licencia sobre marcas. Consulta `BRANDING.md` antes de publicar públicamente y `THIRD_PARTY.md` para fuentes y licencias upstream.

## 9. Seguridad, actualización y rollback

- DNF y cambio de shell son las únicas operaciones que usan sudo. Fuentes, Starship, binarios fallback y configuración son por usuario. No se habilita ningún repositorio adicional (Copr u otros) automáticamente.
- Los assets externos fijados se verifican SHA-256 antes de extraer. Los archivos tar/zip del fallback solo aportan binarios explícitamente permitidos; no se ejecuta un instalador remoto con `curl | bash`.
- Los archivos cambiados se respaldan en `${XDG_STATE_HOME:-$HOME/.local/state}/fedora-dev-terminal/backups/`. Se registra `linux-manifest.json`, recibo Windows y `LEEME.txt`.
- Reinstalar actualiza solo recursos gestionados; el bloque `.zshrc` no se duplica. Un rollback comprueba los hashes y se detiene si detecta modificaciones posteriores, sin sobrescribir el archivo en conflicto. Puede haber restaurado otros recursos antes de encontrarlo; conserva los respaldos y es reintentable.
- No se eliminan paquetes DNF, fuentes, historial Atuin ni configuraciones personales; se revierten los binarios fallback que instaló Axiz si no fueron modificados. Las sesiones tmux en ejecución no se cierran; guarda tu trabajo y termina las sesiones antes de desinstalar.

```bash
# Actualizar desde un checkout local revisado:
git pull --ff-only
bash install.sh --with-cloud
# O desde otra ubicación:
axiz update /ruta/axiz-dev-terminal --with-cloud
# Revertir solo la última ejecución:
bash uninstall.sh --latest
# Revertir todas las instalaciones registradas (incluyendo v1.0.0):
bash uninstall.sh
# Equivalente con el release autocontenido:
bash axiz-dev-terminal-v1.1.0.sh --uninstall --latest
```

## 10. Desarrollo, CI y publicación

```bash
python3 tools/build-themes.py
bash tests/validate.sh
bash tests/tmux-smoke.sh          # requiere zsh y tmux
python3 tools/build-release.py
(cd dist && sha256sum -c *.sha256)
```

CI incluye validación Bash/Zsh/Python, pruebas Bats, smoke tmux con TUIs simuladas, comprobaciones de dependencias y configuración en Fedora 44 y parser PowerShell en Windows. El workflow release vuelve a ejecutar CI antes de publicar al crear un tag `v1.1.0` que coincida con `VERSION`.

La verificación automatizada local fue **25/25 pruebas Python aprobadas**, sintaxis Bash y build autocontenido reproducible. Zsh real, Bats, ShellCheck, shfmt, ejecución real de tmux/Starship/Fastfetch y el entorno Windows/WSL quedan pendientes de CI y aceptación manual (`docs/WSL-TEST.md`, `docs/VALIDATION.md`).
