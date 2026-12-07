# Revisión técnica · AXiZ Dev Terminal 1.3.0

Fecha: 2026-12-06 · Commit revisado: `a98e1f4` (rama `main`)

**Criterio de aceptación:** el instalador debe funcionar en **cualquier Fedora**: nativo (Workstation/Server), Fedora WSL oficial, WSL genérico, Fedora Remix for WSL y derivados con `ID_LIKE=fedora`.

**Alcance:** se revisaron todo el código, la configuración, los tests, el CI y el README. Las pruebas corrieron en una copia temporal o en contenedores desechables; **no se instaló nada en el host ni se modificó el repositorio** (salvo este archivo).

---

## 1. Resumen ejecutivo

| # | Severidad | Hallazgo | Impacto |
|---|---|---|---|
| 1 | 🔴 Bloqueante | `config/versions.env` **no está en Git** (lo ignora `~/.gitignore_global: *.env`) | Un clon limpio falla en `install.sh` línea 7. El CI de GitHub está en rojo por este motivo (run `47717448147`). |
| 2 | 🔴 Bloqueante | El instalador exige `ID=fedora` **y** kernel `*microsoft*` | Solo funciona en 1 de 5 variantes de Fedora. **Tu propio host (Fedora Remix) queda rechazado.** |
| 3 | 🔴 Bloqueante | `axiz dev` falla con tmux 3.5a (el de Fedora 42) | `set-option -t =sesión` → `no such session`. No se puede abrir el workspace Developer. |
| 4 | 🟠 Alta | 9 paquetes de la lista no existen en los repos de Fedora | "Instalar todo" no se cumple: stern, websocat, hurl, k6, watchexec y tflint quedan ausentes, sin plan B. |
| 5 | 🟠 Alta | 41 referencias a WSL/Windows mezcladas con la lógica general | Textos, rutas y nombres asumen WSL incluso en Fedora nativo. |
| 6 | 🟡 Media | El estilo Python es muy denso (637 avisos de ruff) | Es difícil de mantener. Ver §5. |
| 7 | 🟡 Media | El proyecto usa cinco nombres distintos | `axiz-dev-terminal`, `fedora-dev-terminal`, `fedora-wsl-dev-terminal`, `FedoraWslDev`, `linux-dev-terminal` (remoto). |
| 8 | 🟡 Media | El README tiene 1040 líneas y su orden no es lineal | Ver §6. |

Lo bueno: la arquitectura base es sólida. Hay respaldos con manifiesto y hashes, rollback que verifica cambios del usuario, escritura atómica, binarios con SHA-256 fijado, un fragmento de Windows Terminal que no toca `settings.json`, ejecución sin `eval` de entrada del usuario, release reproducible y 49 tests unitarios que pasan.

---

## 2. Pruebas realizadas

| Prueba | Entorno | Resultado |
|---|---|---|
| `bash tests/run.sh` sobre clon limpio (`git archive HEAD`) | host, copia temporal | ❌ `FileNotFoundError: config/versions.env` (hallazgo 1) |
| `bash install.sh --help` en clon limpio | host, copia temporal | ❌ exit 1: `source config/versions.env` falla |
| Suite completa, añadiendo `versions.env` a la copia | host, HOME temporal | ✅ 49 tests Python OK · ✅ sintaxis bash/zsh · ✅ release reproducible y SHA OK · ❌ `tmux-smoke.sh` (hallazgo 3) |
| `tmux-smoke.sh` con la corrección de §3.3 aplicada a la copia | host, tmux 3.5a | ✅ layout amplio, fallback compacto, toggles F1/F2 y reutilización de sesión |
| Chequeo de entorno del instalador y del desinstalador por variante | contenedor `fedora:42` sin red; `os-release` y kernel simulados | ver tabla §3.2 |
| Disponibilidad de paquetes DNF | caché DNF del host (repos oficiales Fedora 42) | 50/59 disponibles; ver §3.4 |
| ShellCheck (`-S warning`) | host | 20 avisos SC2034/SC2154: variables globales compartidas implícitamente entre módulos |
| ruff (E,F,W,B,UP,SIM) | host, `uvx` efímero | 637 avisos: 253 E701, 181 E501, 104 E702, 64 B023, 10 imports sin uso |
| Regenerar temas (`tools/build-themes.py`) | copia temporal | ✅ `themes/` y `config/windows/` sincronizados con sus fuentes |
| CI en GitHub (último run) | GitHub Actions | ❌ falla por el hallazgo 1 |

**No se pudo completar:** la instalación end-to-end dentro de contenedores Fedora 42/44. La red de este equipo hacia los mirrors de Fedora iba a 4–10 KB/s (hacia GitHub, a ~1 MB/s), y DNF no terminó de descargar metadatos en más de 25 minutos. Bats, shfmt y luac no están en el host, así que esas comprobaciones se omitieron. **Recomendación:** repetir `docker run fedora:44 … bash install.sh` cuando haya buena red, con un usuario con sudo (el script quedó en `/tmp/claude-1000/s/862357837886/scratchpad/install-test.sh`).

---

## 3. Compatibilidad con "cualquier Fedora"

### 3.1 Dónde está el bloqueo

- `scripts/common.sh:29`: `[[ "${ID:-}" == 'fedora' ]]` rechaza Remix (`ID=fedoraremixforwsl`) y derivados.
- `scripts/common.sh:31`: `[[ "${ft_kernel,,}" == *microsoft* ]]` rechaza Fedora nativo.
- `uninstall.sh:19-21`: duplica los mismos dos chequeos.

### 3.2 Resultado por variante (probado)

| Variante | install.sh | uninstall.sh |
|---|---|---|
| Fedora nativo | ❌ "Ejecuta este archivo dentro de tu Fedora en WSL." | ❌ "Solo Fedora WSL." |
| Fedora WSL oficial (`ID=fedora`) | ✅ | ✅ |
| Fedora Remix for WSL (`ID=fedoraremixforwsl`, `ID_LIKE=fedora`) | ❌ "Este instalador es para Fedora…" | ❌ "Solo Fedora." |
| WSL con kernel personalizado | ❌ | ❌ |
| Derivado con `ID_LIKE=fedora` | ❌ | ❌ |

### 3.3 Correcciones propuestas (simples)

1. **Detectar Fedora por `ID` o `ID_LIKE`**, en una sola función compartida por `install.sh` y `uninstall.sh`:
   ```bash
   is_fedora() { [[ $ID == fedora || " ${ID_LIKE:-} " == *" fedora "* ]]; }
   ```
2. **No exigir WSL.** Detectarlo solo para decidir si se ejecuta la integración con Windows:
   ```bash
   is_wsl() { [[ -n ${WSL_DISTRO_NAME:-} || -e /proc/sys/fs/binfmt_misc/WSLInterop ]]; }
   ```
   `configure_windows` se ejecuta solo si `is_wsl && FT_SKIP_WINDOWS=0`. En Fedora nativo no debe generar el fragmento manual ni el aviso "no es accesible desde esta sesión WSL" (hoy ocurre en `scripts/windows.sh:80-86`).
3. **Fedora Atomic (Silverblue/Kinoite/CoreOS):** `dnf install` no aplica. Hay que detectar `/run/ostree-booted` y salir con un mensaje claro (por ejemplo, "usa toolbox/distrobox"), o soportarlo de forma explícita.
4. **tmux 3.5a** (`bin/axiz:333-335`): cambiar `'-t', '=' + name` por `'-t', '=' + name + ':'` en los tres `set-option`. Se verificó que así pasa la prueba real. El CI de Ubuntu usa tmux 3.4 y por eso no lo detectaba.
5. **Tests:** agregar un test Bats o unitario de `verify_environment` con `os-release` simulado (hoy no existe ninguno). También conviene ejecutar `tmux-smoke.sh` en el job Fedora, que ya está previsto en el CI pero no llega a ejecutarse por el hallazgo 1.

### 3.4 Paquetes (repos oficiales Fedora 42)

- **No existen en Fedora:** `lazygit`, `yazi`, `lazydocker` (estos tres tienen fallback desde GitHub con SHA) y `stern`, `websocat`, `hurl`, `k6`, `watchexec`, `tflint` (**sin fallback**: quedan ausentes).
- `kubectl` se instala por ruta (`/usr/bin/kubectl`). En Fedora ≥ 41 lo proveen los paquetes versionados `kubernetes1.XX-client`, y `redis-cli` lo provee `valkey`. Esto no se pudo verificar offline; conviene comprobarlo en el CI.
- Si el objetivo es "instalar todo", hay que elegir **una** política y documentarla: (a) solo DNF y el resto queda como opcional en `axiz doctor`, o (b) un fallback GitHub+SHA genérico, guiado por una tabla en `versions.env`, en lugar del `case` por herramienta de `scripts/extras.sh`. Recomiendo (a) por simplicidad, con la lista "no DNF" visible en el README.
- `doctor` lista ~65 herramientas (terraform, mongosh, sam, func…) que el instalador nunca intenta instalar. Conviene separar en `doctor` lo **"instalado por AXiZ"** de lo **"externo, opcional"**.

---

## 4. Referencias a WSL/Windows (inventario)

Las referencias se clasifican en tres grupos según qué hacer con ellas.

**A. Texto que debe volverse genérico ("Fedora")** — sin lógica:

| Archivo | Línea |
|---|---|
| `bin/axiz` | 127 (`SYSTEM / FEDORA WSL`), 451 (descripción argparse) |
| `config/axiz/lib/local.py` | 18 (`System · Fedora WSL`) |
| `config/tmux/axiz.conf` y `themes/*/tmux.conf` | 18 (`Fedora WSL` en la barra de estado). Se puede usar `#(. /etc/os-release; echo $NAME)` o simplemente `Fedora`. |
| `install.sh` | 20, 58, 65 (ayuda) |
| `config/zsh/fedora-dev.zsh` | 1 (`fedora-wsl-dev-terminal`) |
| `LICENSE` | 3 (`Fedora WSL Dev Terminal contributors`) |
| `scripts/report.sh` | 10, 20, 33-43, 72: el LEEME y el resumen final hablan siempre de Windows Terminal. Deben mostrar esa parte solo si `is_wsl`. |

**B. Bloqueos que hay que eliminar** — ver §3.1: `scripts/common.sh:31`, `uninstall.sh:21`.

**C. Integración legítima con WSL**, que debe quedar **aislada y opcional**: `scripts/windows.sh`, `scripts/windows_bridge.py`, `config/windows/*` (`wsl.exe`, `wslpath`, `WSLENV`, `FedoraWslDev`). Es correcta como módulo, pero hoy se ejecuta siempre. Con `is_wsl` como única puerta de entrada queda claro que es un complemento.

**README:** tiene 13 menciones de WSL y unas 40 de Windows/Windows Terminal. Propuesta: plataforma "Fedora (nativo o WSL2)", y una sola sección **"Integración con Windows (solo WSL)"** que concentre el perfil de Windows Terminal, la fuente, `wsl --shutdown`, Docker Desktop y los límites de GPU y sensores.

---

## 5. Buenas prácticas, estandarización y simplicidad

### 5.1 Bash
- ✅ `set -Eeuo pipefail`, `trap`, `--` en rutas, `mktemp`, `umask 077`, descargas con `--proto =https` y SHA-256.
- ⚠️ **Estado global implícito:** `ft_user`, `ft_distro`, `ft_previous_shell`, `ft_fonts_ready`, `ft_zshrc` y los `FT_*_STATUS` se crean en un módulo y se leen en otro (ShellCheck SC2034/SC2154 ×20). Conviene declararlos todos en `install.sh` (un bloque "estado del instalador") o pasarlos como argumentos.
- ⚠️ **Estilo inconsistente:** `install_fonts`, `configure_shell`, `install_starship`, `validate_prompt`, `write_report` y `configure_windows` no indentan su cuerpo. Los demás sí.
- ⚠️ `tests/run.sh` usa `shellcheck --severity=error` (demasiado permisivo), y `shfmt -ln bash file >/dev/null` **solo parsea, no verifica el formato**: debería ser `shfmt -d`.
- ⚠️ `scripts/windows.sh` incrusta tres heredocs de Python. Esa lógica cabe en `windows_bridge.py`, que ya existe.
- ⚠️ `--with-cloud` es una opción "de compatibilidad" que solo tiene efecto con `--minimal`. Se puede eliminar para simplificar.

### 5.2 Python
- ✅ Solo usa la biblioteca estándar, `tomllib`, ejecución con listas de argumentos, timeouts, `NoRedirect`, límite de 8 MiB y sanitización de caracteres de control.
- ⚠️ **Densidad:** 253 sentencias `if x: y` en una línea, 104 `;` y 181 líneas de más de 120 caracteres (hay líneas de más de 400 en `database.py:56-58`, `bin/axiz:36,44,465` y `cloud.py`). Es la principal barrera de mantenimiento. Recomiendo adoptar `ruff format` y `ruff check` con un `pyproject.toml` mínimo y ejecutarlos en el CI.
- ⚠️ **Duplicación:**
  - La lista de temas aparece en 4 sitios: `bin/axiz:40`, `common.py:26`, `fedora-dev.zsh:16` y `build-themes.py`.
  - El patrón de producción está duplicado (`settings.toml` y `common.scope()`); el mismo `user.toml.example` advierte de que no coinciden.
  - `developer.config()` se relee del disco en cada llamada, varias veces por acción.
- ⚠️ `bin/axiz` mezcla CLI, banner, tmux y diagnóstico en 521 líneas. Mover `workspace` y `toggle_agent` a `lib/tmux.py` y `banner`/`info` a `lib/home.py` deja el entrypoint en ~150 líneas.
- ⚠️ El parámetro `home(startup)` no se usa. Hay 10 imports sin uso (`show` en `bin/axiz`, `run` y `safe_arg` en `ai.py`, `shutil` en `local.py`, `hashlib` en `extract_fonts.py` y otros en los tests).
- ⚠️ `common.choose()` busca `CONFIG.parent/'themes'`. En la instalación funciona, pero desde el checkout apunta a `config/themes`, que no existe, y la paleta fzf se pierde sin avisar.
- ℹ️ Los 64 avisos B023 (lambda en bucle) no son bugs, porque la lambda se ejecuta en el momento. Aun así, con `attempt(fn, *args)` en lugar de `attempt(lambda: …)` desaparecen y el código queda más claro.

### 5.3 Rendimiento de arranque de Zsh
Cada shell nueva lanza **cuatro procesos Python** (`axiz setting atuin`, `setting direnv`, `setting hotkeys` y `startup`), cada uno de ~130 ms porque importa todos los inspectores. Propuesta: que `axiz startup` imprima de una vez los flags (`atuin=1 direnv=0 …`) para hacer **una sola llamada**, o que Zsh lea `user.toml` con `grep`. Además, el import de los inspectores en `bin/axiz` puede hacerse de forma diferida, solo cuando se usan.

### 5.4 Configuración
- ✅ Hay una separación clara entre defaults versionados (`settings.toml` y `developer.json`) y overrides locales (`user.toml`, `developer.local.json` y `connections.toml`), y los ejemplos están documentados.
- ⚠️ **Nombres:** conviene unificar en un solo identificador, por ejemplo `axiz`: directorio `~/.config/axiz`, variable `AXIZ_DIR`, marcadores `# >>> axiz >>>`, fragmento `AxizDev` y prefijo de variables `AXIZ_`/`ax_`. Para no romper instalaciones existentes, basta una migración puntual en `configure_linux.py` (mover `fedora-dev-terminal` → `axiz`).
- ⚠️ `config/versions.env`: además de añadirlo a Git, conviene renombrarlo a `versions.conf` o `versions.sh` para que ningún `*.env` global vuelva a ignorarlo. Como respaldo, añadir `!config/versions.env` al `.gitignore` del repo.
- ⚠️ `config/` contiene a la vez las **fuentes** de los temas (`tmux/`, `btop/`, `yazi/`, `lazygit/` y `starship.toml`, en paleta Catppuccin) y configuración que se instala. Conviene mover las fuentes a `themes/_source/` para que quede claro qué se edita y qué se genera. `config/starship.toml` se instala solo como fallback.
- ℹ️ `.gitignore` excluye `**/AGENTS.md` y `**/CLAUDE.md` en todo el repo. Es intencional según el README, pero impide versionar instrucciones de agentes del propio proyecto si algún día se necesitan.

### 5.5 CI/CD
- ✅ `permissions: contents: read`, `persist-credentials: false`, release protegida contra sobrescritura y verificación de tag contra `VERSION`.
- ⚠️ Las acciones están fijadas por tag (`@v6.1.0`) y no por SHA; es aceptable, pero conviene fijarlas por SHA.
- ⚠️ El job `linux` usa Ubuntu, y el producto es solo para Fedora. Ejecutar todo en `fedora:latest` (incluido Bats y el smoke de tmux) habría detectado el hallazgo 3.
- Falta una matriz `fedora:42` y `fedora:latest` y un test de `verify_environment`.

---

## 6. README: coherencia y secuencia

**Problemas de secuencia:**
1. "Tema y diagnóstico" y "Actualización y desinstalación" están **dentro de "Seguridad y operación"**; deberían ser secciones propias.
2. "Instalación → Primer proyecto" usa `--conda` y perfiles antes de explicarlos (§ Configuración y § Developer aparecen 100–300 líneas después).
3. "Arquitectura", "Estructura" y "Código principal" (orientadas a quien mantiene el código) están entre la instalación y el uso (orientados al usuario).
4. Los atajos tmux y la tabla de comandos repiten información de install/uninstall.

**Inconsistencias concretas:**
- L13, L7, L194, L957: requisito "Fedora en WSL2", que contradice el objetivo "cualquier Fedora".
- L22: "Se descomprime el ZIP…", pero no existe ningún ZIP; la release es `.sh`.
- L31: `--with-clients` incluye pgcli y mycli, pero `install.sh --help` (L42) no los menciona y `axiz doctor` no los verifica.
- L39: `--minimal` "instala las herramientas esenciales", mientras que `--help` dice "solo base, Fastfetch, tmux y btop", y además en modo mínimo `--with-clients` no funciona porque `uv` no se instala.
- L209-232: la tabla de configuración omite `config/axiz/settings.toml`, que es el archivo base del que `user.toml` hace override.
- L415: "Desde la raíz de AXiZ, se ejecuta" `(cd "$project" && axiz worktree)`. La primera parte sobra y confunde.
- L1022: dice que el CI valida en un contenedor Fedora, pero hoy ese job falla (hallazgo 1).
- La versión `1.3.0` está escrita a mano en 3 sitios (L7, L49-50, L914), con riesgo de quedar desactualizada.

**Estilo:** el texto usa voz pasiva impersonal de forma sistemática (117 frases que empiezan con "Se …"). Es correcto, pero cansa en 1040 líneas. Los tutoriales por stack (Java, FastAPI, Angular, SAM, dbt…, unas 140 líneas) y las pruebas HTTP de servidores de modelos documentan herramientas de terceros, no AXiZ.

**Estructura propuesta** (README ≤ 400 líneas, más `docs/`):
```
README.md
  1. Qué es (3 líneas + captura)          5. Workspaces (1 párrafo + tabla c/u)
  2. Requisitos (Fedora nativo / WSL)     6. Configuración (tabla de archivos)
  3. Instalación + verificación           7. Actualizar / desinstalar
  4. Uso diario (Home, atajos, tmux)      8. Solución de problemas · Licencia
docs/
  workspaces.md      (Kubernetes, Cloud, DB, IA… en detalle)
  tutoriales.md      (Java, Python, Angular, SAM…)
  windows-wsl.md     (perfil, fuente, limitaciones WSL)
  desarrollo.md      (arquitectura, tests, CI, release)
```

---

## 7. Plan de acción priorizado

| Prioridad | Acción | Esfuerzo |
|---|---|---|
| P0 | Versionar `config/versions.env` (renombrarlo y añadir la excepción en `.gitignore`) | 5 min |
| P0 | `is_fedora` (ID/ID_LIKE) + `is_wsl` opcional en `install.sh` y `uninstall.sh` | 30 min |
| P0 | tmux 3.5a: `'=' + name + ':'` en `bin/axiz:333-335` | 5 min |
| P1 | Integración Windows solo si `is_wsl`; LEEME y resumen condicionales | 1 h |
| P1 | Textos genéricos (§4-A) y un solo nombre de proyecto | 1–2 h |
| P1 | CI en Fedora (matriz 42/latest) con Bats, tmux smoke y test de `verify_environment` | 1 h |
| P1 | Política de paquetes no-DNF y `doctor` separado en "gestionado" y "externo" | 1–2 h |
| P2 | `ruff format` + `ruff check` en el CI; partir `bin/axiz` en módulos; eliminar duplicados (temas, patrón prod) | 0,5–1 día |
| P2 | Una sola llamada Python al iniciar Zsh | 1 h |
| P2 | Reestructurar el README según §6 | 0,5 día |

---

## 8. Estado tras las correcciones (2026-12-06)

Todas las acciones del plan (§7) quedaron aplicadas en el árbol de trabajo (sin commit).

| # | Hallazgo | Estado | Cómo se resolvió |
|---|---|---|---|
| 1 | `versions.env` fuera de Git | ✅ | Renombrado a `config/versions.sh` (ningún `*.env` global lo ignora). |
| 2 | Solo Fedora WSL oficial | ✅ | `is_fedora` (ID o ID_LIKE, excluye la familia RHEL) e `is_wsl` opcional en `scripts/common.sh`; Atomic se rechaza sugiriendo toolbox o distrobox. Probado en 8 variantes. |
| 3 | tmux 3.5a | ✅ | Destino `=sesión:` en `lib/workspace.py`; el smoke real con tmux 3.5a pasa. |
| 4 | Paquetes inexistentes | ✅ | La lista DNF solo contiene paquetes de Fedora; stern, websocat, hurl, k6, watchexec y tflint pasan a ser "externos" en `axiz doctor`. El CI verifica la lista en cada versión de Fedora. |
| 5 | Referencias a WSL | ✅ | Textos genéricos; la integración con Windows solo corre si `is_wsl`; todo lo de Windows está en `docs/windows-wsl.md`. |
| 6 | Estilo Python | ✅ | `ruff format` y `ruff check` limpios (`pyproject.toml`); `bin/axiz` dividido en `lib/home.py` y `lib/workspace.py`; inspectores importados de forma diferida; duplicados eliminados (temas, patrón de producción, exclusiones de la release). |
| 7 | Cinco nombres | ✅ | `axiz-dev-terminal` en todas partes, con migración de preferencias y del bloque de `.zshrc`, y rollback de instalaciones antiguas. Se conservan solo la carpeta `FedoraWslDev` y el GUID del perfil de Windows Terminal, porque cambiarlos duplicaría el perfil. |
| 8 | README | ✅ | 276 líneas en orden lineal y detalle en `docs/` (workspaces, tutoriales, windows-wsl, desarrollo). |
| — | Bash | ✅ | Estado compartido declarado en `install.sh` (`AX_*`), indentación uniforme, `.editorconfig` y `shfmt -d`; ShellCheck limpio incluso en nivel `style`; heredocs Python movidos a `windows_bridge.py`; `--with-cloud` eliminado. |
| — | Zsh | ✅ | Una sola llamada a la CLI al iniciar (`axiz _flags`); los plugins ausentes ya no generan errores. |
| — | CI | ✅ | Matriz `fedora:42` y `fedora:latest` como usuario normal, con Bats, ruff, shfmt, smoke de tmux y verificación de paquetes; acciones fijadas por SHA. |

**Pendiente (requiere red o decisión):**
- Una instalación end-to-end real en contenedores Fedora: no fue posible por la red lenta hacia los mirrors de Fedora durante la revisión. El CI la cubre parcialmente.
- Subir `VERSION` (los cambios de rutas y opciones justifican 1.4.0 o 2.0.0) al publicar la próxima release.

## 9. Colaboración entre agentes y suscripciones (2026-12-06)

Mejoras derivadas del análisis externo. Por decisión del usuario, no se crea un `AGENTS.md` global: Codex y Claude descubren sus skills sin esa regla.

| Mejora | Estado | Implementación |
|---|---|---|
| Sesión de cada agente | ✅ | `axiz doctor` → sección "Agentes" con `claude auth status` y `codex login status`; `agy usage` para Antigravity (cuota de la cuenta, sin inferencia). Nunca lee archivos de credenciales. |
| Evitar facturación por API | ✅ | `agents.<agente>.api_env` en `developer.json`: `doctor` avisa, `axiz agent` advierte y `axiz consult` retira esas variables (`consult.subscription_only`). |
| Timeout de consultas | ✅ | `consult.timeout` (300 s por defecto). |
| Diagnóstico de errores | ✅ | Pistas para sin sesión, límite de uso y conectividad. |
| Contexto seleccionado | ➖ | No en AXiZ: ya lo cubre la skill personal `ask-models --file`. |
| Validación real de las tres cuentas | ✅ | `axiz consult claude` y `axiz consult agy` respondieron `OK` (4 s y 14 s); `codex exec` en sandbox de solo lectura respondió `OK` (8 s). |

En las skills personales, `validar-con-claude` ya no admite `ANTHROPIC_API_KEY`: su script retira esas variables. En `ask-models` (fuente del motor compartido con `audit-code`), la misma corrección debe aplicarse en `_engine/providers.py` y propagarse con `sync_engine.py`, para no desincronizar `engine-manifest.json`.
