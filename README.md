# AXiZ Dev Terminal

Entorno de ingeniería para Fedora en WSL. Reúne una terminal de uso diario y ocho espacios de trabajo especializados, con una configuración común de Zsh, Starship y tmux. El banner Unicode reproduce el logotipo de AXiZ Innovation Services S.A.C.

El proyecto parte de una idea sencilla: abrir Fedora debe seguir siendo rápido. Las herramientas de desarrollo, infraestructura y diagnóstico se abren cuando se necesitan, no al iniciar la shell.

**Versión:** 1.3.0 · **Plataforma:** Fedora Linux en WSL2 (x86_64 / aarch64) · **Interfaz:** Windows Terminal + Zsh

## Contenido

- [Instalación y actualización](#instalación-y-actualización)
- [Inicio y navegación](#inicio-y-navegación)
- [Espacios de trabajo](#espacios-de-trabajo)
- [Conexiones y configuración](#conexiones-y-configuración)
- [Seguridad](#seguridad)
- [Mantenimiento y desinstalación](#mantenimiento-y-desinstalación)
- [Estructura, pruebas y releases](#estructura-pruebas-y-releases)

## Instalación y actualización

### Requisitos

- Windows 11 con WSL2 y una distribución Fedora actual que tenga DNF y repositorios activos.
- Windows Terminal instalado en Windows. La configuración de Linux también funciona sin él, pero no se aplicarán su perfil ni su tipografía.
- Usuario Linux normal con acceso a `sudo`, conexión a los repositorios de Fedora y GitHub, y Python 3.11 o posterior (el instalador instala Python si hace falta).
- Para la automatización de la fuente y del perfil de Windows, interoperabilidad WSL y PowerShell habilitados. Los recursos externos que se consulten después deben existir y estar accesibles.

### Instalar desde el repositorio

Clona o descomprime el código dentro del sistema de archivos de Fedora; por ejemplo, en `~/src/axiz-dev-terminal`. Desde la carpeta del proyecto:

```sh
bash install.sh --with-clients
```

No ejecutes el instalador completo con `sudo`. El script lo solicita para las operaciones de DNF y el cambio de shell. La opción `--with-clients` añade clientes de usuario distribuidos por PyPI, aislados con `uv tool`. Si prefieres únicamente DNF y los fallbacks verificados, omítela.

| Opción | Comportamiento |
| --- | --- |
| Sin opciones | Instala el entorno base e intenta instalar los clientes adicionales disponibles en DNF. |
| `--with-clients` | Añade Harlequin con adaptadores PostgreSQL y MySQL, Posting, Hugging Face CLI, pgcli y mycli mediante uv. |
| `--skip-windows` | No modifica Windows; prepara el entorno Linux y la fuente local. |
| `--keep-shell` | Conserva la shell predeterminada del usuario. El perfil de Windows abre Zsh de forma explícita. |
| `--minimal` | Instala el entorno base sin intentar todos los paquetes adicionales. Los ocho espacios siguen disponibles; los clientes no instalados se indican al utilizarlos. |
| `--with-cloud` | Compatibilidad con v1.1: añade clientes AWS y Kubernetes si también se usa `--minimal`. |
| `--help` | Muestra la ayuda. |

El instalador no instala Docker Engine, Kubernetes, servidores PostgreSQL/MySQL/MongoDB/Redis, Ollama ni vLLM. Tampoco descarga modelos, crea cuentas o despliega infraestructura. Instala herramientas cliente, no los servicios que administran. DNF y uv pueden resolver dependencias transitivas; AXiZ no inicia servicios deliberadamente.

Los paquetes opcionales que no existan en la versión de Fedora utilizada no impiden completar la instalación base. Se conservan los fallbacks de LazyGit, Lazydocker y Yazi, con versiones y SHA-256 fijados. Ejecuta `axiz doctor` para revisar los componentes disponibles.

### Instalador de una sola pieza

Las releases publican un archivo autocontenido y su suma de comprobación. Si ya has descargado ambos, ejecútalos desde Fedora:

```sh
sha256sum -c axiz-dev-terminal-v1.3.0.sh.sha256
bash axiz-dev-terminal-v1.3.0.sh --with-clients
```

El SHA-256 verifica integridad; no sustituye una firma del editor. Obtén ambos archivos de una release de confianza. No es necesario conservar el checkout tras la instalación.

### Primera apertura

1. En Windows Terminal abre el perfil **Axiz Dev (Fedora)**; el nombre entre paréntesis coincide con tu distribución WSL.
2. Si quieres utilizarlo siempre, configúralo como perfil predeterminado en **Configuración → Inicio** de Windows Terminal. El instalador no modifica esta preferencia global.
3. Si la pestaña ya estaba abierta, inicia `zsh` o abre una pestaña nueva. Si la fuente no aparece, cierra Windows Terminal cuando termines tus sesiones y vuelve a abrirlo.

El instalador prepara JetBrainsMono Nerd Font Mono y registra el perfil y tres esquemas mediante fragmentos oficiales de Windows Terminal, sin reescribir `settings.json`. Si la interoperabilidad falla, consulta `LEEME.txt` en el respaldo de esa instalación; incluye el archivo de perfil y las instrucciones para instalar la fuente manualmente.

### Actualizar desde v1.0, v1.1 o v1.2

Usa una copia limpia de la nueva versión. Desconéctate primero de los workspaces tmux antiguos y ciérralos cuando ya no tengan trabajo en curso. Vuelve a ejecutar `bash install.sh --with-clients`. La ruta de configuración y el marcador gestionado de `.zshrc` se mantienen por compatibilidad. Las preferencias personales, el archivo de conexiones y el historial no se reemplazan. No hace falta desinstalar la versión previa.

Los antiguos comandos `workspace`, `git` y `ops` se retiraron del menú y de la CLI pública: Git está integrado en Developer, y Operations se separa en Containers y System. Las sesiones y archivos de layouts anteriores pueden permanecer como parte del historial de instalación; no se ejecutan desde la nueva CLI. No se terminan sesiones automáticamente.

## Inicio y navegación

Al abrir una shell Zsh interactiva por primera vez en la pestaña se muestra **AXiZ Home**:

- Banner Braille en color (la `i` de AXiZ conserva su rojo original).
- Información local del sistema mediante Fastfetch y versiones de herramientas detectadas.
- Accesos a los ocho workspaces.
- Prompt Starship en dos líneas, listo para escribir comandos.

En terminales pequeñas se reduce el banner y/o la información del sistema. No se muestra la bienvenida en SSH, dentro de tmux o en shells anidadas. La detección de Git, lenguajes, perfiles AWS y contextos Kubernetes utiliza información local; abrir Fedora no consulta cuentas o clústeres ni inicia sesiones remotas.

El comando `axiz` abre el menú interactivo (fzf, con alternativa numérica). No es necesario recordar los comandos. Desde una línea Zsh vacía también funcionan estos atajos:

| Tecla | Comando | Espacio |
| --- | --- | --- |
| Alt+0 | `axiz home` | Home |
| Alt+1 | `axiz dev` | Developer |
| Alt+2 | `axiz docker` | Containers |
| Alt+3 | `axiz kube` | Kubernetes |
| Alt+4 | `axiz cloud` | Cloud |
| Alt+5 | `axiz db` | Databases |
| Alt+6 | `axiz api` | Integrations |
| Alt+7 | `axiz ia` | AI Engineering |
| Alt+8 | `axiz system` | System |
| Alt+M | `axiz` | Menú principal |

Los atajos son widgets de Zsh, no atajos globales de Windows ni de todas las aplicaciones. No interrumpen un comando que ya se está escribiendo. Windows Terminal u otro complemento puede interceptar Alt; en ese caso usa el menú o el comando directo. Se pueden deshabilitar en las preferencias personales.

Los espacios usan sesiones tmux independientes por directorio y tema. Developer divide editor, Codex y shell cuando hay al menos 160 columnas y 42 filas; en ventanas menores presenta aplicaciones en ventanas tmux separadas. Los demás inspectores abren a pantalla completa y disponen de ventanas auxiliares. Esto evita comprimir herramientas con interfaces propias.

```sh
axiz dev ~/src/payments-api
axiz sessions
```

Dentro de tmux, `Ctrl+B` seguido de `w` muestra las ventanas, `n` y `p` avanzan o retroceden, las flechas cambian de panel, `z` amplía el panel activo, y `d` desconecta la sesión. Desde la shell de un servidor tmux de AXiZ se puede cambiar de workspace; desde un tmux ajeno, desconéctate antes. Para regresar al inicio normal, usa `Ctrl+B`, `d`; `axiz home` vuelve a imprimir la bienvenida en la shell actual. Reabrir un workspace con el mismo directorio y tema recupera su sesión mientras siga viva. Si sales de un inspector, el mensaje `R para reabrir` permite volver al menú antes de pasar a la shell.

El prompt incluye Git y sus cambios, directorio, lenguajes detectados, entorno virtual, AWS, Kubernetes, Terraform, código de salida, hora y duración del comando (desde 500 ms). Los módulos se muestran cuando corresponde. `Ctrl+R` busca el historial mediante Atuin si está habilitado, o fzf; `Ctrl+T` busca archivos con vista previa y `Alt+C` directorios. Los alias `ll`, `la`, `lt` usan eza con iconos; `bat` muestra código; `z` y `zi` navegan por directorios conocidos. Se preservan los alias personales existentes.

## Espacios de trabajo

### Developer

`axiz dev [directorio] [--conda entorno]` abre un proyecto y recupera su sesión si ya existe. Desde `$HOME`, el selector busca repositorios Git en las raíces configuradas; desde un repositorio, usa su directorio raíz. También acepta una ruta explícita. Conviene guardar los proyectos en el filesystem Linux de WSL, no en `/mnt/c`, para mejorar el rendimiento de Git y los servidores de lenguaje.

#### Preparar el editor

El instalador instala Neovim y herramientas de compilación disponibles en DNF. El editor avanzado necesita Neovim >= 0.11.2, Git, un compilador C, herramientas de Tree-sitter y los runtimes que requieran los servidores de lenguaje. Instala las versiones apropiadas para tus proyectos. El siguiente comando solicita autorización para preparar LazyVim y abre su interfaz; la primera descarga de plugins y paquetes de Mason requiere acceso a sus repositorios:

```sh
axiz ide setup
```

Después, `axiz dev ~/projects/payments-api` utiliza automáticamente la configuración aislada. `axiz ide open` permite abrir solo el editor en el directorio actual. Antes de preparar LazyVim, Neovim dispone de resaltado nativo, indentación y números de línea; no cuenta aún con los plugins ni los servidores de lenguaje. Comprueba `:Lazy`, `:Mason` y `:checkhealth` si falta alguna función. Mason puede instalar componentes adicionales al activar un perfil. El estado y el lockfile de plugins quedan bajo `NVIM_APPNAME=axiz-nvim`, fuera del repositorio; las versiones de upstream se gestionan allí y no se incluyen binarios ni plugins descargados en la release.

La configuración se carga con `-u config/nvim/init.lua` (desde la ruta persistente instalada); no sustituye `~/.config/nvim`. Se usa LazyVim para la edición, Tree-sitter para la sintaxis, LSP para navegación y diagnósticos, blink.cmp para completado, Neo-tree para archivos, Aerial para símbolos, Snacks para búsqueda y guías de indentación, Gitsigns y Diffview para Git, nvim-dap y Neotest para depuración y pruebas compatibles. Los archivos conservan su formato al abrirse. EditorConfig y las opciones de cada lenguaje prevalecen sobre la indentación general; el formateo automático al guardar está desactivado por defecto.

| Archivo / tecnología | Soporte configurado |
| --- | --- |
| Java / Spring Boot | JDTLS y extra Java de LazyVim; Maven/Gradle y adaptador Java requieren un JDK compatible. |
| Python | Basedpyright, Ruff, intérprete Conda seleccionado; debugpy y pytest según dependencias del entorno. |
| Angular | Extra Angular y TypeScript, plantillas HTML, CSS/SCSS; Node y dependencias Angular del proyecto. |
| YAML, JSON, `.properties` | LSP YAML/JSON; sintaxis nativa `jproperties` para properties. |
| Dockerfile, Compose, Helm, Terraform | Extras Docker, YAML, Helm y Terraform; las validaciones dependen de los clientes instalados. |
| SQL, TOML, Bash, XML, Markdown | Extras correspondientes, sintaxis y servidores bashls, LemMinX cuando estén habilitados. |
| Go, Rust, .NET | Extras opcionales, habilitados por perfil o por la lista de lenguajes. |

Atajos de Neovim: `Espacio` es el líder; `Espacio e` alterna el árbol de archivos, `Espacio c s` muestra símbolos, `Espacio f f` busca archivos, `Espacio s g` busca texto y `Espacio g d` abre Diffview. `gd` navega a una definición si el servidor LSP la conoce. `Espacio c f` formatea cuando hay un formateador disponible. `:w`, `:q` y `:qa` guardan, cierran una ventana o salen del editor; no se pierden cambios sin confirmación. `Ctrl+H/J/K/L` permite navegar desde Neovim entre divisiones y paneles con vim-tmux-navigator; usa `Ctrl+B` y flechas para navegar desde cualquier otra aplicación sin interceptar sus atajos.

#### Ventanas de desarrollo

| Ventana | Función |
| --- | --- |
| `editor` | Neovim, Codex y terminal en paneles cuando hay espacio. |
| `agents` | Acceso opcional a Agent Deck y creación de worktrees. |
| `git` | LazyGit; ramas, cambios y revisión de commits. |
| `tests` | Menú de tareas del proyecto, pruebas y validaciones. |
| `runtime` | Servidores, Compose, SAM y tareas de ejecución. |
| `database` | Selector de conexiones compartido con Databases. |
| `api` | Selector de Integrations. |
| `environment` | Perfil detectado, entorno Conda y shell del proyecto. |

En ventanas de al menos 160 columnas y 42 filas, Codex ocupa un panel lateral y la shell uno inferior. En una ventana compacta, Codex se abre en una ventana tmux independiente y la shell se abre con F5 cuando se necesite. Si Codex no está instalado, el editor abre normalmente. Los agentes de consulta no se inician automáticamente. LazyGit, Yazi y Git Delta también están disponibles de forma independiente (`lazygit`, `yazi`, `axiz delta diff`).

#### Clientes de programación

Codex es el cliente principal. Claude Code se inicia en modo `plan` para consultas técnicas y `agy` (Antigravity CLI) en modo `plan` para una segunda opinión. Se respetan las instalaciones y la autenticación existentes. Instala o actualiza los clientes desde sus fuentes oficiales y verifica que estén en el PATH normal de Fedora:

| Cliente | Instalación y referencia |
| --- | --- |
| Codex | [Codex CLI](https://developers.openai.com/codex/cli); `codex --version`, `codex login`. |
| Claude Code | [Claude Code](https://code.claude.com/docs/en/setup); `claude --version`, inicio de sesión desde `claude`. |
| Antigravity | [Antigravity CLI](https://antigravity.google/docs/cli/tutorial/); `agy --version`, autenticación interactiva. |
| Agent Deck | [Agent Deck](https://github.com/asheshgoplani/agent-deck); por ejemplo, si ya tienes Go compatible, `go install github.com/asheshgoplani/agent-deck/cmd/agent-deck@v1.16.42`. |

AXiZ no descarga estos clientes, no modifica sus configuraciones ni instala sus extensiones. Agent Deck es opcional: abre su TUI en un servidor tmux separado (`axiz-agent-deck`) para administrar las sesiones que crees allí. No importa automáticamente los paneles que AXiZ ya está gestionando ni duplica un cliente en ejecución. Los atajos de AXiZ funcionan sin Agent Deck.

En Developer pulsa `Ctrl+B`, suelta el prefijo y pulsa la tecla correspondiente:

| Tecla | Acción |
| --- | --- |
| F1 | Mostrar/ocultar Codex. |
| F2 | Mostrar/ocultar Claude Code. |
| F3 | Mostrar/ocultar Antigravity. |
| F4 | Alternar entre editor y ventana `agents`. |
| F5 | Mostrar/ocultar terminal del proyecto. |
| F6 | Alternar entre editor y ventana `git`. |
| Flechas | Seleccionar panel. |
| z | Maximizar/restaurar panel. |
| d | Desconectar sin detener procesos. |
| x | Cerrar el panel activo; tmux pide confirmación. |

F1–F3 reutilizan el proceso existente: al ocultarlo se mueve a otra ventana, y al mostrar otro agente en la ventana del editor se conserva el anterior. En modo compacto se alternan ventanas completas. Para terminar un cliente, utiliza su comando de salida (`/exit` en Codex y Claude; consulta `/help` en agy) o `Ctrl+B x` tras guardar el trabajo. Los fallos del proceso pueden dejar un panel inactivo para diagnóstico; el atajo correspondiente lo reemplaza al abrirlo de nuevo. Usa `Ctrl+B w` para ver las ventanas, incluidas las sesiones ocultas. El apagado de WSL detiene los procesos; no equivale a suspenderlos.

```sh
axiz agent codex           # mostrar/ocultar en Developer; abrir desde una shell normal
axiz agent claude --resume # retomar conversación si el cliente no está abierto
axiz agent agy --resume
```

El comando `axiz agent` no crea otra sesión si ya existe un panel vivo para ese cliente en Developer. Cada proveedor conserva su propio historial. Los flags predeterminados de recuperación son `codex resume --last`, `claude --continue` y `agy -c`; se pueden cambiar en `developer.local.json` si la versión de la CLI utiliza otras opciones. Para consultas puntuales desde Codex, se dispone del siguiente mecanismo explícito:

```sh
axiz consult claude '¿Qué riesgos presenta este diseño de transacciones?'
axiz consult agy '¿Hay una alternativa más sencilla a esta solución?'
```

Se solicita confirmación antes del envío. En ejecución no interactiva se requiere `--allow-send`, únicamente después de contar con autorización del usuario. El comando envía la pregunta desde un directorio temporal, no adjunta archivos del repositorio, no registra respuestas en el checkout y utiliza modo plan; Claude además deshabilita herramientas incorporadas y MCP en esa consulta. No es un aislamiento del sistema operativo: la configuración y políticas de cada proveedor siguen siendo relevantes. No pases credenciales, código restringido ni información corporativa a servicios no autorizados. Los agentes interactivos sí pueden leer el proyecto según sus permisos y deben respetar los mecanismos de aprobación. Modo plan no reemplaza controles de acceso.

Si tus repositorios de trabajo tienen instrucciones comunes, utiliza `AGENTS.md`. Codex lo reconoce y Claude Code desde 2.1.277 (2.1.281 en ciertos entornos) lo lee cuando no hay un `CLAUDE.md` aplicable; comprueba `Project instructions` en `/config`. Antigravity también lo reconoce. AXiZ no crea archivos de instrucciones para ningún proveedor. En este repositorio las instrucciones locales, historiales y configuraciones privadas se excluyen de Git.

Para cambios en paralelo, `axiz worktree` muestra los worktrees de Git y permite crear otro directorio y rama explícitamente. También puedes abrir un worktree directamente con `axiz dev /ruta/al/worktree`. Los asesores trabajan en plan por defecto; cualquier implementación paralela debe usar otro worktree. Un worktree separa archivos y ramas, no credenciales ni permisos. No se fusionan ramas, publican commits ni despliegan recursos automáticamente.

#### Conda y perfiles

Se detecta Conda existente en PATH, `CONDA_EXE` y rutas habituales de Miniforge/Miniconda/Anaconda. AXiZ no instala otra distribución ni crea o actualiza ambientes. El selector permite elegir un entorno existente; si ya hay un entorno activo distinto de `base`, lo propone mediante la selección actual. Puedes fijar un entorno por proyecto o indicar su ruta/nombre:

```sh
axiz dev ~/projects/credit-agent --conda credit-agent
axiz dev ~/projects/merchant-ui --conda none
```

`--conda none` evita la activación gestionada; no desactiva una inicialización personal de Conda. El valor `conda` se resuelve a un prefijo existente con `conda env list --json`. Neovim, los clientes de programación, las tareas y las shells auxiliares usan `conda run --no-capture-output --prefix` y Basedpyright recibe el intérprete seleccionado si existe. AXiZ internamente usa el Python de Fedora, independiente de las versiones del proyecto. Una sesión ya existente mantiene su entorno; termina la sesión después de guardar el trabajo si necesitas cambiarlo. `uv` sigue disponible para proyectos que lo utilicen; usa `mise` si quieres administrar otros runtimes por proyecto.

| Perfil | Archivos detectados | Uso |
| --- | --- | --- |
| `microservices` | `pom.xml`, Gradle, `pyproject.toml`, `package.json`, `.csproj` | Backend y servicios. |
| `serverless` | SAM, `serverless.yml`, `host.json` | AWS Lambda y Azure Functions. |
| `angular` | `angular.json` | TypeScript y frontend. |
| `data-engineering` | `environment.yml`, `dbt_project.yml`, lock de Conda | SQL, pipelines y procesamiento de datos. |
| `data-science` | Notebooks o directorio `notebooks` | Python, análisis y experimentos. |
| `ai-agents` | `langgraph.json`, `agentcore.yaml`, configuración de evaluaciones | Desarrollo de aplicaciones con agentes. |
| `infrastructure` | `.tf`, `Chart.yaml`, `infra/` | AWS, Azure, Terraform, Kubernetes y Helm. |

La detección usa archivos del nivel raíz; no evalúa código ni recorre todo un monorepositorio. Los perfiles coincidentes se combinan y habilitan sus lenguajes junto con los lenguajes comunes. Puedes indicar otros perfiles manualmente, o una lista exacta de lenguajes. Los marcadores son orientativos: un YAML llamado `template.yaml` no garantiza que sea SAM. El menú de runtime/pruebas ofrece comandos según los archivos presentes; cada ejecución pide confirmación.

#### Configuración de Developer

El archivo `config/axiz/developer.json` contiene los valores predeterminados. Crea un override local en el directorio instalado (Settings muestra la ruta), sin editar el código Python ni Lua:

```sh
cfg="${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal/axiz"
nvim "$cfg/developer.local.json"
```

Ejemplo mínimo:

```json
{
  "project_roots": ["~/projects", "~/work"],
  "scan_depth": 2,
  "show_codex": true,
  "editor": {"format_on_save": false, "indent": 4},
  "projects": {
    "~/projects/credit-agent": {
      "conda": "credit-agent",
      "profiles": ["ai-agents", "data-engineering"],
      "languages": ["python", "sql", "yaml", "json", "docker", "toml"],
      "tasks": {
        "tests": {"Check": ["task", "check"]},
        "runtime": {"API local": ["task", "run"]}
      }
    },
    "~/projects/merchant-ui": {
      "conda": "none",
      "profiles": ["angular"],
      "tasks": {"runtime": {"Angular": ["npm", "start"]}}
    }
  }
}
```

Los objetos se combinan con los defaults, las listas se reemplazan y `null` permite eliminar una entrada de perfiles o proyectos. Define nuevos perfiles mediante `profiles` con `markers` y `languages`; agrega o quita lenguajes de la lista global `languages`, o fija la lista por proyecto. `editor.extra_plugins` acepta nombres de repositorios `autor/plugin` de confianza; añadirlos implica ejecutar código de terceros en Neovim. `agents` contiene las listas `command` y `resume` de cada cliente; consérvalas como arrays de argumentos, no cadenas de shell. Un nuevo lenguaje que no tenga un extra o servidor contemplado en `init.lua` necesita su plugin específico, además de la definición JSON. Las preferencias locales sobreviven a las reinstalaciones.

`Taskfile.yml`, si existe, proporciona tareas de construcción y validación comunes para desarrolladores y CI. El menú reconoce `task --list`, `check`, `test`, `lint`, `run` y `build` (cuando existan), pytest, Ruff, Maven, npm, Compose, SAM y Azure Functions. Las tareas personalizadas se ejecutan con argumentos literales en el directorio del proyecto. No se ejecuta un build, un servidor ni un despliegue al entrar a Developer. `mise`, `task`, `watchexec`, SAM CLI, Azure Functions Core Tools, runtimes Java/Node y librerías de Python se utilizan si están instalados; los clientes que no se encuentran en DNF deben instalarse según su documentación. Los entornos Conda, `environment.yml`, los locks y las dependencias permanecen bajo control de cada proyecto.

### Containers

`axiz docker` administra los recursos del daemon del contexto Docker activo. El menú permite consultar contextos, contenedores activos y detenidos, imágenes, volúmenes, redes, proyectos Compose, uso de almacenamiento y una instantánea de CPU/memoria. Lazydocker se abre de forma explícita para logs, métricas en vivo, inspección y operaciones sobre contenedores. La ventana terminal permite utilizar la CLI nativa.

Se necesita Docker CLI y acceso autorizado al daemon: Docker Desktop con integración WSL o un Engine configurado aparte. AXiZ no añade usuarios al grupo `docker`, no activa el daemon ni ejecuta `prune`. Lazydocker **puede modificar** recursos; no es un cliente de solo lectura. Verifica el contexto antes de usarlo.

### Kubernetes

`axiz kube` comienza seleccionando un contexto de kubeconfig y un namespace. La primera vista de recursos es **Deployments**, con réplicas listas y actualizadas. Al seleccionar uno, el inspector consulta sus relaciones:

| Vista | Cómo se identifica |
| --- | --- |
| ReplicaSets y Pods | Cadena de `ownerReferences` por UID (Deployment → ReplicaSet → Pod); no por similitud de nombres. |
| Contenedores | Especificación del Pod: imágenes, puertos, probes, recursos, montajes, estado y reinicios. Logs por contenedor, actuales o anteriores; métricas con `kubectl top` si existe Metrics Server. |
| ConfigMaps y Secrets | `env`, `envFrom`, volúmenes directos y proyectados, init containers y referencias a imagePullSecrets; Secret se muestra únicamente como nombre referenciado. ConfigMap muestra claves y permite consultar valores bajo confirmación. |
| Volúmenes | PVC referenciados, PV enlazados y StorageClass. El manifiesto permite revisar los volumeMounts. |
| Red | Services por selector o EndpointSlice asociado al Pod, EndpointSlices, Ingress y HTTPRoute del mismo namespace, NetworkPolicies. |
| Disponibilidad | HPA por `scaleTargetRef`, PDB por selector, eventos del workload y los Pods. |
| Seguridad | ServiceAccount, RoleBindings del namespace y rol referenciado. |
| Infraestructura | Nodos de los Pods; lista de releases Helm del namespace. |

El visor es de investigación, con selección por teclado, inspección JSON y navegación por recursos relacionados. No realiza `apply`, `delete`, `exec` ni obtiene el contenido de objetos Secret. Los manifiestos ocultan campos de alto riesgo; los logs y los valores de ConfigMap pueden contener datos sensibles y requieren acción explícita. Los errores de acceso a recursos opcionales se indican: un recurso no consultable no equivale a que no exista.

K9s se abre desde el menú con `--readonly`, en Deployments y con el contexto/namespace elegido. Stern permite seguir los logs del Deployment, y Helm consultar releases. El usuario debe tener acceso RBAC y un `kubectl` compatible con el clúster. La relación de HTTPRoute es local y la de Helm se limita al inventario del namespace; no se pretende resolver todos los operadores, CRD, políticas de red indirectas, relaciones multi-namespace ni almacenamiento CSI de cualquier proveedor.

### Cloud

`axiz cloud` es un explorador AWS. Antes de consultar recursos se selecciona un perfil de AWS CLI y una región; se muestra la identidad obtenida de STS y se confirma la sesión. No se inicia sesión SSO automáticamente. Para configurar SSO o renovar credenciales, usa en una shell:

```sh
aws configure sso
aws sso login --profile TU_PERFIL
```

El inventario propio consulta AWS CLI con una lista fija de operaciones de lectura. Está organizado por servicios:

| Área | Recursos |
| --- | --- |
| Compute y contenedores | EC2, EBS, Lambda, ECS, ECR, EKS. |
| Red | VPC, subnets, security groups, route tables y NAT gateways. |
| Datos | S3, RDS, DynamoDB, Glue jobs y crawlers, Athena workgroups. |
| Integraciones | API Gateway REST/v2, SQS, SNS, EventBridge y Step Functions. |
| Seguridad y observabilidad | Roles IAM, log groups y alarmas CloudWatch. |
| IA | Modelos Bedrock, runtimes y gateways AgentCore. |

Además del listado, algunos tipos incorporan acciones específicas. Lambda permite investigar versiones, event source mappings, política de invocación, rol y políticas adjuntas, subnets/security groups, logs y métricas de invocaciones, errores y duración media de la última hora. EC2 permite consultar sus volúmenes, security groups y AMI; ECS sus services y tasks; EKS los node groups; ECR las imágenes; S3 configuración de cifrado, ubicación y versionamiento; API Gateway recursos, stages, routes e integraciones; AgentCore versiones, endpoints y targets del gateway.

El inspector no es una réplica completa de AWS Console ni un grafo de dependencias universal. La cobertura detallada varía por servicio; algunos exponen principalmente su inventario JSON. Las métricas y logs se consultan bajo demanda y pueden generar costos. TAWS es una integración opcional para exploración adicional (`taws --readonly`), no un requisito del explorador propio. Las ventanas Terraform y terminal sirven para IaC y operaciones manuales: selecciona explícitamente tu perfil y región en ellas; no heredan necesariamente el perfil elegido dentro del inspector. Terraform/OpenTofu se instalan aparte.

### Databases

`axiz db` centraliza las conexiones a PostgreSQL, MySQL, MongoDB y Redis. El selector se comparte con Developer. Los perfiles se guardan localmente; no guardes contraseñas ni URI con credenciales en ese archivo.

| Motor | Cliente y alcance |
| --- | --- |
| PostgreSQL | psql o Harlequin: editor SQL, exploración de esquemas y resultados. La conexión gestionada solicita contraseña sin mostrarla e intenta establecer transacciones de solo lectura. |
| MySQL/MariaDB | mysql/mariadb o perfil nativo de Harlequin. Los adaptadores permiten trabajar con tablas, consultas e índices. |
| MongoDB | mongosh con conexión seleccionada; Vi Mongo opcional con perfiles propios para explorar colecciones/documentos y agregaciones. |
| Redis | Inspector propio con SCAN paginado, TYPE, TTL, MEMORY USAGE, INFO memory/stats, LATENCY LATEST y DBSIZE; acceso al cliente nativo. No se ejecutan KEYS globales, MONITOR ni comandos de modificación desde el inspector. |

El cliente SQL y las herramientas de MongoDB tienen sus propias capacidades y permisos. Para investigación de datos y `EXPLAIN`, utiliza el cliente correspondiente. Los perfiles avanzados de Harlequin y Vi Mongo se configuran en esas herramientas, no se duplican sus gestores de secretos dentro de AXiZ. Los clientes nativos pueden escribir si la identidad lo permite; utiliza roles SQL, roles MongoDB y ACL Redis de lectura reales.

### Integrations

`axiz api` sirve para probar comunicaciones entre servicios. Posting es el cliente HTTP interactivo para organizar colecciones REST y solicitudes GraphQL. La vista gRPC permite listar y describir servicios mediante reflection con grpcurl; para llamadas concretas o servicios sin reflection, utiliza grpcurl con la definición `.proto` desde terminal. Kafka consulta topics y particiones y permite consumir hasta 20 mensajes recientes de una partición seleccionada mediante kcat. No se registra un consumer group para esa lectura ni se publica nada automáticamente.

La ventana `testing` se utiliza para ejecutar pruebas HTTP con Hurl y de carga con k6; HTTPie y websocat complementan las pruebas desde terminal. Define los ambientes y autenticación en las herramientas correspondientes. La ejecución de requests, publicación de eventos y pruebas de carga debe ser explícita y contra destinos autorizados.

### AI Engineering

`axiz ia` reúne los motores de inferencia y el ciclo de experimentación. No existe un workspace diferente por proveedor. La primera vista es **Model Explorer**; desde ella se elige un servidor vLLM, Ollama, compatible con la API OpenAI o el catálogo Hugging Face. Los servidores pueden estar en localhost, un túnel o un endpoint HTTPS remoto. No se asume que Hugging Face sea un motor de inferencia local.

| Proveedor | Datos consultados |
| --- | --- |
| vLLM | `/v1/models`, `/health`, `/version` y `/metrics`. Inventario de modelos expuestos; solicitudes en ejecución/espera, gauges de KV cache, tokens generados por segundo en una muestra, ratio de prefix-cache y medias de TTFT/TPOT/latencia si las series están disponibles. Los contadores se comparan entre dos lecturas y no se usan si retroceden. Las series Prometheus se pueden consultar explícitamente. |
| Ollama | `/api/tags`, `/api/ps`, `/api/show`, `/api/version`. Modelos descargados y cargados, detalles, cuantización y tamaño/VRAM si están expuestos. |
| Hugging Face | Búsqueda de modelos y datasets, detalles públicos o autorizados, metadatos/licencias cuando se publican; CLI `hf cache ls --revisions` y `hf endpoints ls` para caché y endpoints. |
| Compatible OpenAI | `/v1/models`, chat y embeddings según capacidades del servidor. No se presupone acceso a métricas internas. |

Las ventanas tmux de IA son:

- `models`: inventario e inspección de modelos y proveedores.
- `serving`: métricas del servidor seleccionado; son muestras bajo demanda, no un monitor continuo Prometheus/Grafana.
- `playground`: selecciona dos servidores/modelos y envía el mismo prompt, con temperatura y máximo de tokens explícitos. Muestra texto, tiempo total, tokens de salida y velocidad disponible. Ollama proporciona tiempo de generación; el cliente compatible OpenAI calcula tokens por tiempo total de pared. No deben compararse como si fueran la misma métrica. También hay una prueba de embeddings que informa cantidad y dimensiones de vectores.
- `agents`, `evals`, `training`: menú de tareas definidas por proyecto y apertura de reportes/trazas JSON, JSONL, CSV o texto. Se pueden registrar comandos de Promptfoo, DeepEval, Ragas, scripts de agentes y entrenamiento, MLflow o TensorBoard. Estos frameworks no se instalan ni se ejecutan automáticamente; cada proyecto controla sus dependencias. MLflow/TensorBoard conservan sus interfaces web nativas, iniciadas manualmente.
- `gpu`: nvtop o nvidia-smi cuando están disponibles en WSL; refleja GPU local, no recursos del servidor remoto.
- `terminal`: herramientas y scripts del proyecto.

No se descargan modelos ni se envían prompts al seleccionar el layout. El Playground pide confirmación antes de cada lote de inferencia. Los reportes se leen desde archivos seleccionados por el usuario; AXiZ no genera scores de RAG, trazas ni resultados de entrenamiento ficticios. El cliente no intenta medir p95 o TTFT de una petición no streaming, ni inventar GPU remota si el servidor no publica telemetría. Para métricas de percentiles históricos usa Prometheus/Grafana en el servidor instrumentado.

### System

`axiz system` abre btop para CPU, RAM, swap, discos, red y procesos visibles desde Fedora WSL. La ventana `diagnostics` ofrece consultas a servicios systemd, journal, puertos (ss), discos, ncdu en modo lectura y lnav para analizar un archivo de log seleccionado. `systemctl` y `journalctl` requieren que systemd esté disponible. btop puede no tener acceso a sensores, temperatura o GPU del host Windows.

## Conexiones y configuración

La configuración está en `${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal/`. La ruta se conserva para permitir actualizaciones y rollback desde versiones anteriores. El menú Settings muestra las rutas efectivas.

Crea el archivo personal de conexiones fuera del checkout:

```sh
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/fedora-dev-terminal/axiz"
mkdir -p "$config_dir"
(umask 077; touch "$config_dir/connections.toml")
chmod 600 "$config_dir/connections.toml"
nvim "$config_dir/connections.toml"
```

Ejemplo de configuración. Sustituye los nombres, hosts y puertos por tus entornos reales. Los valores siguientes son ejemplos de configuración, no recursos creados por AXiZ.

```toml
[database.payments-local]
engine = "postgres"
environment = "LOCAL"
host = "127.0.0.1"
port = 5432
database = "payments"
user = "reader"
tls = false

[database.merchants-dev]
engine = "mysql"
environment = "DEV"
host = "mysql.dev.example.org"
port = 3306
database = "merchants"
user = "reader"
tls = true
ca = "/home/usuario/certs/mysql-ca.pem"
# harlequin_profile = "merchants-dev" # perfil nativo creado en Harlequin

[database.events-local]
engine = "mongo"
environment = "LOCAL"
host = "127.0.0.1"
port = 27017
database = "events"
user = "reader"
auth_db = "admin"
tls = false

[database.cache-local]
engine = "redis"
environment = "LOCAL"
host = "127.0.0.1"
port = 6379
database = "0"
user = "reader"
tls = false
auth = true

[model.ollama-local]
engine = "ollama"
url = "http://127.0.0.1:11434"
environment = "LOCAL"

[model.vllm-local]
engine = "vllm"
url = "http://127.0.0.1:8000"
environment = "LOCAL"

[model.vllm-dev]
engine = "vllm"
url = "https://inference.dev.example.org"
environment = "DEV"
token_env = "AXIZ_VLLM_TOKEN"

[kafka.events-dev]
environment = "DEV"
brokers = "kafka.dev.example.org:9093"
config_file = "~/.config/kcat/dev.conf"

[jobs.evals.promptfoo]
argv = ["promptfoo", "eval", "-c", "promptfooconfig.yaml"]

[jobs.training.train]
argv = ["uv", "run", "python", "train.py"]

[jobs.agents.run]
argv = ["uv", "run", "python", "main.py"]
```

Los perfiles `model` deben usar HTTPS para destinos remotos; se permite HTTP únicamente en loopback (incluido un túnel que el usuario haya abierto). Se valida el certificado con la configuración de confianza del sistema. No se permiten credenciales en la URL ni se siguen redirecciones HTTP del cliente de IA. `token_env` indica el nombre de la variable, no el token. Cárgala mediante tu gestor de secretos o mediante `read -s` en una shell de confianza, no mediante un comando `export TOKEN=valor` que quede en el historial. Si no defines perfiles `model`, el selector propone Ollama y vLLM en sus puertos locales habituales, sin intentar conectarse automáticamente.

Los perfiles de DB remotos requieren TLS en el cliente nativo. PostgreSQL usa `verify-full`; MySQL necesita una CA y verificación de identidad (si se usa el cliente MariaDB se utilizan sus flags equivalentes); MongoDB utiliza TLS y el almacén de CA indicado o del sistema; Redis/Valkey usa TLS con la CA indicada, y su validación de identidad depende de la versión del cliente. Usa un túnel SSH autorizado cuando sea necesario y comprueba sus certificados. No se crean túneles automáticamente. Los perfiles nativos de herramientas externas tienen que configurarse y protegerse también por separado.

AWS CLI usa sus perfiles normales; Kubernetes usa kubeconfig. Docker usa su contexto activo. Para Kafka, configura TLS/SASL en el archivo nativo de kcat y protégelo con modo 600. No incluyas credenciales en las listas `argv` de tareas de IA: son listas de argumentos ejecutadas sin evaluación de shell, únicamente tras elegir y confirmar la tarea. Las tareas se ejecutan en el directorio de trabajo de la ventana. Revisa los comandos, archivos y entornos antes de lanzarlos.

### Herramientas opcionales

Los paquetes disponibles dependen de la versión de Fedora, la arquitectura y los repositorios habilitados. `axiz doctor` lista el estado de los ejecutables. Si alguna herramienta no se instaló, utiliza su distribución oficial o el repositorio corporativo aprobado. El inspector propio no depende de TAWS, Textual ni de frameworks de IA; usa Python estándar, fzf y CLI de los servicios. Las interfaces completas son las de las herramientas nativas, y los inspectores propios son menús, listas y vistas de datos reales, no copias de un dashboard gráfico.

Referencias para completar una instalación:

| Herramienta | Instalación / documentación |
| --- | --- |
| Docker CLI, daemon | [Docker Desktop y WSL](https://docs.docker.com/desktop/features/wsl/) o [Docker Engine](https://docs.docker.com/engine/install/fedora/). |
| kubectl, K9s, Stern, Helm | [kubectl](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/), [K9s](https://k9scli.io/), [Stern](https://github.com/stern/stern), [Helm](https://helm.sh/docs/intro/install/). |
| AWS CLI y TAWS | [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html), [TAWS](https://github.com/huseyinbabal/taws) (`--readonly`). |
| Terraform/OpenTofu | [Terraform](https://developer.hashicorp.com/terraform/install), [OpenTofu](https://opentofu.org/docs/intro/install/). |
| SQL y MongoDB | [Harlequin](https://harlequin.sh/docs/adapters), [mongosh](https://www.mongodb.com/docs/mongodb-shell/install/), [Vi Mongo](https://github.com/kopecmaciej/vi-mongo). |
| Redis | [redis-cli](https://redis.io/docs/latest/develop/tools/cli/); Valkey CLI compatible es alternativa para el inspector. |
| APIs | [Posting](https://posting.sh/), [grpcurl](https://github.com/fullstorydev/grpcurl), [kcat](https://github.com/edenhill/kcat), [Hurl](https://hurl.dev/), [k6](https://grafana.com/docs/k6/latest/). |
| IA | [vLLM](https://docs.vllm.ai/), [Ollama](https://docs.ollama.com/), [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli), [Promptfoo](https://www.promptfoo.dev/), [DeepEval](https://deepeval.com/), [Ragas](https://docs.ragas.io/), [MLflow](https://mlflow.org/). |

Si `uv` ya está instalado, los clientes opcionales pueden instalarse manualmente sin root:

```sh
uv tool install 'harlequin[postgres,mysql]'
uv tool install posting
uv tool install huggingface_hub
```

Si ya tienes Harlequin, revisa su instalación existente antes de agregar adaptadores; AXiZ no reemplaza automáticamente un entorno uv preexistente. Usa las versiones compatibles con los proyectos y con tus políticas de seguridad. DNF y la resolución uv no están bloqueados a un lockfile común para todos los releases de Fedora. Las dependencias de los pipelines IA deben fijarse en cada proyecto, no en este instalador global.

### Tema y preferencias

El tema predeterminado de instalaciones nuevas es `axiz-dark`; una selección de tema existente se conserva. También están disponibles `catppuccin-mocha` y `tokyo-night`. Cambia el tema desde Settings o:

```sh
axiz theme tokyo-night
exec zsh
```

Esto cambia las configuraciones propias de Starship, fzf, tmux, LazyGit, btop y Yazi. Selecciona manualmente el esquema equivalente en el perfil Windows Terminal si quieres sincronizar ambos lados. Los clientes externos pueden usar sus propios temas. Cada tema utiliza un socket tmux independiente.

El archivo `axiz/user.toml` del directorio de configuración permite sobreescribir preferencias sin tocar los defaults instalados. Por ejemplo:

```toml
banner = true
system_info = true
shortcuts = true
hotkeys = true
atuin = true
direnv = false
production_pattern = '(?i)(^|[^a-z0-9])(prod|production|prd)([^a-z0-9]|$)'
```

Atuin utiliza un perfil gestionado de historial local sin sincronización automática ni comprobación automática de actualizaciones. Si ya existe una integración personal, se respeta. Direnv es opt-in; `direnv allow` sigue siendo una autorización independiente por proyecto.

## Seguridad

AXiZ no es un sistema de autorización. Los límites de IAM, RBAC, permisos SQL, roles MongoDB, ACL Redis y acceso al daemon son responsabilidad de la infraestructura. La heurística de nombres `prod`, `production` y `prd` ayuda a identificar producción, pero no demuestra el tipo de cuenta ni bloquea operaciones. Los menús propios de Cloud y Kubernetes privilegian lectura, y K9s/TAWS se inician con sus opciones readonly; esto no restringe los comandos que el usuario ejecute en las shells o herramientas externas.

Las respuestas de las APIs pueden incluir datos internos. El programa evita mostrar por defecto ciertos campos sensibles y no lee los valores de Kubernetes Secret en su inspector. Esa ocultación no es un DLP exhaustivo. ConfigMaps, logs, parámetros de aplicación, resultados de queries y modelos pueden contener información sensible en campos no previstos. No se guardan inventarios ni respuestas remotas en archivos por defecto; las herramientas externas, el historial, tmux y Windows Terminal pueden tener su propio almacenamiento o scrollback. No publiques credenciales, datos de clientes ni kubeconfigs en Git. Revisa los permisos y las políticas de retención de cada herramienta.

## Mantenimiento y desinstalación

```sh
axiz doctor
axiz settings
axiz update ~/src/axiz-dev-terminal --with-clients
```

`update` ejecuta el instalador de un checkout local que ya hayas revisado; no hace `git pull` ni descarga scripts automáticamente. Reiniciar una shell carga las nuevas configuraciones. Los workspaces existentes pueden requerir recrearse después de guardar su trabajo.

Los respaldos se guardan en `${XDG_STATE_HOME:-$HOME/.local/state}/fedora-dev-terminal/backups/` con manifiestos de cambios y un informe por ejecución. Se conserva el destino de `.zshrc` si era un enlace simbólico. Los archivos personales y las preferencias de usuario no se incluyen en la release.

Para revertir la instalación desde un checkout:

```sh
bash uninstall.sh --latest  # última instalación registrada
bash uninstall.sh           # todas las instalaciones registradas, en orden inverso
```

El instalador autocontenido admite `--uninstall`. La restauración comprueba los hashes de los archivos y sus respaldos; si detecta modificaciones posteriores, se detiene para evitar sobrescribir trabajo personal. No elimina RPM, entornos uv, fuentes instaladas, datos de Atuin ni sesiones tmux; estos componentes pueden ser utilizados por otros proyectos. Retíralos manualmente solo si sabes que no los necesitas. Consulta el informe del respaldo para deshacer cambios de shell o de perfil de Windows que requieran intervención manual.

## Estructura, pruebas y releases

```text
axiz-dev-terminal/
├── install.sh                 # Orquestación de la instalación
├── uninstall.sh               # Restauración de cambios gestionados
├── VERSION
├── README.md
├── LICENSE
├── bin/axiz                   # CLI y sesiones tmux
├── scripts/                   # DNF, descargas, configuración, Windows, rollback
├── config/
│   ├── nvim/                  # Configuración de arranque del IDE
│   ├── axiz/                  # Banner, defaults e inspectores Python
│   ├── zsh/                   # Shell, widgets y alias
│   ├── windows/               # Perfil, PowerShell y esquemas
│   └── ...                    # Configuración base de herramientas
├── layouts/                   # Ocho definiciones de workspaces
├── themes/                    # Tres temas coordinados
├── assets/axiz-logo.webp       # Fuente del banner Unicode
├── tools/                     # Generadores de banner, temas y release
├── tests/                     # Regresión y contratos de los inspectores
└── .github/workflows/         # CI y publicación de releases
```

Los inspectores se implementan en `config/axiz/lib/`. `common.py` centraliza selección, subprocess sin shell, consulta de perfiles y visualización; `kube.py`, `cloud.py`, `database.py`, `integrations.py`, `ai.py` y `local.py` concentran la lógica de cada área. El instalador copia los módulos al directorio persistente y registra sus cambios en el manifiesto. No se distribuyen ejecutables de terceros, capturas, modelos, datasets ni resultados de pruebas. Los artefactos generados van a `dist/`, ignorado por Git. Este README es la única documentación del repositorio; LICENSE se conserva como archivo legal.

Para ejecutar comprobaciones y construir el release:

```sh
bash tests/validate.sh
bash tests/tmux-smoke.sh
python3 tools/build-release.py
```

Las pruebas Python se ejecutan sin credenciales ni cuentas externas, con respuestas simuladas y un servidor HTTP loopback. CI añade análisis de Bash, sintaxis Zsh, Bats, tmux real con herramientas simuladas, validaciones de configuración en un contenedor Fedora y parsing PowerShell en Windows. La integración WSL real no se reproduce con un contenedor Linux: debe verificarse en un equipo Windows. Como prueba de aceptación, revisa la apertura del perfil y los glifos; prueba Home y los atajos; abre Developer a distintos tamaños; comprueba Docker, un Deployment de prueba, un perfil AWS de lectura, las cuatro bases de datos, Posting y un endpoint Ollama/vLLM de laboratorio. Comprueba también el IDE, los atajos F1–F6, la recuperación de conversaciones y la selección Conda en un proyecto de prueba. Repite la instalación y verifica rollback en un entorno desechable. Las pruebas offline no certifican compatibilidad con todos los servicios reales ni la ejecución de los workflows remotos.

El workflow `release.yml` ejecuta CI antes de publicar un tag `vX.Y.Z`, que debe coincidir con `VERSION`. Construye el instalador y su SHA-256; no requiere subir binarios a la rama principal. La estructura está pensada para un repositorio limpio, sin archivos de trabajo personales.

Para mantener el proyecto en un repositorio GitHub vacío, inicializa Git en esta carpeta, revisa los archivos y agrega el remoto real:

```sh
git init -b main
git add .
git diff --cached --stat
git commit -m "Release 1.3.0: developer profiles and editor integration"
git remote add origin URL_DE_TU_REPOSITORIO
git push -u origin main
```

Después de ejecutar las pruebas de aceptación y comprobar CI:

```sh
git tag -a v1.3.0 -m "AXiZ Dev Terminal 1.3.0"
git push origin v1.3.0
```

Si ya existe un repositorio, reemplaza el código en una rama de trabajo y revisa el diff en lugar de inicializar otro. Retira del índice los antiguos documentos y previews que ya no forman parte del proyecto. No subas `dist/`, respaldos, archivos de conexión, cachés ni credenciales.

### Licencias y créditos

El código se distribuye bajo MIT (véase `LICENSE`). El logo y la marca AXiZ pertenecen a sus titulares y quedan fuera de la licencia del código; verifica la autorización correspondiente antes de publicar el repositorio. El arte Braille se deriva del archivo de marca y se genera mediante `tools/build-banner.py` (Pillow solo se necesita para regenerarlo). No se incluyen fuentes TTF ni binarios de terceros.

La instalación usa DNF y fuentes originales. Las versiones y hashes de Starship, Nerd Fonts, LazyGit, Lazydocker y Yazi se encuentran en `config/versions.env`; conserva sus licencias originales. Créditos a [Starship](https://github.com/starship/starship), [JetBrains Mono / Nerd Fonts](https://github.com/ryanoasis/nerd-fonts), [Catppuccin](https://github.com/catppuccin/catppuccin), [Tokyo Night](https://github.com/folke/tokyonight.nvim), [Fastfetch](https://github.com/fastfetch-cli/fastfetch), [tmux](https://github.com/tmux/tmux), [Atuin](https://docs.atuin.sh/), y a los proyectos cliente enlazados en este documento. Los nombres y marcas de terceros pertenecen a sus respectivos propietarios. El perfil Windows se registra mediante [JSON fragment extensions](https://learn.microsoft.com/windows/terminal/json-fragment-extensions).
