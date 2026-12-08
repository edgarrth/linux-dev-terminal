# Desarrollo y mantenimiento

Arquitectura, convenciones, pruebas, CI y publicación de AXiZ Dev Terminal. Para instalar y usar AXiZ, consulta el [README](../README.md).

## Arquitectura

```mermaid
flowchart TD
    TERM[Terminal: nativa o Windows Terminal en WSL] --> Z[Zsh + Starship / Home]
    Z --> CLI[bin/axiz · CLI Python]
    CLI --> CFG[Preferencias JSON / TOML]
    CLI --> T[tmux · una sesión por workspace, directorio y tema]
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
    SYS --> HOST[Fedora]
    INSTALL[install.sh / uninstall.sh] --> CFG
    INSTALL --> BACKUP[Respaldos y manifiestos]
    INSTALL -. solo WSL .-> WIN[Perfil y fuente de Windows Terminal]
```

`bin/axiz` es un punto de entrada ligero: interpreta los comandos y delega en `config/axiz/lib/`. Cada sesión tmux se identifica por el workspace, el directorio y el socket del tema; si ya existe, se recupera. Los layouts JSON describen la ventana principal y las auxiliares. Los inspectores se importan solo al abrir su panel, para que los comandos que usa la shell (`_flags`, `context-alert`) respondan rápido. AXiZ no levanta un servidor ni expone puertos.

La instalación funciona en cualquier Fedora (`ID` o `ID_LIKE=fedora`, excepto la familia RHEL). WSL no es un requisito: `is_wsl` en `scripts/common.sh` solo activa la integración opcional con Windows (`scripts/windows.sh`, `scripts/windows_bridge.py` y `config/windows/`). Fedora Atomic se rechaza con un mensaje que sugiere usar toolbox o distrobox.

### Estructura del proyecto

```text
axiz-dev-terminal/
├── install.sh / uninstall.sh  # Instalación, actualización y rollback
├── bin/axiz                   # Punto de entrada de la CLI
├── config/
│   ├── axiz/                  # Preferencias por defecto, ejemplos, banner y lib/ (módulos Python)
│   ├── nvim/                  # IDE (LazyVim aislado con NVIM_APPNAME=axiz-nvim)
│   ├── zsh/                   # shell.zsh, aliases.zsh, env.zsh, commands.zsh y dk-clean.sh
│   ├── atuin/ delta/ fastfetch/  # Configuración nativa que se instala tal cual
│   ├── windows/               # Solo WSL: plantilla de perfil, esquemas y script de fuentes
│   └── versions.sh            # Versiones y SHA-256 de las descargas de GitHub
├── layouts/                   # Ventanas de los ocho workspaces
├── themes/                    # Temas generados (no editar a mano)
├── scripts/                   # Módulos del instalador y del rollback
├── tools/                     # Generadores: temas (theme-source/), banner y release
├── tests/                     # Pruebas automatizadas
├── docs/                      # Documentación detallada
├── assets/                    # Logo fuente del banner
└── .github/workflows/         # CI y releases
```

### Código principal

| Archivo | Responsabilidad |
| --- | --- |
| `install.sh` | Opciones, estado compartido y orden de los pasos de instalación. |
| `scripts/common.sh` | Mensajes, descargas verificadas y detección de plataforma (`is_fedora`, `is_wsl`, `check_platform`). |
| `scripts/packages.sh` | Listas de paquetes DNF (base y workspaces) y clientes `uv` de `--with-clients`. |
| `scripts/configure_linux.py` y `scripts/rollback.py` | Copia de recursos con manifiesto, bloque de `.zshrc`, migración del nombre anterior y restauración con comprobación de hashes. |
| `scripts/windows.sh` y `scripts/windows_bridge.py` | Solo WSL: fragmento de Windows Terminal y fuente para el usuario de Windows. |
| `bin/axiz` | Argumentos, despacho de comandos, paneles, `doctor` y menú de Settings. |
| `config/axiz/lib/common.py` | Rutas, preferencias, tema, selección interactiva, confirmaciones y ejecución sin shell. |
| `config/axiz/lib/home.py` | Banner, inventario local y alerta de contexto de producción. |
| `config/axiz/lib/workspace.py` | Sesiones tmux, layouts y atajos F1–F6. |
| `config/axiz/lib/developer.py` | Proyectos, perfiles, Conda, editor, agentes (roles principal y asesores, sesión de suscripción, `consult` con timeout y diagnóstico), tareas y worktrees. |
| `config/axiz/lib/{local,kube,cloud,database,integrations,ai}.py` | Un inspector por workspace. |
| `config/nvim/init.lua` | Inicialización del IDE y preferencias declarativas. |

### Convenciones

- **Bash:** `set -Eeuo pipefail`. Las variables `AX_*` en MAYÚSCULAS son estado compartido y se declaran todas en `install.sh`; las minúsculas son `local`. El formato lo define `.editorconfig` (lo aplica `shfmt`).
- **Python:** solo biblioteca estándar en tiempo de ejecución; `ruff format` y `ruff check` con la configuración de `pyproject.toml`.
- **Configuración:** JSON o TOML para lo propio; el formato nativo de cada herramienta para lo demás. Comentarios y mensajes en español.
- **Temas:** se editan en `tools/theme-source/` (paleta Catppuccin Mocha) y se regeneran con `python3 tools/build-themes.py`. El banner se regenera con `tools/build-banner.py` (requiere Pillow).
- **Nombres:** `axiz-dev-terminal` para directorios, sockets y marcadores. El nombre anterior (`fedora-dev-terminal`) solo aparece en la migración y el rollback. La carpeta `FedoraWslDev` y el GUID del fragmento de Windows Terminal se mantienen porque cambiarlos duplicaría el perfil.

## Pruebas

### Suite automatizada

La suite se ejecuta desde la raíz, sin credenciales, modelos ni servicios externos. Las herramientas de validación están disponibles en Fedora:

```bash
sudo dnf install -y python3 zsh bats tmux lua ShellCheck ruff
sudo dnf install -y shfmt  # opcional: no existe en todas las versiones de Fedora
bash tests/run.sh
```

`tests/run.sh` ejecuta ShellCheck, `shfmt -d` y ruff, y después `tests/validate.sh` (sintaxis Bash/Zsh/Lua, pruebas Python, comandos básicos, release reproducible y Bats) y `tests/tmux-smoke.sh` (workspace real con ejecutables simulados). Si falta alguna herramienta, esa comprobación se omite con un aviso. `dist/` contiene los artefactos generados y está excluido de Git.

### Pruebas funcionales de la CLI

AXiZ no tiene servidor HTTP propio; su contrato es la CLI. Estas pruebas no instalan nada:

| Prueba | Entrada | Resultado esperado |
| --- | --- | --- |
| Versión | `python3 bin/axiz --version` | `Axiz Dev Terminal <VERSION>` y salida 0. |
| Referencia | `python3 bin/axiz help` | Los ocho comandos de workspace y el resto de comandos; salida 0. |
| Banner | `python3 bin/axiz banner` | Logo y texto `INNOVATION SERVICES S.A.C.`; salida 0. |
| Opciones de instalación | `bash install.sh --help` | Ayuda sin cambios de configuración. |
| Rechazo de opciones | `bash install.sh --not-valid` | Error de opción desconocida; salida distinta de 0. |

Para la verificación instalada se usan `axiz doctor` y `axiz home`, se abre Developer en un proyecto de laboratorio, se prueban F1–F6, el retorno a Home y la recuperación de sesión. La reinstalación y el rollback se comprueban con un usuario, un contenedor toolbox o una distribución desechables.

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

### Pruebas de aceptación

En Fedora nativo y en WSL se comprueban el inicio de Home, la navegación por atajos, el IDE con archivos Java/Python/Angular/YAML, la apertura, ocultación, cierre y recuperación de los tres agentes, la selección Conda y la ejecución de pruebas reales de un proyecto. También se repite la apertura del workspace para verificar que no se duplica la sesión. En WSL se añaden el perfil de Windows Terminal y la fuente. En una cuenta de laboratorio se contrastan Docker, un Deployment con ConfigMap y PVC, un perfil AWS de lectura, las cuatro bases de datos, Posting y los endpoints de IA. La integración con Windows y los clientes de terceros requieren un entorno real; las pruebas offline no los certifican.

## CI y publicación

El workflow de CI (`.github/workflows/ci.yml`) ejecuta `tests/run.sh` como usuario normal en contenedores `fedora:42` y `fedora:latest`. Además comprueba que los paquetes base de `scripts/packages.sh` existan en DNF (y avisa de los opcionales que falten), valida Starship, Fastfetch y Atuin con la configuración del repositorio y analiza la sintaxis del script PowerShell en Windows. Las acciones están fijadas por SHA.

El workflow de release se activa con un tag `vX.Y.Z` que coincida con `VERSION`. Ejecuta el CI, genera `dist/axiz-dev-terminal-vX.Y.Z.sh` y su SHA-256, y se niega a sobrescribir una release existente. Para generar el instalador en local:

```bash
bash tests/run.sh
python3 tools/build-release.py
```

Antes de publicar se revisan los cambios:

```bash
git status --short
git diff --check
git diff --cached --stat
```

`.gitignore` excluye preferencias locales, conexiones, tokens, historiales, directorios de agentes, archivos de instrucciones privados, cachés y `dist/`. Ten en cuenta que un `.gitignore` global también puede ignorar archivos: comprueba con `git status --ignored` que no falte ninguno.
