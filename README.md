# AXiZ Dev Terminal

Entorno de ingeniería para **Fedora**. Configura una terminal Zsh con identidad visual AXiZ, un editor Neovim basado en LazyVim y ocho espacios de trabajo (*workspaces*) sobre tmux: desarrollo, contenedores, Kubernetes, AWS, bases de datos, integraciones, inteligencia artificial y diagnóstico del sistema.

La shell sigue siendo la convencional; las herramientas especializadas se abren bajo demanda. AXiZ no levanta servicios ni abre puertos.

**Plataforma:** Fedora nativo o sobre WSL2 (Fedora WSL, Fedora Remix for WSL), toolbox y distrobox · x86_64 / aarch64 · versión en [`VERSION`](VERSION).

## Contenido

1. [Requisitos](#requisitos)
2. [Instalación](#instalación)
3. [Uso diario](#uso-diario)
4. [Configuración](#configuración)
5. [Temas](#temas)
6. [Actualización y desinstalación](#actualización-y-desinstalación)
7. [Solución de problemas](#solución-de-problemas)
8. [Seguridad](#seguridad)
9. [Documentación adicional](#documentación-adicional)

## Requisitos

- **Fedora** o una distribución basada en Fedora (`ID=fedora` o `ID_LIKE=fedora` en `/etc/os-release`), con los repositorios DNF activos. Fedora Atomic (Silverblue, Kinoite…) no admite `dnf install`: en ese caso, instala AXiZ dentro de toolbox o distrobox.
- Un usuario normal con acceso a `sudo`.
- Acceso a los repositorios de Fedora y a GitHub, y a PyPI si usas `--full` o `--with-clients`. El instalador prepara Python 3.11 o posterior.
- Una terminal con soporte de True Color. El instalador incluye la fuente **JetBrainsMono Nerd Font Mono** para los iconos.
- **Solo en WSL:** Windows Terminal e interoperabilidad con Windows, para crear el perfil y la fuente de forma automática (ver [docs/windows-wsl.md](docs/windows-wsl.md)).

La instalación no requiere Docker, bases de datos, una cuenta AWS ni un clúster Kubernetes: solo se necesitan al usar el workspace correspondiente.

## Instalación

### Desde el código fuente

Clona el repositorio en el sistema de archivos de Fedora (por ejemplo `~/src/linux-dev-terminal`) y ejecuta el instalador desde su raíz, **sin `sudo`**. El instalador pide elevación solo para DNF y para cambiar la shell.

```bash
bash install.sh --help
bash install.sh --full
```

| Opción | Efecto |
| --- | --- |
| *(ninguna)* | Base, temas y herramientas de los ocho workspaces disponibles en DNF. |
| `--full` | Instalación estándar con los cinco clientes opcionales y los alias de terminal activados. |
| `--with-clients` | Añade Harlequin, Posting, Hugging Face CLI, pgcli y mycli en entornos aislados de `uv`. Recomendada si usas bases de datos, APIs o Hugging Face. |
| `--minimal` | Solo la base, que incluye Zsh, Starship, fzf, eza, bat, zoxide, ripgrep, fd, Fastfetch, tmux, btop, `iproute`, `unzip`, `jq` y `openssh-clients`. Los workspaces siguen disponibles con las herramientas instaladas. |
| `--keep-shell` | Conserva tu shell de inicio; Zsh se abre con `zsh`. |
| `--aliases` / `--no-aliases` | Activa o no los alias de terminal sin preguntar (ver [Alias de terminal](#alias-de-terminal)). |
| `--skip-windows` | Solo WSL: no modifica Windows (el perfil queda listo para aplicarlo a mano). |

Puedes desactivar los alias con `--full --no-aliases`. Si combinas `--minimal` y `--full`, la última opción determina qué herramientas de DNF se instalan.

Qué instala:

- **Desde DNF:** la base y las herramientas de los workspaces (Neovim, LazyGit, Atuin, Delta, K9s, Helm, AWS CLI, kubectl, clientes de PostgreSQL/MySQL/Redis, kcat, grpcurl, HTTPie, uv, Task…). Si falta un paquete, se avisa sin cancelar la instalación.
- **Desde la release oficial, con SHA-256 fijado** en [`config/versions.sh`](config/versions.sh): Starship, la Nerd Font y, si DNF no las ofrece, LazyGit, Lazydocker y Yazi.
- **No instala** Docker Engine, runtimes de lenguajes, servidores de bases de datos, Ollama/vLLM, modelos ni los agentes de programación. Tampoco herramientas que no están en Fedora, como Stern, k6, Hurl, websocat, Terraform o mongosh. `axiz doctor` las lista como *externas*.

El instalador pasa a DNF solo los paquetes que faltan. Al repetirlo, actualiza los archivos de AXiZ que cambiaron, los respalda antes de escribir y conserva un solo bloque de AXiZ en `.zshrc`.

### Desde una release

Descarga de la misma release el instalador autocontenido y su suma de comprobación. Después, desde la carpeta que los contiene (sustituye `X.Y.Z` por la versión):

```bash
sha256sum -c axiz-dev-terminal-vX.Y.Z.sh.sha256
bash axiz-dev-terminal-vX.Y.Z.sh --full
```

La suma verifica la integridad del archivo, no la identidad de quien lo publica. El instalador autocontenido admite las mismas opciones y además `--uninstall`.

### Verificación

Abre una terminal nueva (o ejecuta `zsh`) y comprueba:

```bash
axiz --version
axiz doctor
axiz home
```

`axiz doctor` separa las herramientas **base** (requeridas), las **instaladas por AXiZ** y las **externas** (opcionales, que AXiZ usa si existen). También muestra si cada agente usa tu **suscripción** y avisa si hay variables de entorno que lo harían facturar por API. Selecciona **JetBrainsMono Nerd Font Mono** en tu emulador de terminal; en WSL, el perfil de Windows Terminal ya la usa. Si algo no se aplicó, el `LEEME.txt` de la carpeta de respaldo que indica el instalador explica cómo completarlo.

### IDE y agentes de programación

Inicializa el editor una sola vez; el comando pide autorización antes de descargar LazyVim y sus extensiones:

```bash
axiz ide setup
```

Al abrirlo por primera vez, revisa `:Lazy`, `:Mason` y `:checkhealth`. Los datos del editor se aíslan con `NVIM_APPNAME=axiz-nvim`, así que `~/.config/nvim` no se modifica. Neovim 0.11.2 o posterior es necesario para LazyVim.

Los agentes se instalan y autentican con sus distribuciones oficiales, con tu suscripción. AXiZ solo los lanza y no lee ni toca sus credenciales:

| Cliente | Referencia | Verificación |
| --- | --- | --- |
| Codex | [CLI oficial](https://developers.openai.com/codex/cli) | `codex --version`, `codex login` |
| Claude Code | [Instalación oficial](https://code.claude.com/docs/en/setup) | `claude --version` |
| Antigravity | [CLI oficial](https://antigravity.google/docs/cli/tutorial/) | `agy --version` |
| Kiro (opcional, desactivado por defecto) | [CLI oficial](https://kiro.dev/docs/cli/) | `kiro-cli --version`, `kiro-cli login` |
| Agent Deck (opcional) | [Repositorio](https://github.com/asheshgoplani/agent-deck) | `agent-deck` en PATH |
| Conda (opcional) | [Documentación](https://docs.conda.io/) | `conda env list` |

AXiZ detecta una instalación de Conda existente y no instala una segunda ni descarga modelos de IA.

### Primer proyecto

```bash
axiz dev "$HOME/projects/payments-api"
# Proyecto Python con un entorno Conda existente:
axiz dev "$HOME/projects/credit-agent" --conda credit-agent
```

Sustituye las rutas por las tuyas. Desde un repositorio, `axiz dev` detecta su raíz Git. Desde `$HOME`, muestra un selector de proyectos.

## Uso diario

### Home y atajos de Zsh

Al abrir una Zsh interactiva (fuera de tmux y SSH) se muestra Home: el logo AXiZ, las versiones de las herramientas y los accesos a los workspaces. El prompt muestra el directorio, la rama y el estado de Git, los lenguajes, el entorno Python, el contexto cloud, la duración y el error del último comando.

| Atajo (con la línea vacía) | Comando | Función |
| --- | --- | --- |
| Alt+0 | `axiz home` | Volver a mostrar Home. |
| Alt+1 … Alt+8 | `axiz dev` … `axiz system` | Abrir el workspace (tabla siguiente). |
| Alt+M | `axiz` | Menú de workspaces y Settings. |
| Ctrl+R | Atuin o fzf | Buscar en el historial. |
| Ctrl+T / Alt+C | fzf | Buscar archivos / directorios. |

Se añaden `ll`, `la` y `lt` (eza), `bat` y `z`/`zi` (zoxide) sin reemplazar tus alias. Los atajos Alt se pueden desactivar en `user.toml`.

#### Alias de terminal

El instalador pregunta al inicio si quieres activar los alias y guarda la respuesta como `aliases = true|false` en `user.toml`. Al reinstalar se conserva tu elección. `--full` y `--aliases` los activan, y `--no-aliases` los desactiva. También puedes editar `user.toml` y abrir una Zsh nueva. Si ya tienes un alias o una función con el mismo nombre (por ejemplo, en `~/.zshrc`), se conserva el tuyo.

| Prefijo | Herramienta | Ejemplos |
| --- | --- | --- |
| `fd:` · `tm:` | Sistema y tmux | `fd:al [texto]` lista los alias; `fd:doctor`, `fd:ports`, `fd:uz <zip> <carpeta>`. |
| `gt:` · `jv:` · `mv:` · `sb:` | Git, Java, Maven y Spring Boot | `gt:st`, `gt:df:st`, `jv:al` (elige JDK y ajusta `JAVA_HOME`), `mv:ci`. |
| `dk:` | Docker | `dk:ps`, `dk:b <imagen:tag>`, `dk:deep:dry` (simula la limpieza completa antes de `dk:deep`). |
| `kc:` · `hm:` · `mk:` · `k3:` | Kubernetes, Helm, Minikube y k3d | `kc:g:pd`, `kc:c:sc <namespace>`, `kc:ex <pod>`, `mk:dk`. |
| `kk:` | Kafka (`$KAFKA_HOME/bin`) | `kk:ls`, `kk:cs <topic>`. |
| `aws:` · `tf:` · `ps:` | AWS, Terraform y pass | `aws:who`, `tf:pn`. `tf:ap` y `tf:dt` no piden confirmación. |
| `py` · `cd:` · `jp:` · `ts:` · `ol:` | Python, Conda, Jupyter, TensorFlow y Ollama | `cd:at <env>`, `jp:lab`, `ol:ls`. |
| `cx:` · `cl:` · `ag:` | Codex, Claude Code y Antigravity | `cx:rs:lt`, `cl:pn`, `ag:rs:lt`. |

La lista completa está en `config/zsh/commands.zsh`. Aparte de los alias y siempre activo, `env.zsh` define valores genéricos (`WORKSPACE_DIR`, `DATASETS_PATH`, `JAVA_HOME`, `EDITOR`) y carga nvm y Conda si existen; respeta los valores que ya tengas. Las rutas personales, como las unidades de Windows, se exportan en tu `~/.zshrc`.

Con Docker y su complemento Compose, los alias `:up` arrancan cada proyecto. Añade `-d` para dejarlo en segundo plano. Los alias `:dw` retiran los contenedores y conservan los volúmenes.

| Arrancar / detener | Archivo instalado bajo `$HOME/Apps` | Puertos locales |
| --- | --- | --- |
| `pg:up` / `pg:dw` | `Postgres/axiz-compose.yml` | PostgreSQL `5432`, Adminer `9010` |
| `rd:up` / `rd:dw` | `Redis/axiz-compose.yml` | Redis `6379`, Redis Insight `9011` |
| `mg:up` / `mg:dw` | `Mongodb/axiz-compose.yml` | MongoDB `27017`, mongo-express `9012` |
| `kk:up` / `kk:dw` | `Kafka/axiz-compose.yml` | Kafka `9092`, listener interno `29092` |

PostgreSQL, MongoDB y mongo-express usan `axiz` como usuario por defecto. El instalador genera contraseñas en `${XDG_CONFIG_HOME:-$HOME/.config}/axiz-dev-terminal/compose/.env` y las conserva al actualizar. Puedes ajustar ahí los puertos `AXIZ_*_PORT` si tus proyectos existentes los usan. En Redis Insight, agrega la conexión `redis:6379`.

Cada Compose tiene sus propios volúmenes. Los proyectos existentes en `$HOME/Apps` mantienen sus archivos y datos. Kafka usa KRaft y arranca con un clúster independiente.

### Workspaces

| Atajo | Comando | Workspace | Para qué |
| --- | --- | --- | --- |
| Alt+1 | `axiz dev [dir] [--conda env]` | Developer | Neovim, agente principal y asesores (Codex, Claude, Antigravity o Kiro), LazyGit, tareas y worktrees. |
| Alt+2 | `axiz docker [dir]` | Containers | Contenedores, imágenes, volúmenes y Compose (Lazydocker). |
| Alt+3 | `axiz kube [dir]` | Kubernetes | Deployments y sus dependencias en solo lectura (K9s, Helm). |
| Alt+4 | `axiz cloud [dir]` | Cloud | Inventario AWS por perfil y región; Terraform/OpenTofu. |
| Alt+5 | `axiz db [dir]` | Databases | PostgreSQL, MySQL/MariaDB, MongoDB y Redis con perfiles locales. |
| Alt+6 | `axiz api [dir]` | Integrations | HTTP/GraphQL (Posting), gRPC, Kafka y pruebas de contrato. |
| Alt+7 | `axiz ia [dir]` | AI Engineering | vLLM, Ollama y Hugging Face: modelos, métricas y comparación. |
| Alt+8 | `axiz system [dir]` | System | btop, servicios, journal, sockets y uso de disco. |

Cada workspace es una sesión tmux identificada por el directorio y el tema: si repites el comando, la recupera en lugar de crear otra. Con `--detached`, la sesión se prepara sin adjuntarte a ella. AXiZ no se conecta a ningún servicio externo al abrir un workspace: cada inspector pide una selección explícita. El detalle de cada workspace está en [docs/workspaces.md](docs/workspaces.md) y los ejemplos por tecnología (Java, Python, Node, Angular, Serverless, datos, IA, infraestructura), en [docs/tutoriales.md](docs/tutoriales.md).

### tmux

Dentro de un workspace, pulsa el prefijo `Ctrl+B`, suelta y pulsa la segunda tecla:

| Tecla | Acción |
| --- | --- |
| `w` | Listar las ventanas (incluidas las de agentes ocultos). |
| `n` / `p` | Ventana siguiente / anterior. |
| Flechas | Cambiar de panel. |
| `z` | Maximizar o restaurar el panel activo. |
| `x` | Cerrar el panel activo (con confirmación). |
| `d` | Desconectarse sin terminar los procesos. |
| `F1` / `F2` / `F3` | *Developer:* mostrar u ocultar el agente principal / primer asesor / segundo asesor ([roles](docs/workspaces.md#agentes-principal-y-asesores)). |
| `F4` / `F5` / `F6` | *Developer:* ventana `agents` / terminal del proyecto / LazyGit. |

Ocultar un agente no lo detiene: su panel se mueve a otra ventana. Para volver a Home, pulsa `Ctrl+B d` y ejecuta `axiz home`. Para retomar el trabajo, repite el comando del workspace. Las sesiones sobreviven a la desconexión mientras el servidor tmux siga activo.

### Referencia de comandos

| Comando | Descripción |
| --- | --- |
| `axiz` | Menú de workspaces y Settings. |
| `axiz home` · `axiz banner` · `axiz info [--full]` | Bienvenida, logo e inventario de herramientas. |
| `axiz doctor` | Herramientas base, instaladas por AXiZ y externas; sesión de cada agente. |
| `axiz <workspace> [dir] [--detached]` | Abrir o recuperar un workspace (tabla anterior). |
| `axiz ide setup` · `axiz ide open` | Preparar o abrir el IDE aislado. |
| `axiz agent codex\|claude\|agy\|kiro [--resume]` | Mostrar, ocultar o recuperar un agente activo. |
| `axiz consult <asesor> 'pregunta'` | Consulta puntual a un asesor, con confirmación, solo con la suscripción, con límite de tiempo y sin adjuntar archivos. |
| `axiz worktree` | Listar y crear worktrees de Git. |
| `axiz delta [args de git]` | `git diff` con Delta y configuración aislada. |
| `axiz sessions` | Sesiones tmux del tema activo. |
| `axiz theme [nombre]` | Consultar o cambiar el tema. |
| `axiz settings` | Menú de preferencias, rutas y diagnóstico. |
| `axiz update /ruta/al/checkout [opciones]` | Ejecutar `install.sh` de un checkout local ya revisado (sin `git pull`). |
| `axiz help` · `axiz <comando> --help` | Ayuda de argumentos. |

Los comandos `_pane`, `_toggle`, `_flags` y `context-alert` son internos: los usan Zsh, Starship y tmux.

## Configuración

AXiZ se instala en `${XDG_CONFIG_HOME:-~/.config}/axiz-dev-terminal/`. Las preferencias personales viven allí, fuera del repositorio, y la reinstalación nunca las reemplaza.
Los alias de Zsh usan el `dk-clean.sh` instalado en ese directorio. Puedes mover el checkout después de instalar.

Si tienes alias propios en Bash y cargas funciones mediante `~/.bash_functions`, ubica la función `dk_clean` en el directorio que lee tu cargador (por ejemplo, `~/.bash_functions.d/docker/dk-clean.bash`). La función puede ejecutar una copia del script `dk-clean.sh` en `~/.local/bin/`.

| Archivo en el repositorio | Archivo local | Finalidad |
| --- | --- | --- |
| `config/axiz/settings.toml` | *(se instala; no editar)* | Valores por defecto de Home, atajos, historial y alertas. |
| `config/axiz/user.toml.example` | `axiz/user.toml` | Tus cambios sobre `settings.toml`. |
| `config/axiz/developer.json` | *(se instala; no editar)* | Perfiles de proyecto, lenguajes, editor y agentes por defecto. |
| `config/axiz/developer.local.json.example` | `axiz/developer.local.json` | Tus proyectos, perfiles, entornos, tareas y comandos de agentes. |
| `config/axiz/connections.toml.example` | `axiz/connections.toml` | Conexiones a bases de datos, Kafka, servidores de modelos y tareas de IA. |
| `.env.example` | *(variables de entorno)* | Referencia de tokens y variables opcionales. |

Copia solo los ejemplos que necesites (no sobrescribe los existentes):

```bash
cfg="${XDG_CONFIG_HOME:-$HOME/.config}/axiz-dev-terminal/axiz"
mkdir -p "$cfg"
(umask 077; cp -n config/axiz/user.toml.example "$cfg/user.toml")
(umask 077; cp -n config/axiz/developer.local.json.example "$cfg/developer.local.json")
(umask 077; cp -n config/axiz/connections.toml.example "$cfg/connections.toml")
chmod 600 "$cfg"/*.toml "$cfg"/*.json
```

- **`user.toml`:** solo se aplican las claves de `settings.toml` con el mismo tipo de valor.
- **`developer.local.json`:** los objetos se combinan, las listas reemplazan los valores por defecto y `null` elimina una entrada. El objeto `$comment` del ejemplo es solo documentación.
- **`.env.example`:** no se carga automáticamente. Inyecta los tokens desde tu gestor de secretos o shell de confianza antes de crear la sesión tmux.
- **Credenciales nativas:** los perfiles AWS, kubeconfigs, contextos Docker y credenciales de cada cliente se gestionan con sus propias herramientas.

## Temas

```bash
axiz theme              # tema actual y disponibles
axiz theme tokyo-night  # axiz-dark | catppuccin-mocha | tokyo-night
exec zsh
```

El tema coordina Starship, fzf, tmux, LazyGit, btop, Yazi y Neovim. La selección persiste, y cada tema usa su propio servidor tmux. En WSL, elige también el esquema equivalente en Windows Terminal.

## Actualización y desinstalación

Obtén y revisa la nueva versión, guarda tu trabajo y cierra las sesiones afectadas. Después, desde la raíz del checkout:

```bash
bash install.sh --with-clients
# o, desde cualquier lugar:
axiz update /ruta/al/checkout --with-clients
```

Las preferencias, conexiones e historiales se conservan. Las sesiones tmux abiertas pueden necesitar recrearse.

> **Instalaciones anteriores (hasta la versión 1.3.0):** la configuración se movió de `~/.config/fedora-dev-terminal` a `~/.config/axiz-dev-terminal`. La reinstalación copia tus preferencias, reemplaza el bloque antiguo de `.zshrc` y deja la carpeta anterior intacta, para que la borres cuando verifiques la nueva instalación.

Para revertir los cambios (los respaldos están en `${XDG_STATE_HOME:-~/.local/state}/axiz-dev-terminal/backups/`):

```bash
bash uninstall.sh --latest   # solo la última instalación
bash uninstall.sh            # todas, de la más nueva a la más antigua
```

El rollback comprueba los hashes de cada archivo y se detiene si encuentra cambios personales posteriores. No elimina paquetes DNF, entornos de `uv`, fuentes, historial de Atuin ni sesiones tmux.

## Solución de problemas

| Síntoma | Comprobación |
| --- | --- |
| El instalador rechaza la distribución | `grep -E '^ID(_LIKE)?=' /etc/os-release` debe mostrar `fedora`. En Fedora Atomic, usa toolbox o distrobox. |
| No aparece Home | La shell debe ser Zsh interactiva, fuera de tmux/SSH, con `banner = true`. |
| `dk:deep:max` menciona `DK_CLEAN_SCRIPT` y una ruta del checkout | En Bash, revisa `type dk_clean` y `printenv DK_CLEAN_SCRIPT`. Configura la función para usar tu copia local del script (por ejemplo, `~/.local/bin/dk-clean.sh`) y elimina de tus archivos de inicio cualquier valor antiguo de `DK_CLEAN_SCRIPT`. Abre una terminal nueva y prueba `dk:deep:max:dry`. |
| Iconos incorrectos | Selecciona JetBrainsMono Nerd Font Mono en tu terminal (en WSL, ver [docs/windows-wsl.md](docs/windows-wsl.md)). |
| Cliente no encontrado | `axiz doctor`. Instala el cliente desde DNF o desde su fuente oficial. |
| IDE sin colores o LSP | `axiz ide setup`, `:Lazy`, `:Mason`, `:checkhealth` y la versión de Neovim. |
| Un agente no abre | Revisa que esté en `roles` (`axiz doctor`), su CLI, su autenticación y el PATH; después, prueba F1–F3. |
| La sesión no cambia de entorno Conda | Guarda tu trabajo, cierra la sesión anterior y vuelve a abrirla con `--conda`. |
| Un atajo Alt no funciona | Usa `axiz` o el comando directo; comprueba `hotkeys` en `user.toml` y que tu terminal no capture la tecla. |
| Conexión rechazada | Revisa el perfil, TLS, las credenciales, la conectividad y los permisos. No desactives TLS para destinos remotos. |

## Seguridad

- **Mínimo privilegio:** usa identidades IAM/RBAC y cuentas SQL/MongoDB/Redis de solo lectura. Las alertas de producción (`production_pattern`) son una heurística por nombre, no una política de autorización. El modo readonly de las herramientas no sustituye los permisos efectivos.
- **Secretos:** evita ponerlos en argumentos, URLs, historial, ejemplos o Git. Los inspectores ocultan ciertos campos, pero no son un sistema DLP: los logs, ConfigMaps y respuestas de los agentes pueden contener datos sensibles.
- **Historial y entorno:** Atuin se configura sin sincronización y respeta una integración personal existente. direnv solo se activa por preferencia y exige `direnv allow` en cada proyecto.
- **Agentes:** los comandos de shell, los editores y los agentes conservan sus propios mecanismos de aprobación. El modo plan no es un sandbox del sistema operativo.
- **Suscripciones:** AXiZ usa solo las sesiones de las CLIs oficiales. No gestiona tokens ni ofrece inferencia a terceros. `axiz consult` descarta las variables de API key y `axiz doctor` avisa si existen (ver [Suscripciones y facturación](docs/workspaces.md#suscripciones-y-facturación)).

## Documentación adicional

| Documento | Contenido |
| --- | --- |
| [docs/workspaces.md](docs/workspaces.md) | Cada workspace en detalle: Developer, Containers, Kubernetes, Cloud, Databases, Integrations, AI Engineering y System. |
| [docs/tutoriales.md](docs/tutoriales.md) | Flujos por tecnología: Java, Python, Node/.NET, Serverless, Angular, datos, agentes de IA e infraestructura. |
| [docs/windows-wsl.md](docs/windows-wsl.md) | Lo específico de WSL: perfil y fuente de Windows Terminal, aplicación manual y diferencias. |
| [docs/desarrollo.md](docs/desarrollo.md) | Arquitectura, convenciones, pruebas, CI y publicación. |

## Licencia

El código se distribuye bajo la licencia MIT ([`LICENSE`](LICENSE)). El logotipo y la marca AXiZ quedan fuera de esa licencia: publicarlos requiere autorización. Las fuentes y herramientas externas conservan sus propias licencias. Referencias oficiales: [LazyVim](https://www.lazyvim.org/), [Task](https://taskfile.dev/), [K9s](https://k9scli.io/), [AWS CLI](https://docs.aws.amazon.com/cli/), [Harlequin](https://harlequin.sh/), [Posting](https://posting.sh/), [Vi Mongo](https://github.com/kopecmaciej/vi-mongo), [vLLM](https://docs.vllm.ai/), [Ollama](https://docs.ollama.com/) y [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli).
