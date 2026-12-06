# AXiZ Dev Terminal

Entorno de ingeniería para Fedora Linux en WSL2. Se configura una terminal Zsh con identidad visual AXiZ, un editor Neovim basado en LazyVim y espacios de trabajo para desarrollo, contenedores, Kubernetes, AWS, bases de datos, integraciones, inteligencia artificial y diagnóstico del sistema.

El entorno se instala en el host Linux y se utiliza desde Windows Terminal. Se mantiene una shell convencional como punto de entrada; las herramientas especializadas se abren bajo demanda. No se requiere levantar una aplicación web ni un servicio central de AXiZ.

**Versión:** 1.3.0 · **Plataforma:** Fedora WSL2 (x86_64 / aarch64)

## Instalación

### Requisitos

- Fedora en WSL2, con repositorios DNF activos y un usuario Linux normal con acceso a `sudo`.
- Windows Terminal para utilizar el perfil visual y la fuente personalizada. La interoperabilidad con Windows y PowerShell se requiere para automatizar esa parte de la instalación.
- Acceso a los repositorios de Fedora, GitHub y, si se seleccionan los clientes opcionales, PyPI. Se requiere Python 3.11 o posterior; el instalador prepara el Python de Fedora como dependencia.
- Neovim 0.11.2 o posterior para LazyVim. Los runtimes y servidores de lenguaje dependen de los proyectos que se abran.

La instalación no requiere Docker, una base de datos, una cuenta AWS ni un clúster Kubernetes. Esos servicios solo se necesitan al utilizar el espacio correspondiente. Se conservan Conda, Codex, Claude Code y Antigravity cuando ya están instalados.

### Instalación desde el código fuente

Se descomprime el ZIP en el filesystem Linux de Fedora o se clona el repositorio en una carpeta como `~/src/axiz-dev-terminal`. Se sitúa la shell en la raíz del proyecto. Desde ese punto se ejecutan todos los comandos de esta guía, salvo los indicados expresamente para el editor o las consolas interactivas.

```bash
bash install.sh --help
bash install.sh --with-clients
```

Se ejecuta el script **sin anteponer sudo**. El instalador solicita elevación para DNF y para el cambio de shell cuando corresponde. Se crean respaldos de los archivos gestionados antes de modificarlos.

`--with-clients` es la instalación recomendada si se utilizan bases de datos, APIs y Hugging Face. Se incorporan Harlequin, Posting, Hugging Face CLI, pgcli y mycli en entornos aislados administrados por uv, cuando estén disponibles. La instalación normal prepara también Neovim, tmux, Fastfetch, btop y los clientes disponibles en DNF. Los paquetes opcionales ausentes se notifican sin cancelar la instalación base.

| Opción | Efecto |
| --- | --- |
| `bash install.sh` | Configuración base, temas y herramientas opcionales de DNF. |
| `bash install.sh --with-clients` | Añade los clientes Python aislados. |
| `bash install.sh --skip-windows` | Configura Fedora y prepara la fuente local sin modificar Windows. |
| `bash install.sh --keep-shell` | Conserva la shell de inicio de sesión; el perfil AXiZ de Windows abre Zsh. |
| `bash install.sh --minimal` | Instala las herramientas esenciales; los ocho espacios siguen disponibles, pero pueden faltar clientes. |
| `bash install.sh --minimal --with-cloud` | Añade clientes cloud/Kubernetes al modo mínimo. |

Starship, Nerd Fonts y los fallbacks de LazyGit, Lazydocker y Yazi utilizan las versiones y sumas SHA-256 de `config/versions.env`. Se conserva una versión de Starship igual o posterior cuando ya está instalada. DNF y los entornos uv resuelven sus propias dependencias; no existe un lockfile común para todas las versiones de Fedora.

### Instalación desde una release

Como alternativa al checkout, se dispone de un instalador autocontenido y su suma de comprobación. Se descargan ambos archivos de la misma release de confianza y se ejecuta desde la carpeta que los contiene:

```bash
sha256sum -c axiz-dev-terminal-v1.3.0.sh.sha256
bash axiz-dev-terminal-v1.3.0.sh --with-clients
```

La suma verifica la integridad del archivo, no la identidad criptográfica del editor. Esta modalidad no necesita clonar el repositorio. No incluye la configuración personal de los agentes ni los binarios de terceros en Git.

### Primera apertura y verificación

Al finalizar se abre el perfil **Axiz Dev (nombre de la distribución Fedora)** en Windows Terminal. Para establecerlo como perfil predeterminado, se selecciona en **Configuración → Inicio → Perfil predeterminado**. El instalador registra el perfil mediante fragmentos JSON sin reescribir `settings.json` ni cambiar esta preferencia global.

Si la pestaña de Fedora ya estaba abierta, se inicia Zsh o se abre una pestaña nueva:

```bash
zsh
```

Se comprueba el resultado desde esa shell:

```bash
axiz --version
axiz doctor
axiz home
axiz help
```

Se espera la versión del programa, el inventario de herramientas instaladas, la pantalla Home y la referencia de comandos. Si aparece una dependencia opcional ausente, se instala únicamente la necesaria para el espacio que se utilizará. Si la fuente o el perfil de Windows no se han aplicado, se consulta `LEEME.txt` en el respaldo indicado por el instalador. No es necesario reiniciar WSL.

### Preparación del IDE y de los clientes de programación

Se inicializa el editor avanzado una sola vez. La operación solicita autorización para descargar LazyVim y sus extensiones:

```bash
axiz ide setup
```

Durante la primera apertura se consultan `:Lazy`, `:Mason` y `:checkhealth` dentro de Neovim para verificar plugins, servidores de lenguaje y compiladores. Antes de completar la inicialización, el editor conserva la sintaxis e indentación nativas. El directorio de datos, estado y lockfile de plugins se mantiene aislado mediante `NVIM_APPNAME=axiz-nvim`; no se sustituye `~/.config/nvim`.

Los agentes de programación se instalan y autentican mediante sus distribuciones oficiales. AXiZ actúa como lanzador, no modifica sus archivos privados ni sus credenciales.

| Cliente | Referencia y verificación |
| --- | --- |
| Codex | [CLI oficial](https://developers.openai.com/codex/cli). `codex --version`; `codex login` si corresponde. |
| Claude Code | [Instalación oficial](https://code.claude.com/docs/en/setup). `claude --version`; autenticación en su interfaz. |
| Antigravity | [CLI oficial](https://antigravity.google/docs/cli/tutorial/). `agy --version`; autenticación interactiva. |
| Agent Deck (opcional) | [Repositorio oficial](https://github.com/asheshgoplani/agent-deck). Se instala una versión compatible y se verifica que `agent-deck` esté en PATH. |
| Conda | Se conserva la distribución existente. `conda env list` permite verificar los entornos disponibles. |

Se utiliza el comando `axiz doctor` para detectar clientes ausentes. No se instala una segunda distribución Conda ni se descargan automáticamente modelos de IA. El IDE requiere acceso a los repositorios de plugins y a los componentes de Mason; las instalaciones de terceros quedan sujetas a las políticas del entorno.

### Primer proyecto

Se selecciona un repositorio existente y, si corresponde, su entorno Conda:

```bash
axiz dev "$HOME/projects/payments-api"
# Alternativa para un proyecto Python con entorno existente:
axiz dev "$HOME/projects/credit-agent" --conda credit-agent
```

Las rutas y entornos de los ejemplos se sustituyen por los existentes. No se generan aplicaciones de ejemplo ni datos durante la instalación. Para seleccionar proyectos desde Home sin escribir una ruta, se ejecuta `(cd "$HOME" && axiz dev)`. Desde un repositorio, `axiz dev` detecta su raíz Git. Desde la raíz de AXiZ, se indica la ruta del proyecto de destino para no abrir el propio código de AXiZ por error.

## Caso de uso y funcionamiento

Se abre Fedora y se presenta Home, con el logo Braille de AXiZ, las versiones de las herramientas detectadas y el resumen local del sistema. Se selecciona un proyecto; se recupera una sesión tmux existente o se crea una nueva. Se edita código en Neovim y se utiliza Codex para la implementación. Claude Code se reserva para consultas técnicas y Antigravity para una segunda revisión. Los cambios se inspeccionan en LazyGit y se validan con los comandos de construcción y pruebas del proyecto.

Durante la investigación de una aplicación se cambia a Containers, Kubernetes, Cloud, Databases o Integrations según el recurso que se necesite consultar. AI Engineering se dedica a los modelos y pipelines de IA, no a administrar agentes de programación. System se dedica a diagnosticar los recursos locales de Fedora. Los espacios se ejecutan en sesiones independientes, con el mismo tema y directorio de trabajo cuando se indica.

Se conservan el historial, las sesiones y las preferencias locales. No se inician conexiones a servicios externos, consultas cloud, descargas de modelos ni despliegues al abrir Fedora. Las acciones de los agentes interactivos dependen de sus propios permisos y mecanismos de aprobación.

## Tecnologías principales

| Tecnología | Responsabilidad |
| --- | --- |
| Bash, Python 3 y PowerShell | Instalación, respaldo y restauración; CLI e inspectores; interoperabilidad con Windows. |
| Zsh, Starship, Nerd Fonts, Fastfetch | Shell, prompt contextual, glifos y pantalla de inicio. |
| tmux, fzf, Atuin y zoxide | Sesiones, menús, historial local y navegación. |
| Neovim, LazyVim, Tree-sitter, LSP y Mason | Edición, sintaxis, completado, diagnóstico y soporte por lenguaje. |
| Codex, Claude Code, Antigravity y Agent Deck | Implementación, consulta técnica, segunda opinión y gestión opcional de agentes. |
| Git, LazyGit y Delta | Revisión de cambios, ramas, commits y worktrees. |
| Conda, uv, Task y mise | Entornos Python, herramientas aisladas, tareas de proyecto y runtimes opcionales. |
| Docker CLI, Lazydocker, kubectl, K9s, Stern y Helm | Inventario e investigación de contenedores y clústeres. |
| AWS CLI, TAWS y Terraform/OpenTofu | Consulta de infraestructura AWS e IaC. |
| Harlequin, psql, mysql, mongosh, Vi Mongo, redis-cli | Acceso a PostgreSQL, MySQL, MongoDB y Redis. |
| Posting, HTTPie, grpcurl, kcat, Hurl y k6 | Solicitudes, eventos y pruebas de integraciones. |
| vLLM, Ollama y Hugging Face | Inventario de modelos, inferencia y consulta de métricas disponibles. |
| btop, ncdu, lnav, systemctl y ss | Monitoreo y diagnóstico local. |

Se reutilizan las interfaces de estas herramientas en lugar de implementar clientes completos desde cero. Los inspectores Python complementan las consultas de relaciones Kubernetes, el inventario AWS, Redis y los servidores de modelos. Las interfaces web de MLflow o TensorBoard, cuando se utilizan, siguen siendo las nativas de esos proyectos. La disponibilidad depende de las versiones, permisos y componentes instalados.

## Arquitectura

```mermaid
flowchart TD
    WT[Windows Terminal] --> Z[Zsh + Starship / Home]
    Z --> CLI[AXiZ CLI · Python]
    CLI --> CFG[Configuración JSON / TOML]
    CLI --> T[tmux · sesiones por proyecto y tema]
    T --> DEV[Developer · Neovim, agentes, Git, Conda]
    T --> INS[Containers, Kubernetes, Cloud, Databases]
    T --> API[Integrations]
    T --> IA[AI Engineering]
    T --> SYS[System]
    INS --> CLIENT[Clientes CLI e inspectores Python]
    API --> CLIENT
    IA --> CLIENT
    CLIENT --> EXT[Servicios externos existentes]
    DEV --> PROJECT[Repositorios y entornos del usuario]
    SYS --> HOST[Fedora WSL]
    INSTALL[install.sh / uninstall.sh] --> CFG
    INSTALL --> BACKUP[Respaldos y manifiestos]
    INSTALL --> WT
```

El punto de entrada `bin/axiz` interpreta los comandos públicos, lee preferencias, prepara las sesiones tmux y delega las operaciones en módulos especializados. Cada sesión se identifica por el layout, el directorio de trabajo y el socket asociado al tema; se recupera una sesión existente si coincide. Los layouts JSON describen la ventana principal y las auxiliares. No se levanta un servidor de AXiZ ni se expone un puerto de escucha.

### Estructura del proyecto

```text
axiz-dev-terminal/
├── install.sh                 # Instalación y actualización
├── uninstall.sh               # Restauración de cambios
├── bin/axiz                   # CLI y administración de sesiones
├── config/
│   ├── axiz/                  # Preferencias, banner e inspectores
│   ├── nvim/                  # Configuración del IDE
│   ├── zsh/                   # Shell y atajos
│   ├── windows/               # Perfil, fuente y esquemas de Windows
│   └── ...                    # Configuración nativa de herramientas
├── layouts/                   # Ventanas de los ocho workspaces
├── themes/                    # Temas de las interfaces
├── scripts/                   # Instalación, validaciones y rollback
├── assets/                    # Logo fuente del banner
├── tests/                     # Pruebas automatizadas
├── tools/                     # Generación del banner, temas y release
├── .github/workflows/         # CI y releases
├── .env.example               # Variables opcionales de entorno
├── README.md
├── LICENSE
└── VERSION
```

### Código principal

| Archivo | Responsabilidad |
| --- | --- |
| `install.sh` | Verificación de Fedora WSL, instalación de paquetes, configuración de shell, perfil Windows y registro de respaldos. |
| `bin/axiz` | Menú, Home, comandos, temas, diagnósticos, creación y recuperación de sesiones y paneles. |
| `config/axiz/lib/developer.py` | Detección de proyectos y perfiles, activación Conda, editor, agentes, tareas y worktrees. |
| `config/axiz/lib/common.py` | Selección interactiva, confirmaciones, sanitización de texto y ejecución de argumentos sin evaluación de shell. |
| `config/axiz/lib/kube.py` | Inventario de Deployments y resolución de dependencias por UID, selectores y referencias declaradas. |
| `config/axiz/lib/cloud.py` | Inventario AWS por perfil/región, operaciones de lectura y detalles por tipo de recurso. |
| `config/axiz/lib/database.py` | Selección de conexiones, clientes nativos y exploración Redis. |
| `config/axiz/lib/integrations.py` | Posting, reflexión gRPC, metadata y lectura acotada de Kafka. |
| `config/axiz/lib/ai.py` | Consultas HTTP de modelos, métricas, comparación de inferencia y tareas de IA registradas. |
| `config/axiz/lib/local.py` | Inventario Docker y diagnóstico del sistema. |
| `config/nvim/init.lua` | Inicialización del IDE y aplicación de preferencias declarativas. |
| `scripts/configure_linux.py` y `scripts/rollback.py` | Cambios persistentes, manifiestos y restauración con comprobación de hashes. |

Los nuevos perfiles y layouts se definen en JSON. Se utiliza TOML, Lua, YAML o los formatos propios cuando la herramienta los requiere; no se introduce un framework de configuración adicional.

## Configuración

El directorio instalado es `${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal/`. Se conserva esta ruta por compatibilidad con instalaciones anteriores. Las preferencias personales se mantienen fuera del checkout y no se reemplazan durante una actualización.

| Ejemplo en el repositorio | Archivo local de destino | Finalidad |
| --- | --- | --- |
| `config/axiz/user.toml.example` | `axiz/user.toml` | Inicio, atajos, historial y banner. |
| `config/axiz/developer.local.json.example` | `axiz/developer.local.json` | Proyectos, perfiles, entornos, editor, agentes y tareas. |
| `config/axiz/connections.toml.example` | `axiz/connections.toml` | Conexiones a BD, Kafka, modelos y trabajos de IA. |
| `.env.example` | Variables del entorno del proceso | Tokens opcionales y variables de integración. |
| `config/versions.env` | Configuración del instalador | Versiones y hashes de binarios descargados. |

Se copian únicamente los archivos que se necesitan, conservando los que ya existan:

```bash
cfg="${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal/axiz"
mkdir -p "$cfg"
(umask 077; cp -n config/axiz/user.toml.example "$cfg/user.toml")
(umask 077; cp -n config/axiz/developer.local.json.example "$cfg/developer.local.json")
(umask 077; cp -n config/axiz/connections.toml.example "$cfg/connections.toml")
chmod 600 "$cfg/user.toml" "$cfg/developer.local.json" "$cfg/connections.toml"
```

Se adaptan las rutas, perfiles, nombres de entornos y destinos de los ejemplos antes de conectarse. Los defaults de Developer se encuentran en `config/axiz/developer.json`; el override combina objetos, reemplaza listas y permite eliminar entradas mediante `null`. JSON no admite comentarios nativos; el ejemplo incorpora un objeto `$comment` descriptivo que el lector de AXiZ no utiliza como configuración. Los ejemplos TOML incluyen los valores y opciones de cada propiedad en comentarios.

`.env.example` es una referencia de variables, no un archivo cargado automáticamente. Los tokens se inyectan mediante el gestor de secretos aprobado o la shell de confianza. Si se necesita un token para una sesión tmux nueva, se establece antes de crearla; una sesión ya creada puede conservar su entorno anterior. Los perfiles AWS, kubeconfigs, contextos Docker y credenciales nativas de los clientes se gestionan en sus propias herramientas.

## Inicio, navegación y comandos

### Home y shell

La bienvenida se carga al iniciar una shell Zsh interactiva compatible. No se repite dentro de tmux, SSH o shells anidadas. El banner reproduce el logo AXiZ mediante caracteres Braille y ANSI. El prompt muestra directorio, rama y estado Git, lenguajes, entornos Python, contexto cloud local, duración y errores del último comando cuando corresponde.

| Atajo desde una línea Zsh vacía | Comando | Función |
| --- | --- | --- |
| Alt+0 | `axiz home` | Volver a mostrar Home. |
| Alt+1 | `axiz dev` | Abrir Developer. |
| Alt+2 | `axiz docker` | Abrir Containers. |
| Alt+3 | `axiz kube` | Abrir Kubernetes. |
| Alt+4 | `axiz cloud` | Abrir Cloud. |
| Alt+5 | `axiz db` | Abrir Databases. |
| Alt+6 | `axiz api` | Abrir Integrations. |
| Alt+7 | `axiz ia` | Abrir AI Engineering. |
| Alt+8 | `axiz system` | Abrir System. |
| Alt+M | `axiz` | Menú de espacios y Settings. |
| Ctrl+R | Atuin o fzf | Buscar historial. |
| Ctrl+T | fzf | Buscar archivos con previsualización. |
| Alt+C | fzf | Buscar directorios. |

Los atajos de Alt son widgets Zsh, no atajos globales de Windows. Se usan desde una línea vacía; si Windows Terminal los intercepta, se utiliza el comando o el menú. Se conservan los alias personales y se ofrecen `ll`, `la`, `lt`, `bat`, `z` y `zi` para listados, código y navegación. Los widgets se pueden deshabilitar mediante `user.toml`.

### Sesiones y paneles tmux

Desde un workspace se usa el prefijo `Ctrl+B`, se suelta y se pulsa la segunda tecla:

| Tecla posterior al prefijo | Acción |
| --- | --- |
| `w` | Listar ventanas de la sesión. |
| `n` / `p` | Ventana siguiente / anterior. |
| Número de ventana | Seleccionar la ventana de ese índice; se consulta primero `w`. |
| Flechas | Cambiar de panel. |
| `%` / `"` | Crear división vertical / horizontal. |
| `z` | Maximizar o restaurar el panel activo. |
| `x` | Cerrar el panel activo con confirmación. |
| `d` | Desconectar sin terminar los procesos. |

Para volver a Home se utiliza `Ctrl+B d` y luego `axiz home` en la shell de origen. Para recuperar el trabajo se vuelve a ejecutar el mismo comando de workspace con el mismo directorio y tema. Desde tmux de AXiZ se puede cambiar a otro workspace con su comando; desde un servidor tmux ajeno se desconecta antes. Las sesiones sobreviven a una desconexión mientras el servidor siga activo; `wsl --shutdown` o el apagado de Windows detienen los procesos.

### Referencia de comandos públicos

No existen endpoints HTTP propios de AXiZ. El contrato funcional es su CLI. La siguiente tabla sigue el orden habitual de instalación, apertura, trabajo y mantenimiento.

| Comando | Descripción funcional | Comportamiento técnico |
| --- | --- | --- |
| `bash install.sh --with-clients` | Instalar o actualizar. | DNF, configuración local, clientes uv y respaldos. |
| `axiz --version` | Consultar versión. | Lee `VERSION`. |
| `axiz doctor` | Verificar dependencias. | Comprueba ejecutables y configuración local. |
| `axiz home` / `axiz banner` | Mostrar bienvenida o logo. | Banner, información del sistema y atajos. |
| `axiz info [--full]` | Inspeccionar herramientas y sistema. | Detección local de versiones. |
| `axiz` | Seleccionar espacio. | Menú fzf o selección numérica. |
| `axiz ide setup` / `axiz ide open` | Preparar o abrir Neovim. | Configuración aislada; setup descarga plugins tras confirmación. |
| `axiz dev [directorio] [--conda entorno]` | Abrir proyecto. | Crea o recupera tmux y selecciona intérprete. |
| `axiz agent codex\|claude\|agy [--resume]` | Abrir, alternar o recuperar un agente. | Invoca CLI nativa o mueve su panel tmux. |
| `axiz consult claude\|agy 'pregunta'` | Consultar otro proveedor. | Ejecución puntual con confirmación; `--allow-send` para envío ya autorizado. |
| `axiz worktree` | Listar y crear worktrees. | Git y creación explícita de nueva rama/directorio. |
| `axiz delta diff` | Revisar cambios. | Git con configuración Delta aislada. |
| `axiz docker [directorio]` | Investigar Docker. | Contexto activo y clientes Docker. |
| `axiz kube [directorio]` | Investigar aplicaciones Kubernetes. | Selección de contexto/namespace y consultas `kubectl get`. |
| `axiz cloud [directorio]` | Investigar AWS. | Perfil, región, identidad STS y operaciones de lectura. |
| `axiz db [directorio]` | Consultar datos. | Perfiles TOML, clientes SQL/NoSQL y Redis. |
| `axiz api [directorio]` | Probar integraciones. | Clientes HTTP, gRPC, Kafka y pruebas manuales. |
| `axiz ia [directorio]` | Investigar modelos y evaluaciones. | APIs externas, métricas y tareas configuradas. |
| `axiz system [directorio]` | Diagnosticar Fedora. | btop y utilidades locales. |
| `axiz sessions` | Listar sesiones. | Socket tmux del tema activo. |
| `axiz theme [nombre]` | Consultar o cambiar tema. | `axiz-dark`, `catppuccin-mocha`, `tokyo-night`. |
| `axiz settings` | Preferencias y diagnóstico. | Menú y rutas de configuración. |
| `axiz help` / `axiz <comando> --help` | Consultar argumentos. | Referencia de argparse. |
| `axiz update /ruta/al/repo [opciones]` | Actualizar desde código local revisado. | Ejecuta el instalador; no descarga ni hace pull. |
| `bash uninstall.sh [--latest]` | Revertir cambios. | Valida y restaura manifiestos de instalación. |

Los ocho comandos de workspace también aceptan `--detached` para preparar o recuperar una sesión sin adjuntarse a ella. Las entradas internas de la CLI (`_pane`, `_toggle`, `startup`, `context-alert`, `setting`) se reservan para la integración con shell y tmux.

## Developer

### Distribución del espacio de trabajo

```bash
axiz dev "$HOME/projects/payments-api"
```

Se abre el editor y, cuando Codex está disponible y `show_codex` está habilitado, se inicia el agente principal. Con al menos 160 columnas y 42 filas, se crean paneles para Neovim, Codex y la shell del proyecto. En ventanas menores, el agente se sitúa en una ventana independiente. Las ventanas auxiliares se crean al abrir el workspace y las operaciones del proyecto se ejecutan bajo demanda.

| Ventana | Contenido |
| --- | --- |
| `editor` | Neovim, Codex y terminal. |
| `agents` | Agent Deck opcional y creación de worktrees. |
| `git` | LazyGit para cambios, ramas y commits. |
| `tests` | Tareas, lint y pruebas del proyecto. |
| `runtime` | Ejecución, Compose, SAM y tareas de desarrollo. |
| `database` | Selector compartido con Databases. |
| `api` | Selector de Integrations. |
| `environment` | Información de perfiles y entorno Conda. |

### Edición y navegación en Neovim

Se utiliza un único editor para todos los lenguajes. Tree-sitter y el resaltado semántico de LSP proporcionan colores; se habilitan guías de indentación, números de línea, árbol de archivos, pestañas de buffers, diagnósticos y navegación a símbolos mediante LazyVim y sus extensiones. Los archivos se abren sin reformatearlos. EditorConfig y las convenciones del proyecto prevalecen sobre la indentación general. El formateo al guardar está desactivado por defecto.

| Tipo de archivo | Soporte configurado |
| --- | --- |
| Java y Spring Boot | JDTLS, extra Java de LazyVim, símbolos y depuración cuando se dispone de JDK/adaptador. |
| Python | Basedpyright, Ruff, intérprete Conda del proyecto y pruebas/depuración según dependencias. |
| Angular, TypeScript y JavaScript | Extra Angular y TypeScript, HTML, CSS y SCSS; Node y dependencias del proyecto. |
| YAML, JSON, `.properties` | Sintaxis, indentación; LSP YAML/JSON y sintaxis nativa `jproperties`. |
| Dockerfile, Compose, Helm y Terraform | Extras Docker, YAML, Helm y Terraform, validaciones según clientes. |
| SQL, TOML, Bash, XML, Markdown | Sintaxis y extras disponibles; bashls y LemMinX cuando se habilitan. |
| Go, Rust y .NET | Extras opcionales definidos en la lista de lenguajes. |

Se activan los servidores y parsers compatibles con los perfiles. Las funciones de Spring, Angular y otros frameworks no son equivalentes a todos los inspectores de un IDE gráfico. La disponibilidad de formateadores, adaptadores DAP y servidores se verifica con `:Mason` y `:checkhealth`.

| Atajo dentro de Neovim | Acción |
| --- | --- |
| `Espacio e` | Abrir/cerrar Neo-tree. |
| `Espacio f f` | Buscar archivos. |
| `Espacio s g` | Buscar texto en el proyecto. |
| `Espacio c s` | Consultar clases, funciones, métodos y símbolos con Aerial. |
| `gd` | Ir a definición mediante LSP. |
| `Espacio c f` | Formatear código con el formateador disponible. |
| `Espacio g d` | Abrir Diffview. |
| `i` / `Esc` | Entrar en inserción / regresar a modo normal. |
| `:w` | Guardar. |
| `:q` / `:qa` | Cerrar ventana / salir del editor. |
| `:checkhealth` / `:Mason` / `:Lazy` | Diagnosticar, revisar servidores y plugins. |
| `Ctrl+H/J/K/L` | Navegar entre divisiones desde Neovim con vim-tmux-navigator. |

Desde otras aplicaciones se utiliza `Ctrl+B` y las flechas para cambiar de panel sin interceptar atajos nativos. Para abrir una clase Java, un módulo Python o un Dockerfile, se selecciona desde Neo-tree o desde el buscador de archivos. Se revisa el árbol de símbolos, se realiza la modificación, se guarda y se ejecutan las pruebas del proyecto. Para consultar el tipo de archivo activo se utiliza `:set filetype?`.

### Codex, Claude Code y Antigravity

| Cliente | Uso | Modo predeterminado |
| --- | --- | --- |
| Codex | Implementación, refactorización y pruebas. | Workspace-write con aprobación on-request. |
| Claude Code | Consultas técnicas y revisión de propuestas de Codex. | Plan. |
| Antigravity (`agy`) | Segunda opinión y contraste de alternativas. | Plan. |

Dentro de Developer, se pulsa `Ctrl+B` y después una de las siguientes teclas:

| Tecla | Acción |
| --- | --- |
| F1 | Mostrar u ocultar Codex. |
| F2 | Mostrar u ocultar Claude Code. |
| F3 | Mostrar u ocultar Antigravity. |
| F4 | Alternar entre editor y ventana `agents`. |
| F5 | Mostrar u ocultar la terminal del proyecto. |
| F6 | Alternar entre editor y LazyGit. |

Se conserva el proceso del agente al ocultarlo: el panel se mueve a una ventana independiente. Al seleccionar otro agente, se mantiene el anterior. En modo compacto se alternan ventanas completas. `Ctrl+B w` permite consultar también las ventanas ocultas; `Ctrl+B z` amplía o restaura el panel activo.

Para cerrar definitivamente Codex o Claude se utiliza `/exit` en la interfaz del cliente; para Antigravity se consulta `/help` de la versión instalada. Como alternativa para los tres, se selecciona el panel y se utiliza `Ctrl+B x`, con confirmación. Se guardan los cambios y se espera a que terminen las operaciones antes de cerrar. `Ctrl+B d` no cierra los clientes: desconecta el workspace. Si el proceso termina, se puede abrir nuevamente con F1, F2 o F3.

Desde la shell de un proyecto también se admiten las siguientes operaciones; los comandos `--resume` recuperan una conversación si el agente no tiene ya un panel vivo:

```bash
project="$HOME/projects/payments-api"
(cd "$project" && axiz agent codex)
(cd "$project" && axiz agent codex --resume)
(cd "$project" && axiz agent claude --resume)
(cd "$project" && axiz agent agy --resume)
```

Cada cliente gestiona su propio historial. Los comandos configurados son `codex resume --last`, `claude --continue` y `agy -c`, junto con los flags de permisos definidos en `developer.json`. Se ajustan las listas `command` y `resume` en el override local si cambia el contrato de una versión instalada. La recuperación de conversaciones no recupera procesos terminados por un apagado.

Para consultar una alternativa técnica sin iniciar una sesión interactiva, se dispone de un envío puntual:

```bash
axiz consult claude '¿Cómo se puede verificar la idempotencia de un endpoint?'
axiz consult agy '¿Qué alternativa evita duplicar una transacción?'
```

Se solicita confirmación antes de enviar la pregunta. En una ejecución no interactiva, `--allow-send` solo se utiliza si el usuario ya autorizó el envío. Las consultas se ejecutan desde un directorio temporal, sin adjuntar automáticamente archivos del repositorio; Claude deshabilita las herramientas incorporadas y MCP para esta operación. El modo plan y las consultas no constituyen un sandbox de sistema operativo. No se transfieren código restringido, datos de clientes ni credenciales a proveedores no autorizados.

En los repositorios de trabajo se utiliza `AGENTS.md` como fuente común de instrucciones. Se requiere una versión de cada cliente que reconozca ese archivo; en Claude se verifica la sección de instrucciones de proyecto de `/config` y la ausencia de un `CLAUDE.md` aplicable. AXiZ no crea ni modifica archivos de instrucciones en los proyectos.

### Agent Deck y trabajo en paralelo

Agent Deck es opcional. Se abre con `Ctrl+B F4`, se pulsa Enter en el menú `agents` y se administran sus sesiones en el socket `axiz-agent-deck`. Se mantiene separado del servidor de AXiZ y no importa automáticamente los paneles existentes. La opción `W` del menú abre la gestión de worktrees. `Q` vuelve a la shell.

Para una tarea paralela se crea una rama y un directorio de trabajo distintos. Desde la raíz de AXiZ, se ejecuta:

```bash
project="$HOME/projects/payments-api"
(cd "$project" && axiz worktree)
```

Se selecciona la creación y se proporciona una rama nueva y una ruta inexistente, por ejemplo `feat/payment-tests` y `~/projects/payments-tests`. También se puede utilizar Git directamente:

```bash
git -C "$project" worktree list
git -C "$project" worktree add -b feat/payment-tests "$HOME/projects/payments-tests"
axiz dev "$HOME/projects/payments-tests"
```

Las dos alternativas de creación son excluyentes para la misma rama. No se modifican simultáneamente los mismos archivos desde dos agentes. Se revisan cambios y diffs en LazyGit y se ejecutan pruebas antes de integrar ramas. Un worktree separa los archivos, pero no las credenciales ni los servicios compartidos. Al retirar un worktree, se comprueba primero que no existan cambios pendientes y se cierra su sesión.

### Entornos Conda y perfiles de desarrollo

Se detecta Conda mediante PATH, `CONDA_EXE` y ubicaciones habituales de Miniforge, Miniconda o Anaconda. No se crean entornos automáticamente ni se activa `base`. Se puede indicar un entorno existente por nombre o ruta absoluta, seleccionar uno desde el menú o fijar la propiedad `conda` en `developer.local.json`.

```bash
conda env list
axiz dev "$HOME/projects/credit-agent" --conda credit-agent
axiz dev "$HOME/projects/merchant-ui" --conda none
```

`none` evita la activación gestionada, pero no elimina una inicialización personal de Conda. Neovim, sus clientes de programación, shells y tareas utilizan `conda run --no-capture-output --prefix` cuando se selecciona un entorno. Basedpyright recibe su intérprete Python. La CLI de AXiZ conserva el Python de Fedora. Una sesión existente conserva el entorno original; se termina la sesión después de guardar el trabajo antes de cambiarlo. uv se mantiene como alternativa cuando el proyecto lo utiliza explícitamente.

| Perfil | Detección en la raíz | Uso |
| --- | --- | --- |
| `microservices` | `pom.xml`, Gradle, `pyproject.toml`, `package.json`, `.csproj` | Servicios Java, Python, Node y .NET. |
| `serverless` | SAM, Serverless Framework, `host.json` | AWS Lambda y Azure Functions. |
| `angular` | `angular.json` | Frontend Angular. |
| `data-engineering` | `environment.yml`, lock Conda, `dbt_project.yml` | Pipelines y SQL. |
| `data-science` | Notebooks o directorio `notebooks` | Experimentos y análisis Python. |
| `ai-agents` | `langgraph.json`, configuración AgentCore o evaluaciones | Aplicaciones con agentes. |
| `infrastructure` | `.tf`, `Chart.yaml`, `infra/`, `terraform/` | Infraestructura como código. |
| `custom` | Sin coincidencias | Lenguajes globales o configuración manual. |

Los marcadores se evalúan en el nivel raíz. Se pueden combinar perfiles, añadir o retirar marcadores y lenguajes, y registrar tareas particulares en el ejemplo JSON de configuración. No se necesita una clase de configuración por tecnología. En un monorepositorio se selecciona el subproyecto adecuado o se registra un override que combina perfiles. Los lenguajes comunes se añaden a los perfiles detectados. Un lenguaje que no esté contemplado en `config/nvim/init.lua` requiere su integración LSP/plugin correspondiente.

### Ejecución de tareas de proyecto

En `tests` y `runtime` se ofrecen las tareas configuradas, junto con los comandos detectados por los archivos del proyecto. Se utiliza `Ctrl+B w` para seleccionar la ventana por nombre; cada ejecución requiere confirmación. Si existe `Taskfile.yml`, se ofrecen `task --list`, `check`, `test`, `lint`, `run` y `build` cuando correspondan. Las tareas concretas deben existir en el proyecto. Las listas `tasks.tests` y `tasks.runtime` del override contienen nombres visibles y arrays de argumentos literales; no se evalúan como código shell.

Los siguientes tutoriales se aplican a repositorios existentes. Los nombres de proyectos, módulos, funciones, archivos y tareas son referencias de un entorno de desarrollo; no forman parte del código de AXiZ. Los comandos de construcción se ejecutan en un subshell situado en la raíz del proyecto de destino, sin cambiar la raíz de AXiZ en la shell que los invoca. Desde la ventana `runtime` o `tests` se utilizan los mismos comandos directamente, porque su directorio ya es el del proyecto.

#### Microservices: Java y Spring Boot

Se requiere un JDK compatible y Maven o Gradle según el repositorio. Se abre el servicio, se utiliza el árbol de archivos para localizar la clase principal y se consulta `Espacio c s` para navegar por sus métodos. Se revisan errores LSP antes de ejecutar.

```bash
project="$HOME/projects/payments-java"
axiz dev "$project" --conda none
(cd "$project" && ./mvnw test)
(cd "$project" && ./mvnw spring-boot:run)
```

Se utiliza `mvn test` si no existe Maven Wrapper pero Maven está instalado. En un proyecto Gradle se utilizan, según sus tareas, `./gradlew test` y `./gradlew bootRun`. En Neovim se revisan los adaptadores DAP para iniciar una sesión de depuración cuando estén configurados. Se abre Codex con F1 para implementar el cambio, se guarda la clase y se revisan los archivos modificados con F6. La aplicación se detiene con `Ctrl+C` en su terminal de ejecución.

#### Microservices: Python y FastAPI

Se utiliza el entorno Conda registrado y el intérprete asociado a Neovim. El módulo ASGI del comando de ejemplo debe coincidir con el del servicio real.

```bash
project="$HOME/projects/payments-api"
axiz dev "$project" --conda payments-env
(cd "$project" && conda run --no-capture-output -n payments-env python -m pytest)
(cd "$project" && conda run --no-capture-output -n payments-env ruff check .)
(cd "$project" && conda run --no-capture-output -n payments-env python -m uvicorn src.main:app --reload)
```

Se valida la implementación de Codex con las pruebas y se consulta el endpoint real mediante Integrations. Si se requiere almacenamiento local, se abre `database` y se selecciona la conexión. Se detiene Uvicorn con `Ctrl+C`. Los paquetes de FastAPI, pytest y Ruff deben existir en el entorno del proyecto.

#### Microservices: Node.js, TypeScript y .NET

Se abre el proyecto con sus runtimes compatibles. Se respetan los scripts de `package.json` o del archivo `.csproj`, sin instalar runtimes globalmente desde AXiZ.

```bash
project="$HOME/projects/merchant-api"
axiz dev "$project" --conda none
(cd "$project" && npm run)
(cd "$project" && npm test)
```

Para un proyecto .NET se utiliza otro directorio y las tareas `dotnet build` y `dotnet test` cuando corresponda. Se registra el comando de ejecución en `tasks.runtime` del override si no existe una detección nativa. Se revisa el resultado en `tests`, y el código y las configuraciones en Neovim.

#### Serverless: AWS Lambda

Se requiere AWS SAM CLI y, para emulación local de SAM, un Docker daemon autorizado. Se editan el handler, `template.yaml` y los eventos de prueba. La ejecución local no impone una estrategia de despliegue por contenedor en AWS.

```bash
project="$HOME/projects/credit-lambda"
axiz dev "$project" --conda credit-lambda
(cd "$project" && sam validate)
(cd "$project" && sam build)
(cd "$project" && sam local invoke CreditFunction --event events/request.json)
```

`CreditFunction` y `events/request.json` se sustituyen por los identificadores definidos en el template. Si el proyecto expone API Gateway, se puede ejecutar `sam local start-api` y probar sus rutas reales desde Integrations. Se inspeccionan el resultado del handler, las excepciones y los logs. Se utiliza `axiz cloud` para revisar la configuración y observabilidad de una Lambda ya desplegada. No se ejecutan `sam deploy` ni invocaciones remotas automáticamente.

#### Serverless: Azure Functions

Se requiere Azure Functions Core Tools y el runtime del proyecto. Cuando se utilice Azurite u otros emuladores, deben estar configurados previamente según el proyecto.

```bash
project="$HOME/projects/merchant-functions"
axiz dev "$project" --conda none
(cd "$project" && func start)
```

Se consulta la lista de rutas que imprime Functions Core Tools y se prueba la función correspondiente desde Integrations. Se detiene el host con `Ctrl+C`. Para funciones Python se selecciona el entorno Conda apropiado en lugar de `none`. El explorador Cloud de AXiZ está especializado en AWS; Azure CLI se utiliza de forma manual si está instalada.

#### Angular

Se requiere la versión Node compatible con el `angular.json` y `package.json`. Se selecciona el perfil Angular, se abre un componente `.ts`, su template `.html` y estilos `.scss` desde Neo-tree. Los diagnósticos de TypeScript y Angular se verifican con LSP.

```bash
project="$HOME/projects/merchant-ui"
axiz dev "$project" --conda none
(cd "$project" && npm ci)
(cd "$project" && npm test)
(cd "$project" && npm start)
```

`npm ci` presupone un lockfile compatible y descarga las dependencias del proyecto. Se utilizan los scripts reales si el repositorio emplea otro gestor. Se abre en Windows el URL local mostrado por el servidor Angular; no se presupone un puerto fijo. Se detiene con `Ctrl+C` y se revisan los cambios de frontend en LazyGit. Los perfiles se combinan si el repositorio contiene también un backend.

#### Data Engineering

Se requiere el entorno Conda del pipeline, con las librerías de Spark, Polars, dbt o SQL que corresponda. Se abre el código Python, los manifiestos YAML y las consultas SQL. Se evita utilizar credenciales de producción en las tareas de prueba.

```bash
project="$HOME/projects/datalake-pipeline"
axiz dev "$project" --conda datalake
(cd "$project" && conda run --no-capture-output -n datalake python -m pytest)
# En un proyecto dbt con perfiles de laboratorio configurados:
(cd "$project" && conda run --no-capture-output -n datalake dbt compile)
```

Se registra el comando del pipeline de laboratorio en `tasks.runtime` o se utiliza el `Taskfile.yml` existente. Se inspeccionan los resultados y esquemas con Databases; si el pipeline está desplegado en Glue, se consulta su configuración en Cloud. Las validaciones del proyecto se ejecutan antes de cualquier carga de datos. No se crean tablas, buckets ni datasets de forma automática.

#### Data Science

Se selecciona el entorno que contiene Jupyter, las dependencias científicas y los kernels requeridos. Se editan scripts Python y configuraciones en Neovim. Los notebooks se abren con su interfaz nativa cuando no existe un plugin específico.

```bash
project="$HOME/projects/risk-model"
axiz dev "$project" --conda risk-model
(cd "$project" && conda run --no-capture-output -n risk-model python -m pytest)
(cd "$project" && conda run --no-capture-output -n risk-model jupyter lab --ip=127.0.0.1)
```

Se utiliza el enlace autenticado que imprime JupyterLab en una sesión local; no se publica en Git ni se deshabilita su autenticación. Se pueden registrar las tareas de entrenamiento y utilizar MLflow/TensorBoard desde sus herramientas nativas. Se consulta la GPU mediante AI Engineering cuando esté disponible. El entrenamiento y la preparación de datasets quedan bajo control del proyecto.

#### AI Agents

Se selecciona el entorno Python con las dependencias de LangGraph, AgentCore, SDK de agentes u otro framework del proyecto. Se inspeccionan los flujos, herramientas y contratos de entrada/salida. Se utiliza Codex para cambios en el código, no como sustituto del agente de negocio que se está implementando.

```bash
project="$HOME/projects/credit-agent"
axiz dev "$project" --conda credit-agent
(cd "$project" && conda run --no-capture-output -n credit-agent python -m pytest)
axiz ia "$project"
```

En IA se selecciona un servidor de modelos configurado, se prueban entradas no sensibles y se revisan métricas disponibles. Las ventanas `agents`, `evals` y `training` ofrecen las tareas registradas en `connections.toml`; por ejemplo, un pipeline Promptfoo, DeepEval o Ragas del proyecto. Se abren los reportes reales generados por esas tareas. No se sintetizan métricas de evaluación ni se llama automáticamente a proveedores externos.

#### Infrastructure

Se requiere Terraform/OpenTofu, las credenciales autorizadas y los clientes del proveedor. Se editan los archivos `.tf`, manifiestos Kubernetes y charts Helm en Neovim y se revisan las modificaciones con LazyGit.

```bash
project="$HOME/projects/aws-infrastructure"
axiz dev "$project" --conda none
(cd "$project" && terraform fmt -check -recursive)
(cd "$project" && terraform validate)
```

La validación requiere que los plugins y módulos estén inicializados; se realiza `terraform init` únicamente según la configuración revisada del proyecto. Un plan se ejecuta de forma explícita tras verificar cuenta, región, backend y workspace. No se ejecuta `apply`. Cloud permite investigar la infraestructura AWS existente, y Kubernetes los workloads desplegados. Azure se opera con sus herramientas nativas si están disponibles.

#### Perfil personalizado

Se registra en `developer.local.json` un nombre de perfil, los patrones de archivos que lo detectan y los lenguajes que se habilitan. Para un proyecto concreto se indican `profiles`, `languages` y, cuando corresponda, `conda`, `editor` y `tasks`. Se cierra la sesión existente después de guardar el trabajo y se vuelve a abrir para aplicar cambios de configuración. Las listas permiten retirar lenguajes o incorporar otros ya soportados por la configuración del editor. No se modifican las definiciones globales de otros proyectos.

## Containers

Se requiere Docker CLI y acceso autorizado al daemon, mediante Docker Desktop con integración WSL o Docker Engine configurado aparte. No se instala ni arranca el daemon desde AXiZ. El acceso al socket Docker es privilegiado; se verifica el contexto antes de administrar recursos.

```bash
docker context ls
docker context show
axiz docker
```

Se selecciona `Containers (incluye detenidos)` para consultar estado e imágenes asociadas. Se revisan `Images`, `Volumes`, `Networks`, `Storage usage` y `Compose projects` para investigar dependencias y espacio. Se selecciona `Container metrics (snapshot)` para una lectura puntual de CPU y memoria. Desde `Lazydocker` se inspeccionan los logs y métricas de un contenedor en ejecución y se navega entre servicios Compose; la herramienta también permite operaciones de escritura.

En un proyecto que ya disponga de Compose se puede levantar únicamente la infraestructura definida en sus servicios y después ejecutar la aplicación desde `runtime`. Si el propio proyecto proporciona una composición completa, se utiliza esa configuración:

```bash
project="$HOME/projects/payments-api"
# Los nombres postgres y redis deben existir en el compose del proyecto.
docker compose --project-directory "$project" -f "$project/compose.yaml" config --services
docker compose --project-directory "$project" -f "$project/compose.yaml" up -d postgres redis
# Alternativa, solo si el proyecto define también el servicio de aplicación:
docker compose --project-directory "$project" -f "$project/compose.yaml" up -d --build
# Reutilización de imágenes existentes, si el proyecto soporta esta modalidad:
docker compose --project-directory "$project" -f "$project/compose.yaml" up -d --no-build
docker compose --project-directory "$project" -f "$project/compose.yaml" ps
```

Estas modalidades pertenecen al proyecto inspeccionado, no a AXiZ. Los scripts de precarga y puertos corresponden a ese Compose. Se selecciona el contenedor afectado en Lazydocker para revisar logs y reinicios. No se ejecutan `prune`, borrado de volúmenes, reinicio de contenedores ni otros cambios automáticamente.

## Kubernetes

Se requiere un kubeconfig autorizado, `kubectl` compatible y RBAC que permita las consultas necesarias. K9s, Stern y Helm complementan el inspector. Se empieza en Deployments del namespace seleccionado.

```bash
kubectl config get-contexts
axiz kube
```

### Investigación de un Deployment

- Se selecciona contexto y namespace, después el Deployment afectado. Se revisan las réplicas listas y actualizadas.
- Se abre `Deployment · manifiesto JSON (valores ocultos)` para revisar la estrategia, imagen y plantilla de pods.
- Se navega a `replicasets` y `pods`. Dentro de un pod se selecciona `Detalles y contenedores` para comprobar reinicios, estado, probes, montajes y requests/limits.
- Se selecciona `Logs` y el contenedor; se eligen los últimos 200 registros o la instancia anterior. Para métricas se necesita Metrics Server. Stern permite seguir logs del Deployment tras confirmación.
- Se abre `configmaps` para consultar las claves y, de forma explícita, sus valores. `secrets` solo lista referencias; no se obtienen los objetos Secret ni se muestran valores.
- Se navega a `persistentvolumeclaims`, `PersistentVolumes` y `StorageClasses` para comprobar los volúmenes y su enlace. Se contrasta el montaje con el manifiesto del pod.
- Se revisan `services`, `endpointslices`, `ingresses`, `httproutes`, `hpa`, `pdb`, `networkpolicies`, `rolebindings`, `serviceaccounts`, `Nodes` y `events` según la investigación.
- Se selecciona `Actualizar relaciones` para repetir la consulta tras un cambio observado. K9s se abre desde el menú de Deployments en modo `--readonly` para navegación adicional.

Las relaciones Deployment → ReplicaSet → Pod se calculan mediante `ownerReferences` por UID. Las configuraciones se obtienen a partir de `env`, `envFrom`, volúmenes y referencias declaradas. Los Services se relacionan mediante selectores o EndpointSlices; los demás recursos utilizan sus campos de referencia disponibles. No se presupone una relación por similitud de nombres. Los recursos inaccesibles se indican; no se interpretan como inexistentes.

Para contrastar resultados con el cliente nativo se utiliza un contexto y namespace explícitos:

```bash
contexto=development
namespace=payments
kubectl --context "$contexto" -n "$namespace" get deployments
kubectl --context "$contexto" -n "$namespace" get pods
kubectl --context "$contexto" -n "$namespace" get pvc
kubectl --context "$contexto" -n "$namespace" get events --sort-by=.lastTimestamp
```

Se sustituyen los valores por los autorizados. El inspector no ejecuta `apply`, `delete`, `exec` ni lee Secret. La cobertura de operadores, CRD, referencias entre namespaces y almacenamiento específico depende del clúster. La información de Helm se limita al inventario del namespace. Los logs y ConfigMaps pueden contener datos sensibles aunque se oculten ciertos campos de los manifiestos. El modo readonly de K9s no reemplaza RBAC.

## Cloud

Explorador de infraestructura AWS mediante operaciones de lectura de AWS CLI. Se requiere un perfil, una región y permisos IAM adecuados. No se inicia sesión automáticamente.

```bash
aws configure list-profiles
# Cuando se utiliza AWS IAM Identity Center y el perfil ya está configurado:
aws sso login --profile development
axiz cloud
```

Si el perfil todavía no existe, se configura mediante `aws configure sso`. En el explorador se seleccionan el perfil y la región. Se comprueba la identidad STS mostrada y se confirma la apertura del inventario. Los valores de cuenta y región no se deducen del nombre del proyecto.

| Área | Inventario |
| --- | --- |
| Compute y contenedores | EC2, EBS, Lambda, ECS, ECR y EKS. |
| Networking | VPC, subnets, Security Groups, route tables y NAT Gateways. |
| Datos | S3, RDS, DynamoDB, Glue jobs/crawlers y Athena workgroups. |
| Integraciones | API Gateway REST/v2, SQS, SNS, EventBridge y Step Functions. |
| Seguridad y observabilidad | Roles IAM, CloudWatch Log Groups y alarmas. |
| IA | Modelos Bedrock, runtimes y gateways AgentCore. |

### Investigación de una Lambda

Se selecciona `Lambda` y la función que se investiga. En `Consultar configuración` se revisan runtime, memoria y timeout. Se consulta `Versions` para identificar versiones publicadas, `Event source mappings` para conocer fuentes de eventos y `Resource policy (metadatos)` para revisar la política de invocación tras confirmación. Se selecciona `Execution role` para consultar el rol y las políticas adjuntas, y `VPC / security groups / subnets` para revisar la red. Finalmente, se consultan `CloudWatch Logs` y `CloudWatch Metrics` bajo demanda; las métricas de Lambda incluyen invocaciones, errores y duración media de la última hora.

Para verificar el destino y contrastar el inventario:

```bash
perfil=development
region=us-east-1
aws --profile "$perfil" --region "$region" sts get-caller-identity
aws --profile "$perfil" --region "$region" lambda list-functions \
  --query 'Functions[].{Name:FunctionName,Runtime:Runtime,Memory:MemorySize}'
```

En EC2 se consultan los volúmenes, security groups y AMI; en ECS los servicios y tasks; en EKS los node groups; en ECR las imágenes; en S3 la configuración de ubicación, versionamiento, cifrado y acceso público; en API Gateway sus recursos, stages, rutas e integraciones. AgentCore incorpora consultas de versiones, endpoints y targets de gateway. Algunos tipos ofrecen únicamente inventario y configuración JSON. No se resuelve un grafo universal de dependencias AWS.

Se dispone de las ventanas `terraform` y `terminal` para comandos manuales. No se presupone que hereden la selección realizada en el explorador; se indica el perfil y región explícitamente. TAWS se abre como cliente opcional en modo readonly. Las consultas de métricas, logs y recursos pueden tener costo; se ejecutan según los permisos y necesidades de investigación. Azure se utiliza mediante sus clientes propios, no mediante el inventario AWS.

## Databases

Se utilizan perfiles locales de conexión definidos en `connections.toml`, con los ejemplos de `config/axiz/connections.toml.example`. Se requiere que las bases de datos existan, tengan conectividad y dispongan de identidades de lectura autorizadas. No se aprovisionan servidores, esquemas ni datos de prueba desde AXiZ.

```bash
axiz db
```

En el menú se selecciona `Conexión configurada (cliente nativo)` y el perfil correspondiente. Se revisan ambiente, motor y destino antes de confirmar. La ventana `database` de Developer utiliza el mismo selector. Los clientes avanzados se pueden configurar con sus propios perfiles de conexión.

### PostgreSQL

Se selecciona un perfil `postgres`. Si Harlequin está disponible se ofrece su IDE SQL; como alternativa se abre `psql`. La conexión nativa solicita la contraseña y establece la preferencia de transacciones de solo lectura; se utiliza de todas formas un rol de lectura real. Se prueban primero consultas que no dependen de datos específicos:

```sql
SELECT current_database(), current_user;
SELECT version();
```

Se consulta después el esquema, índices y tablas autorizadas. `EXPLAIN` permite investigar un plan sin ejecutar la consulta; `EXPLAIN ANALYZE` sí la ejecuta y se reserva para casos aprobados. En psql se utiliza `\dt` para listar tablas, `\d nombre_tabla` para describir una tabla y `\q` para salir. En Harlequin se utiliza el explorador y el editor SQL, según los atajos de su versión.

### MySQL / MariaDB

Se selecciona un perfil `mysql`. El cliente nativo solicita contraseña; para Harlequin se configura previamente un perfil nativo y se referencia mediante `harlequin_profile`. Para destinos remotos se requiere TLS con una CA y verificación de identidad.

```sql
SELECT DATABASE(), CURRENT_USER();
SHOW TABLES;
```

Se exploran columnas e índices con `SHOW COLUMNS FROM nombre_tabla` y `SHOW INDEX FROM nombre_tabla`; se utiliza `EXPLAIN` sobre consultas autorizadas. Se sale mediante `exit`. Las restricciones de escritura se aplican en los grants del motor, no en el menú.

### MongoDB

Se selecciona un perfil `mongo`, con `auth_db` según la base de autenticación. Se abre `mongosh` y se revisan las colecciones disponibles:

```javascript
show collections
// Solo sobre una colección existente y autorizada:
db.events.find({}, { _id: 1 }).limit(5)
```

Se utilizan `getIndexes()` y `explain()` sobre la colección o consulta seleccionada para investigar índices y planes. Vi Mongo se ofrece como cliente opcional con sus propios perfiles para explorar documentos y agregaciones. Se sale de mongosh con `exit`. No se visualizan ni exportan automáticamente documentos completos.

### Redis

Se selecciona un perfil `redis`. Se solicita la contraseña si `auth` está habilitado. Se abre el inspector y se selecciona `SCAN: page of keys`. Se revisa el cursor siguiente y se selecciona una clave para consultar tipo, TTL y tamaño estimado. `INFO memory`, `INFO stats`, `LATENCY LATEST` y `DBSIZE` permiten investigar consumo de memoria, operaciones y latencia disponible.

En `Native CLI` se pueden contrastar las consultas de lectura con el cliente Redis/Valkey:

```text
SCAN 0 COUNT 100
TYPE clave
TTL clave
MEMORY USAGE clave
INFO memory
INFO stats
LATENCY LATEST
DBSIZE
```

Se sustituye `clave` por una clave autorizada obtenida del SCAN. `COUNT` es una sugerencia de tamaño de página; se repite el cursor hasta que vuelva a 0 cuando se requiere completar el recorrido. Un TTL de -1 indica que no existe expiración y -2 que la clave no existe. El inspector no ejecuta `KEYS *`, `MONITOR` ni comandos de modificación. La cuenta ACL debe restringir las operaciones efectivas.

## Integrations

Se utiliza este espacio para investigar contratos HTTP/REST, GraphQL, gRPC y Kafka. Posting requiere una colección o URL autorizada; grpcurl necesita un servicio accesible, con reflection o su definición `.proto`; kcat requiere el broker y configuración de autenticación correspondientes. Los servicios y brokers pertenecen a los proyectos externos.

```bash
axiz api
```

### HTTP y GraphQL

Se selecciona `HTTP / REST / GraphQL · Posting`. Se registra la URL del servicio, método, headers y cuerpo de acuerdo con su contrato. Para una primera prueba se utiliza una operación GET de solo lectura, se confirma el destino y se ejecuta la petición desde la interfaz. Se inspeccionan el estado HTTP, headers, cuerpo y tiempo de respuesta. En GraphQL se registra la operación y sus variables conforme al esquema del servicio. Los tokens se gestionan en la configuración del cliente y no en el repositorio AXiZ.

Se puede contrastar una ruta real desde la terminal (la variable se define con un endpoint de laboratorio existente):

```bash
url='http://127.0.0.1:8000/health'
curl -fsS --max-time 10 -i "$url"
```

Este ejemplo solo aplica a un servicio que publique `/health`. Se espera el código y cuerpo especificados por su contrato; AXiZ no provee esa ruta. En la ventana `testing` se ejecutan suites Hurl o k6 del proyecto. No se generan ni se ejecutan pruebas de carga automáticamente.

### gRPC

Se abre la ventana `grpc` o se selecciona `gRPC · reflection`. Se introduce `host:port`, se confirma la conexión y se listan los servicios. Se selecciona el nombre del servicio para describir métodos y mensajes. Si no hay reflection, se usa la definición `.proto` del proyecto en la terminal:

```bash
grpcurl -plaintext 127.0.0.1:50051 list
```

El ejemplo sin TLS se limita a un servidor local de laboratorio con reflection. Las invocaciones concretas requieren el método y payload reales. Para un servicio remoto se utiliza TLS y los parámetros de autenticación autorizados.

### Kafka y pruebas de integración

Se registra un perfil `[kafka.*]` en `connections.toml`, con brokers y ruta al archivo de configuración nativo de kcat. El archivo nativo contiene las opciones TLS/SASL necesarias y queda protegido fuera del checkout. Se abre `Kafka · topics, partitions, consume`, se selecciona el perfil y `Topics and partitions`. Para investigar mensajes se introduce topic y partición, y se confirma `Read up to 20 recent messages`. Se utiliza lectura acotada sin registrar un consumer group para ese consumo; no se publica ningún evento automáticamente.

En la ventana `testing` se ejecutan las pruebas del contrato existente:

```bash
project="$HOME/projects/payments-api"
(cd "$project" && hurl --test suite.hurl)
# Solo en un destino de carga explícitamente autorizado:
(cd "$project" && k6 run script.js)
```

Los archivos deben existir en el proyecto. Las pruebas de carga pueden afectar la disponibilidad y no se lanzan contra producción por defecto. HTTPie y websocat permiten complementar las consultas manuales.

## AI Engineering

Se agrupan vLLM, Ollama y Hugging Face en Model Explorer. Se requiere un servidor accesible o un catálogo autorizado. No se instala el motor, no se descargan modelos y no se realizan inferencias al abrir el layout. Se definen perfiles `model` en `connections.toml`; si no hay perfiles, se ofrecen los endpoints locales habituales de Ollama y vLLM como opciones, sin conectarse automáticamente.

```bash
axiz ia "$HOME/projects/credit-agent"
```

| Ventana | Función |
| --- | --- |
| `models` | Inventario e inspección. |
| `serving` | Métricas y estado del servidor. |
| `playground` | Comparación de dos modelos. |
| `agents` | Ejecución de tareas de agentes y apertura de trazas. |
| `evals` | Ejecución de tareas de evaluación y apertura de reportes. |
| `training` | Tareas de entrenamiento e interfaces nativas de seguimiento. |
| `gpu` | GPU local, cuando esté disponible. |
| `terminal` | Consola del proyecto. |

### vLLM

Se selecciona `vLLM / Ollama / compatible OpenAI` y el perfil del servidor vLLM. En `Estado / versión` se verifica conectividad y versión; en `Inventario e inspección de modelos` se consultan los identificadores expuestos. En `Serving metrics` se obtienen dos muestras de `/metrics`. Se calculan tasas de generación y medias a partir de los contadores disponibles, además de solicitudes en ejecución/espera, gauges de KV cache y ratio de prefix cache. Los contadores que retroceden no se utilizan para calcular deltas. No se inventa p95, TPOT o TTFT cuando la serie no está disponible.

En `Playground · chat` se selecciona el modelo, se introduce un prompt no sensible y los límites de generación; se confirma el envío. Se revisan la respuesta, el tiempo total y los tokens de salida disponibles. `Embeddings` permite comprobar cantidad y dimensiones de los vectores en modelos compatibles.

### Ollama

Se selecciona el perfil local o remoto. Se consultan los modelos descargados (`/api/tags`) y los cargados en memoria (`/api/ps`). Se selecciona un modelo para consultar su configuración mediante `/api/show`, incluidas cuantización, detalles y tamaño cuando el servidor los publica. `Serving metrics` muestra la información de modelos activos que devuelve Ollama. El chat y embeddings requieren una acción explícita; el tiempo y los tokens de generación provienen de la respuesta del motor.

### Hugging Face

Se selecciona `Hugging Face Hub / cache / endpoints`. En `Model Hub` o `Dataset Hub` se introduce un término de búsqueda y se confirma la consulta; se inspecciona la ficha devuelta. Se consultan metadatos y licencias cuando estén publicados. En `Local cache` se invoca `hf cache ls --revisions` y en `Inference Endpoints` se invoca `hf endpoints ls` con la autenticación del cliente HF. Se requiere `hf` para estas últimas dos operaciones. El token opcional `HF_TOKEN` se configura fuera de Git. No se descarga ni se elimina ningún modelo automáticamente.

### Comparación, agentes y entrenamiento

En `playground` se seleccionan dos pares servidor/modelo. Se introduce el mismo prompt, temperatura y máximo de tokens y se confirma el envío a ambos destinos. Se comparan el contenido y los tiempos observados; la velocidad de generación informada por Ollama y la velocidad calculada por tiempo total para APIs compatibles OpenAI se presentan como métricas distintas. Las muestras no son un benchmark estadístico ni un cálculo de percentiles.

Para desarrollar un agente se registran las tareas de ejecución, evaluación y entrenamiento en las secciones `[jobs.agents.*]`, `[jobs.evals.*]` y `[jobs.training.*]` de `connections.toml`. Se abre el layout con el directorio del proyecto que contiene los scripts. Se selecciona la tarea de la ventana correspondiente y se confirma. Se pueden utilizar los entornos Conda propios mediante `conda run`, tal como se muestra en el archivo de ejemplo. Para revisar resultados se selecciona `Abrir reporte/traza local` y se indica un archivo JSON, JSONL, CSV o texto existente (hasta 8 MiB). Promptfoo, DeepEval, Ragas, MLflow y TensorBoard son dependencias de los proyectos, no del núcleo de AXiZ.

En `gpu` se selecciona nvtop o nvidia-smi. Se observan únicamente los recursos locales visibles en WSL; la GPU de un servidor remoto necesita telemetría independiente. Las interfaces web de MLflow/TensorBoard, si se utilizan, se inician manualmente en un puerto local protegido. No se abren puertos ni se exponen dashboards de AXiZ.

### APIs externas utilizadas por el visor

AXiZ es cliente de estas APIs; no implementa los endpoints. Se muestran en el orden de consulta típico. Los resultados dependen de la versión y capacidades del servidor.

| Motor | Método y ruta | Función técnica y funcional |
| --- | --- | --- |
| vLLM | `GET /health`, `GET /version` | Verificar disponibilidad y versión. |
| vLLM / compatible OpenAI | `GET /v1/models` | Identificar modelos disponibles. |
| vLLM | `GET /metrics` | Obtener series Prometheus para las muestras de inferencia. |
| vLLM / compatible OpenAI | `POST /v1/chat/completions` | Generar respuesta a un prompt tras confirmación. |
| vLLM / compatible OpenAI | `POST /v1/embeddings` | Consultar embeddings de un modelo compatible. |
| Ollama | `GET /api/version` | Verificar versión. |
| Ollama | `GET /api/tags`, `GET /api/ps` | Inventario de modelos y estado cargado. |
| Ollama | `POST /api/show` | Detalles del modelo seleccionado. |
| Ollama | `POST /api/chat` | Inferencia de conversación, sin streaming en el visor. |
| Ollama | `POST /api/embed` | Embeddings y verificación dimensional. |
| Hugging Face Hub | `GET /api/models`, `GET /api/datasets` | Búsqueda acotada de recursos por término. |
| Hugging Face Hub | `GET /api/models/{id}`, `GET /api/datasets/{id}` | Inspección del recurso seleccionado. |

Se utiliza HTTPS fuera de loopback, con validación de certificados. Las URLs no incluyen credenciales, query ni fragmento; el cliente no sigue redirecciones y limita las respuestas a 8 MiB. Si se declara `token_env`, se requiere el valor de esa variable para conectar. No se almacenan tokens o respuestas remotas de forma persistente desde el inspector.

## System

Se consulta el estado de los recursos de Fedora WSL, no el inventario completo del host Windows.

```bash
axiz system
```

Se abre btop para revisar CPU, memoria, swap, red, disco y procesos. Se identifica el proceso que consume recursos y se revisa su comando antes de realizar cualquier acción. Se utiliza la ventana `diagnostics` para seleccionar `Services`, `Journal (last 200)`, `Listening sockets`, `Disk usage`, `Disk explorer · ncdu (read-only)` o `Logs · lnav (select file)`. Las consultas a systemd requieren que esté habilitado.

Para contrastar la causa de consumo se pueden utilizar los comandos locales:

```bash
free -h
df -h
ss -ltn
ps -eo pid,comm,%cpu,%mem --sort=-%cpu | head -n 15
```

Se usa ncdu en modo lectura para investigar el directorio que ocupa espacio y lnav para leer el archivo de log seleccionado. Los sensores y la GPU del host pueden no estar visibles desde WSL. Los recursos Docker y los pods se investigan en sus espacios específicos.

## Pruebas

### Suite automatizada

Se ejecuta la suite desde la raíz, sin credenciales cloud, modelos descargados ni servicios de datos. Se requiere Python 3.11 o posterior. Para incluir las pruebas de shell, Bats y tmux real, se instalan las herramientas de validación disponibles en Fedora:

```bash
sudo dnf install -y python3 zsh bats tmux lua ShellCheck shfmt
bash tests/run.sh
```

El comando ejecuta `tests/validate.sh` y `tests/tmux-smoke.sh`: sintaxis, pruebas Python, Bats si está disponible, construcción y verificación reproducible de la release, y prueba tmux con ejecutables simulados. Las validaciones opcionales se indican como omitidas si faltan herramientas. La prueba tmux no necesita clientes reales ni invoca servicios remotos. El comando incluye ShellCheck y shfmt si están instalados; CI ejecuta las mismas comprobaciones en Linux y añade las validaciones Fedora y PowerShell en los entornos correspondientes. El directorio `dist/` contiene los artefactos generados y se excluye de Git.

### Pruebas funcionales de la CLI

Al no existir un servidor HTTP propio, las pruebas principales se realizan mediante comandos de AXiZ. Las siguientes pruebas verifican el contrato de entrada/salida sin instalar nada:

| Prueba | Entrada | Resultado esperado |
| --- | --- | --- |
| Versión | `python3 bin/axiz --version` | `Axiz Dev Terminal 1.3.0` y salida 0. |
| Referencia | `python3 bin/axiz help` | Los ocho comandos de workspace y opciones de navegación; salida 0. |
| Banner | `python3 bin/axiz banner` | Logo y texto `INNOVATION SERVICES S.A.C.`; salida 0. |
| Opciones de instalación | `bash install.sh --help` | Ayuda sin cambios de configuración. |
| Rechazo de opciones | `bash install.sh --not-valid` | Error de opción desconocida; salida distinta de 0. |

Se comprueba la salida de los comandos en una shell normal. Para la verificación instalada se utiliza `axiz doctor` y `axiz home`, se abre Developer en un proyecto de laboratorio, se prueba el movimiento F1–F6, el retorno a Home y la recuperación de sesión. Se comprueban las configuraciones personales mediante una reinstalación y un rollback en un usuario o distribución WSL desechable. Se utilizan permisos de lectura para las pruebas de recursos externos.

### Pruebas HTTP de los servidores de modelos (opcionales)

Estas pruebas solo aplican si los servidores externos están disponibles en loopback y no requieren token. Sirven para diagnosticar el contrato que consume el visor. Los fragmentos de respuesta son esquemas mínimos orientativos, no resultados de ejecución incluidos en el repositorio. No se levanta un servidor de prueba propio ni se requiere ejecutar estas llamadas para instalar AXiZ.

**vLLM: estado e inventario.** Se envía GET sin cuerpo. Se verifica el estado de salud y se extraen los identificadores del inventario real:

```bash
curl -fsS --max-time 10 http://127.0.0.1:8000/health
curl -fsS --max-time 10 http://127.0.0.1:8000/v1/models | jq '.data[].id'
```

Se espera HTTP 2xx; `/health` puede devolver cuerpo vacío. `/v1/models` devuelve un objeto con `data`, cuyos elementos contienen `id`, por ejemplo `{"data":[{"id":"nombre-del-modelo"}]}`. Se compara ese inventario con la vista `models` de AXiZ. Para verificar la presencia de métricas se consulta `curl -fsS --max-time 10 http://127.0.0.1:8000/metrics`; se espera texto Prometheus, no JSON.

**Ollama: inventario y modelos cargados.** Se envían GET sin cuerpo:

```bash
curl -fsS --max-time 10 http://127.0.0.1:11434/api/tags | jq '.models'
curl -fsS --max-time 10 http://127.0.0.1:11434/api/ps | jq '.models'
```

Se espera un objeto `{"models":[...]}`. Una lista vacía es válida si no hay modelos descargados o cargados respectivamente. Se compara con los estados de AXiZ (`On disk` / `Loaded`).

**Ollama: detalles de un modelo.** Se selecciona un nombre realmente devuelto por el inventario y se envía como JSON. La consulta no inicia una conversación:

```bash
modelo='nombre-del-modelo-existente'
jq -n --arg model "$modelo" '{model:$model}' | \
  curl -fsS --max-time 10 -H 'Content-Type: application/json' \
    --data-binary @- http://127.0.0.1:11434/api/show | jq '.details'
```

La respuesta esperada incluye `details` cuando la versión del motor los publica; contiene metadatos como cuantización y familia. Un nombre no disponible produce un error HTTP, que debe notificarse en el inspector. Se verifica que no se muestren inventarios ficticios al fallar la conexión.

**Inferencia bajo demanda.** Desde `axiz ia` se utiliza el Playground con un modelo ya disponible y un prompt de laboratorio. Se confirma la petición y se comprueban el texto, tiempo y contadores reales. Para una API compatible OpenAI, el contrato de petición es `model`, `messages`, `stream`, `max_tokens` y `temperature`; la respuesta contiene `choices[].message` y, si se publica, `usage.completion_tokens`. Para Ollama se consulta `message`, `eval_count` y `eval_duration`. Se evita ejecutar inferencia automáticamente en la suite offline, porque consume recursos y puede generar costos.

### Pruebas de aceptación en Fedora WSL

Se comprueban el perfil Windows Terminal y la fuente, el inicio de Home, la navegación por atajos, el IDE con archivos Java/Python/Angular/YAML, la apertura/ocultación/cierre/recuperación de los tres agentes, la selección Conda y la ejecución de pruebas reales de un proyecto. Se repite la apertura del workspace y se verifica que no se duplique la sesión. En una cuenta de laboratorio se contrasta Docker, un Deployment con ConfigMap y PVC, un perfil AWS de lectura, las cuatro bases de datos, Posting y los endpoints de IA utilizados. La integración con Windows y clientes de terceros requiere un entorno real; las pruebas offline no la certifican.

## Seguridad y operación

Se utilizan identidades IAM/RBAC y cuentas SQL/MongoDB/Redis de mínimo privilegio. Las advertencias de producción dependen de los nombres de entornos o contextos; no son una política de autorización. El modo readonly de las herramientas nativas no sustituye permisos efectivos. Los comandos de shell, editores y agentes pueden realizar otras operaciones de acuerdo con sus permisos; no se deshabilitan sus mecanismos de aprobación.

Se evitan secretos en argumentos, URLs, historial, configuración de ejemplo y Git. Los inspectores ocultan ciertos campos de alto riesgo, pero no constituyen un sistema DLP. Los logs, resultados, ConfigMaps y respuestas de agentes pueden contener datos sensibles. Las herramientas externas conservan su propio almacenamiento y políticas de retención. Se verifica el contexto antes de utilizar clientes que puedan escribir. Atuin se configura para historial local sin sincronización automática; se conserva una integración personal si ya existe. Direnv solo se habilita mediante preferencia y exige `direnv allow` por proyecto.

### Tema y diagnóstico

```bash
axiz theme
axiz theme axiz-dark
axiz settings
axiz doctor
```

Los temas coordinan Starship, fzf, tmux, LazyGit, btop y Yazi. Neovim aplica su esquema al abrirse. Se selecciona el esquema equivalente en Windows Terminal para sincronizar los colores de la ventana. Las opciones son `axiz-dark`, `catppuccin-mocha` y `tokyo-night`. La selección persiste; cada tema usa un socket tmux independiente. Se abre una nueva Zsh (`exec zsh`) tras modificar preferencias, evitando reemplazar una shell que tenga trabajo en curso.

| Síntoma | Comprobación |
| --- | --- |
| No aparece Home | Se comprueba que la shell sea Zsh interactiva, fuera de tmux/SSH y con `banner` habilitado. |
| Iconos incorrectos | Se selecciona JetBrainsMono Nerd Font Mono en el perfil Windows Terminal. |
| Cliente no encontrado | `axiz doctor`; se instala el cliente compatible desde DNF o su fuente oficial. |
| IDE sin colores o LSP | `axiz ide setup`, `:Lazy`, `:Mason`, `:checkhealth`, versión Neovim y runtimes. |
| Agente no abre | Se verifica la CLI nativa y autenticación, el flag de modo plan y el PATH, luego se prueba F1–F3. |
| Sesión no cambia de entorno | Se guarda el trabajo y se termina la sesión anterior; se vuelve a abrir con `--conda`. |
| Atajo Alt no funciona | Se utiliza `axiz` o el comando directo; se verifica el perfil Windows y el widget Zsh. |
| Conexión rechazada | Se comprueba perfil, TLS, credenciales, conectividad y permisos; no se deshabilita TLS para destinos remotos. |

### Actualización y desinstalación

Se obtiene una copia revisada de la nueva versión, se guardan los cambios y se desconectan o terminan las sesiones afectadas. Desde su raíz se ejecuta:

```bash
bash install.sh --with-clients
# Alternativa desde la CLI, usando el checkout local revisado:
axiz update "$PWD" --with-clients
```

Se conserva la ruta de configuración anterior y se actualizan los archivos gestionados. Los antiguos modos `workspace`, `git` y `ops` ya no forman parte de la CLI pública. Las preferencias, conexiones e historiales locales no se reemplazan; las sesiones existentes pueden necesitar recrearse. No se realiza un pull automático.

Los respaldos se guardan en `${XDG_STATE_HOME:-$HOME/.local/state}/fedora-dev-terminal/backups/`. Se conserva el destino de `.zshrc` si es un enlace simbólico. Para revertir los cambios desde el checkout:

```bash
bash uninstall.sh --latest
# Alternativa para restaurar todas las instalaciones registradas:
bash uninstall.sh
```

La restauración comprueba los archivos y sus hashes; se detiene si existen modificaciones personales posteriores. No se eliminan paquetes DNF, entornos uv, fuentes, historial de Atuin ni sesiones tmux compartidas. Los pasos adicionales de recuperación se consultan en el informe `LEEME.txt`. El instalador autocontenido admite `--uninstall`.

## Mantenimiento del repositorio

Se modifica la configuración declarativa en `config/`, las ventanas en `layouts/` y el código de cada inspector en `config/axiz/lib/`. El código del instalador y la CLI se mantiene separado de los archivos de preferencias personales. Los temas, banner y release se regeneran mediante los scripts de `tools/` cuando se modifica su fuente. `README.md` contiene la documentación del proyecto y `LICENSE` la licencia del código.

Se prepara el instalador distribuible desde la raíz:

```bash
bash tests/run.sh
python3 tools/build-release.py
```

El workflow de CI incluye comprobaciones de Bash, Python, Zsh, Bats y Lua, pruebas tmux, configuración en un contenedor Fedora y parsing PowerShell en Windows. El contenedor se utiliza para validar partes del código, no para desplegar AXiZ. El workflow de release ejecuta CI antes de publicar un tag `vX.Y.Z` que coincida con `VERSION` y genera el `.sh` y su SHA-256. Los binarios de release permanecen fuera de la rama principal.

Se revisa el conjunto de archivos antes de publicar:

```bash
git status --short
git diff --check
git add .
git diff --cached --stat
```

En `.gitignore` se excluyen preferencias locales, conexiones, tokens, historiales, directorios de agentes, archivos de instrucciones privados, cachés y `dist/`. Se conservan código, ejemplos de configuración sin secretos, pruebas, workflows y logo necesario para regenerar el banner. No se incluyen binarios de terceros, plugins descargados, modelos ni resultados de pruebas.

## Licencia y dependencias externas

El código se distribuye bajo MIT, según `LICENSE`. El logotipo AXiZ y su marca quedan fuera de la licencia del código; su publicación requiere la autorización correspondiente. El banner se genera con `tools/build-banner.py` a partir del logo; Pillow solo es necesario para regenerarlo. Las fuentes y herramientas externas conservan sus respectivas licencias.

Se consultan las referencias oficiales para instalaciones adicionales: [LazyVim](https://www.lazyvim.org/), [Conda](https://docs.conda.io/), [Task](https://taskfile.dev/), [K9s](https://k9scli.io/), [AWS CLI](https://docs.aws.amazon.com/cli/), [Harlequin](https://harlequin.sh/), [Posting](https://posting.sh/), [Vi Mongo](https://github.com/kopecmaciej/vi-mongo), [vLLM](https://docs.vllm.ai/), [Ollama](https://docs.ollama.com/), [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli) y [Windows Terminal JSON fragment extensions](https://learn.microsoft.com/windows/terminal/json-fragment-extensions). Las versiones de los clientes, runtimes y dependencias deben ser compatibles con los proyectos que se ejecuten.
