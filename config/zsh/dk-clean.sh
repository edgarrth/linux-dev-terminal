#!/usr/bin/env bash
# Limpieza de Docker y del sistema (alias dk:wipe, dk:clean y dk:deep de commands.zsh).
# Uso: dk-clean.sh wipe|system|deep
#   wipe    Docker: contenedores, imágenes, redes, volúmenes, caché y Minikube.
#   system  Sistema y usuario: cachés, temporales, journals y versiones viejas.
#   deep    Ambas, con log en ~/.local/state/dk-deep.
# DK_DRY_RUN=1 simula sin borrar nada. Cada función documenta sus variables DK_*.

_dk_is_wsl() {
  [[ -n ${WSL_DISTRO_NAME:-} ]] || grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null
}

# Ejecuta un paso de limpieza, muestra si terminó bien o con error y cuánto
# espacio liberó. No detiene la limpieza: registra el resultado en los arreglos
# DK_STEPS_OK, DK_STEPS_FAILED y DK_STEPS_SKIPPED que declara quien la llama.
#
# Uso:
#   dk_step "Descripción" comando [argumentos...]
#   dk_step -s "motivo" "Descripción"      # registra el paso como omitido
#
# Con DK_DRY_RUN=1 los comandos externos solo se muestran. Las funciones de
# shell sí se ejecutan, porque se encargan ellas mismas de la simulación.
dk_step() {
  local skip_reason=""

  if [[ "${1:-}" == "-s" ]]; then
    skip_reason="${2:-}"
    shift 2
  fi

  local description="${1:?dk_step: falta la descripción}"
  shift

  local rc=0 used_before used_after freed freed_text=""

  printf '\n▶ %s\n' "$description"

  if [[ -n "$skip_reason" ]]; then
    printf '  ↷ Omitido: %s\n' "$skip_reason"
    DK_STEPS_SKIPPED+=("${description}: ${skip_reason}")
    return 0
  fi

  if [[ "${DK_DRY_RUN:-0}" == "1" ]] && ! declare -F "${1:-}" >/dev/null; then
    printf '  [simulación] %s\n' "$*"
    DK_STEPS_OK+=("$description")
    return 0
  fi

  used_before="$(df --output=used -B1 / 2>/dev/null | tail -n 1)"
  "$@"
  rc=$?
  used_after="$(df --output=used -B1 / 2>/dev/null | tail -n 1)"

  freed=$((${used_before:-0} - ${used_after:-0}))
  if ((freed > 1048576)); then
    freed_text=" · liberado $(numfmt --to=iec --suffix=B "$freed")"
  fi

  if ((rc == 0)); then
    printf '  ✔ OK%s\n' "$freed_text"
    DK_STEPS_OK+=("$description")
  else
    printf '  ✘ ERROR (código %d)%s\n' "$rc" "$freed_text" >&2
    DK_STEPS_FAILED+=("${description} (código ${rc})")
  fi

  return "$rc"
}

# Muestra el resumen de los pasos registrados por dk_step.
# Devuelve 1 si algún paso terminó con error.
#
# Uso: dk_report "Título"
dk_report() {
  local title="${1:-Resumen}"

  printf '\n========================================\n'
  printf '%s\n' "$title"
  printf '========================================\n'
  printf 'Pasos correctos: %d\n' "${#DK_STEPS_OK[@]}"

  if ((${#DK_STEPS_SKIPPED[@]} > 0)); then
    printf 'Pasos omitidos: %d\n' "${#DK_STEPS_SKIPPED[@]}"
    printf '  ↷ %s\n' "${DK_STEPS_SKIPPED[@]}"
  fi

  if ((${#DK_STEPS_FAILED[@]} > 0)); then
    printf 'Pasos con error: %d\n' "${#DK_STEPS_FAILED[@]}" >&2
    printf '  ✘ %s\n' "${DK_STEPS_FAILED[@]}" >&2
    return 1
  fi

  printf 'Sin errores.\n'
}

# Elimina rutas aunque tengan archivos de solo lectura (por ejemplo la caché
# de módulos de Go). Muestra cada ruta y su tamaño salvo con -q.
# Con DK_DRY_RUN=1 solo muestra lo que eliminaría.
#
# Uso: dk_force_rm [-q] ruta...
dk_force_rm() {
  local quiet=0 path size rc=0

  if [[ "${1:-}" == "-q" ]]; then
    quiet=1
    shift
  fi

  for path in "$@"; do
    [[ -e "$path" || -L "$path" ]] || continue

    if ((quiet == 0)); then
      size="$(du -sh -- "$path" 2>/dev/null | cut -f1)"

      if [[ "${DK_DRY_RUN:-0}" == "1" ]]; then
        printf '  [simulación] eliminaría %s (%s)\n' "$path" "${size:-?}"
      else
        printf '  - %s (%s)\n' "$path" "${size:-?}"
      fi
    fi

    [[ "${DK_DRY_RUN:-0}" == "1" ]] && continue

    if rm -rf -- "$path" 2>/dev/null; then
      continue
    fi

    # Archivos de solo lectura propios (por ejemplo la caché de módulos de Go).
    # No se cambian permisos a través de enlaces simbólicos.
    [[ -L "$path" ]] || chmod -R u+w -- "$path" 2>/dev/null

    if rm -rf -- "$path" 2>/dev/null; then
      continue
    fi

    # Archivos de root creados por contenedores Docker en volúmenes montados.
    # Solo si sudo ya está validado, para no pedir la clave a mitad de un paso.
    case "$path" in
      / | "$HOME" | "$HOME"/ | /tmp | /var/tmp)
        echo "  Ruta protegida, no se elimina con sudo: $path" >&2
        rc=1
        ;;
      *)
        if sudo -n true 2>/dev/null; then
          sudo rm -rf -- "$path" || rc=1
        else
          echo "  Sin permisos para eliminar $path (tiene archivos de root; ejecuta con sudo validado)." >&2
          rc=1
        fi
        ;;
    esac
  done

  return "$rc"
}

dk_local_daemon() {
  local context

  if [[ -n ${MINIKUBE_ACTIVE_DOCKERD:-} ]]; then
    printf 'La terminal apunta a Minikube. Ejecuta mk:dk:off y verifica el contexto de Docker.\n' >&2
    return 2
  fi

  case "${DOCKER_HOST:-}" in
    '' | unix:///var/run/docker.sock | unix:///run/docker.sock) ;;
    *)
      printf 'La limpieza requiere el socket local del sistema. Revisa DOCKER_HOST.\n' >&2
      return 2
      ;;
  esac

  context="$(docker context show)" || return
  if [[ $context != default ]]; then
    printf 'La limpieza requiere el contexto default de Docker. Contexto detectado: %s\n' "$context" >&2
    return 2
  fi
}

# Elimina todo lo de Docker: contenedores, imágenes, redes, volúmenes, caché
# de construcción (BuildKit) y clústeres de Minikube. Si el daemon está
# detenido lo inicia y al terminar lo vuelve a detener. Cada paso muestra su
# resultado; un error no detiene los pasos siguientes.
#
# Variables:
#   DK_WIPE_FORCE=1              No pide confirmación.
#   DK_DRY_RUN=1                 Solo muestra lo que haría.
#   DK_KEEP_VOLUMES=a,b          Volúmenes que se conservan.
#   DK_DOCKER_START_TIMEOUT=30   Segundos de espera al iniciar Docker.
dk_wipe() (
  set -uo pipefail

  local -a DK_STEPS_OK=() DK_STEPS_FAILED=() DK_STEPS_SKIPPED=()
  local -a protected_volumes=()
  local -A keep_volume=()

  local force="${DK_WIPE_FORCE:-0}"
  local dry_run="${DK_DRY_RUN:-0}"
  local start_timeout="${DK_DOCKER_START_TIMEOUT:-30}"
  local started_docker=0
  local protected answer operating_system local_os

  if [[ $dry_run != 0 && $dry_run != 1 ]]; then
    printf 'DK_DRY_RUN debe ser 0 o 1.\n' >&2
    return 2
  fi
  if [[ ! $start_timeout =~ ^[0-9]{1,4}$ ]]; then
    printf 'DK_DOCKER_START_TIMEOUT debe ser un entero de 0 a 9999 segundos.\n' >&2
    return 2
  fi
  start_timeout=$((10#$start_timeout))

  _dk_docker_ready() {
    timeout 5s docker info >/dev/null 2>&1
  }

  _dk_start_docker() {
    local started_at

    if _dk_docker_ready; then
      echo "  Docker ya estaba en ejecución."
      return 0
    fi

    if [[ "$dry_run" == "1" ]]; then
      echo "  [simulación] Docker está detenido; se iniciaría con: sudo systemctl start docker"
      return 1
    fi

    if ! command -v systemctl >/dev/null 2>&1; then
      echo "  Docker no responde y systemctl no está disponible." >&2
      return 1
    fi

    echo "  Docker está detenido; iniciándolo..."
    sudo systemctl start docker || return
    started_docker=1
    started_at=$SECONDS

    until _dk_docker_ready; do
      if ((SECONDS - started_at >= start_timeout)); then
        echo "  Docker no respondió tras ${start_timeout}s. Último error:" >&2
        timeout 5s docker info 2>&1 | tail -n 5 | sed 's/^/    /' >&2
        echo "  Revisa: sudo systemctl status docker  /  journalctl -u docker -n 50" >&2
        return 1
      fi

      sleep 1
    done

    echo "  Docker listo en $((SECONDS - started_at)) s."
  }

  _dk_remove_containers() {
    local list
    local -a ids=()

    list="$(docker ps -aq)" || return

    if [[ -z "$list" ]]; then
      echo "  No hay contenedores."
      return 0
    fi

    if [[ "$dry_run" == "1" ]]; then
      docker ps -a --format '[simulación] eliminaría {{.Names}} ({{.Image}}, {{.Status}})' | sed 's/^/  /'
      return 0
    fi

    mapfile -t ids <<<"$list"
    docker rm -f "${ids[@]}"
  }

  _dk_remove_volumes() {
    local list volume
    local -a to_remove=()

    list="$(docker volume ls -q)" || return

    if [[ -z "$list" ]]; then
      echo "  No hay volúmenes."
      return 0
    fi

    while IFS= read -r volume; do
      if [[ -n "${keep_volume[$volume]+exists}" ]]; then
        echo "  Conservando volumen: $volume"
      else
        to_remove+=("$volume")
      fi
    done <<<"$list"

    if ((${#to_remove[@]} == 0)); then
      echo "  No hay volúmenes para eliminar."
      return 0
    fi

    if [[ "$dry_run" == "1" ]]; then
      printf '  [simulación] eliminaría el volumen %s\n' "${to_remove[@]}"
      return 0
    fi

    docker volume rm -f "${to_remove[@]}"
  }

  if ! command -v docker >/dev/null 2>&1; then
    echo "Docker no está instalado; no hay nada que limpiar."
    return 0
  fi

  dk_local_daemon || return
  # Fija el daemon tras validar el estado de la terminal.
  unset DOCKER_CONTEXT DOCKER_TLS DOCKER_TLS_VERIFY DOCKER_CERT_PATH
  export DOCKER_HOST=unix:///var/run/docker.sock
  printf 'Destino Docker: %s (daemon local)\n' "$DOCKER_HOST"

  if [[ -n "${DK_KEEP_VOLUMES:-}" ]]; then
    IFS=',' read -r -a protected_volumes <<<"$DK_KEEP_VOLUMES"

    for protected in "${protected_volumes[@]}"; do
      protected="${protected#"${protected%%[![:space:]]*}"}"
      protected="${protected%"${protected##*[![:space:]]}"}"
      [[ -n "$protected" ]] && keep_volume["$protected"]=1
    done
  fi

  if [[ "$force" != "1" && "$dry_run" != "1" ]]; then
    echo "ADVERTENCIA: se eliminarán todos los contenedores, imágenes, redes,"
    echo "cachés de construcción, volúmenes no protegidos y clústeres de Minikube."

    if ((${#keep_volume[@]} > 0)); then
      echo "Volúmenes que se conservan: ${!keep_volume[*]}"
    fi

    if [[ ! -t 0 ]]; then
      echo "Ejecución no interactiva: usa DK_WIPE_FORCE=1 para confirmar." >&2
      return 2
    fi

    read -r -p "Escribe WIPE para continuar: " answer

    if [[ "$answer" != "WIPE" ]]; then
      echo "Operación cancelada."
      return 0
    fi
  fi

  echo
  echo "========================================"
  echo "Limpieza de Docker"
  echo "========================================"
  [[ "$dry_run" == "1" ]] && echo "MODO SIMULACIÓN: no se borrará nada."

  if [[ "$dry_run" == "1" ]] && ! systemctl is-active --quiet docker.service; then
    printf '  [simulación] Docker está detenido o su estado no se pudo consultar. No se abrió el socket.\n'
    printf '  [simulación] Se revisarían contenedores, imágenes, redes, volúmenes, caché y Minikube.\n'
    return 0
  fi

  if ! dk_step "Verificar o iniciar el daemon de Docker" _dk_start_docker; then
    if ((started_docker == 1)); then
      dk_step "Detener Docker (lo inició esta limpieza)" \
        sudo systemctl stop docker.socket docker.service
    fi
    dk_report "Resumen de Docker"
    return 1
  fi

  local_os="$(. /etc/os-release && printf '%s' "${PRETTY_NAME:-}")"
  if ! operating_system="$(timeout 5s docker info --format '{{.OperatingSystem}}')" ||
    [[ -z $local_os || $operating_system != "$local_os"* ]]; then
    printf 'Motor Docker inesperado en %s: %s.\n' "$DOCKER_HOST" "${operating_system:-sin identificar}" >&2
    if ((started_docker == 1)); then
      dk_step "Detener Docker (lo inició esta limpieza)" \
        sudo systemctl stop docker.socket docker.service
    fi
    return 2
  fi
  printf 'Motor Docker verificado: %s\n' "$operating_system"

  echo
  echo "Uso de Docker antes de la limpieza:"
  docker system df

  if command -v minikube >/dev/null 2>&1; then
    dk_step "Eliminar clústeres de Minikube" minikube delete --all
  else
    dk_step -s "minikube no está instalado" "Eliminar clústeres de Minikube"
  fi

  dk_step "Eliminar contenedores" _dk_remove_containers
  dk_step "Eliminar imágenes, redes y caché sin uso" docker system prune --all --force
  dk_step "Eliminar volúmenes" _dk_remove_volumes
  dk_step "Eliminar la caché del builder local" docker builder prune --builder default --all --force

  echo
  echo "Uso de Docker después de la limpieza:"
  docker system df

  if ((started_docker == 1)); then
    dk_step "Detener Docker (lo inició esta limpieza)" \
      sudo systemctl stop docker.socket docker.service
  fi

  dk_report "Resumen de Docker"
)

# Limpieza del sistema: cachés del sistema y del usuario, temporales y versiones
# viejas de herramientas. En WSL verifica además la configuración para exportar la distro.
# Cada paso muestra su resultado; un error no detiene los pasos siguientes.
#
# No toca: environments de conda, ~/.m2 (salvo DK_CLEAN_DEV_CACHES=1), nvm,
# paquetes instalados ni las conversaciones, skills y configuración de Claude
# Code o Codex.
#
# Variables (valor por defecto):
#   DK_DRY_RUN=0                 1 = solo muestra lo que haría.
#   DK_JOURNAL_LIMIT=100M        Tamaño máximo de los journals.
#   DK_CLEAN_TMP=1               Limpia los temporales del usuario en /tmp y /var/tmp.
#   DK_TMP_MIN_AGE=60            Minutos sin uso para borrar un temporal o una salida de build.
#   DK_CLEAN_USER_CACHE=1        Vacía ~/.cache, salvo DK_CACHE_KEEP.
#   DK_CACHE_KEEP=odc-data       Entradas de ~/.cache que se conservan (separadas por coma).
#   DK_CLEAN_OLD_VERSIONS=1      Borra versiones viejas de Claude Code, Codex y binarios *.old.
#   DK_CLEAN_CODEX_CACHE=1       Borra cachés, temporales y logs de Codex si no está en ejecución.
#   DK_CLEAN_BUILD_OUTPUTS=0     1 = borra salidas de build ignoradas por Git en DK_BUILD_ROOTS.
#   DK_BUILD_ROOTS=~/Workspace   Carpetas donde se buscan las salidas de build (separadas por coma).
#   DK_CLEAN_DEV_CACHES=0        1 = borra también ~/.m2 (repository y build-cache), Gradle y módulos de Go.
#   DK_FSTRIM=1                  Ejecuta fstrim al final.
#   DK_SHOW_USAGE=1              Muestra los directorios más grandes al final.
dk_system_clean() (
  set -uo pipefail

  local -a DK_STEPS_OK=() DK_STEPS_FAILED=() DK_STEPS_SKIPPED=()

  local dry_run="${DK_DRY_RUN:-0}"
  local journal_limit="${DK_JOURNAL_LIMIT:-100M}"
  local clean_tmp="${DK_CLEAN_TMP:-1}"
  local tmp_min_age="${DK_TMP_MIN_AGE:-60}"
  local clean_user_cache="${DK_CLEAN_USER_CACHE:-1}"
  local cache_keep="${DK_CACHE_KEEP-odc-data}"
  local clean_old_versions="${DK_CLEAN_OLD_VERSIONS:-1}"
  local clean_codex_cache="${DK_CLEAN_CODEX_CACHE:-1}"
  local clean_build_outputs="${DK_CLEAN_BUILD_OUTPUTS:-0}"
  local build_roots="${DK_BUILD_ROOTS-$HOME/Workspace}"
  local clean_dev_caches="${DK_CLEAN_DEV_CACHES:-0}"
  local run_fstrim="${DK_FSTRIM:-1}"
  local show_usage="${DK_SHOW_USAGE:-1}"

  if [[ $dry_run != 0 && $dry_run != 1 ]]; then
    printf 'DK_DRY_RUN debe ser 0 o 1.\n' >&2
    return 2
  fi

  local uid sudo_ok=0 conda_bin used_start used_end freed rc=0
  uid="$(id -u)"

  # --- Utilidades -----------------------------------------------------------

  _dk_section() {
    printf '\n----------------------------------------\n%s\n----------------------------------------\n' "$1"
  }

  _dk_sudo_step() {
    if ((sudo_ok == 1)); then
      dk_step "$@"
    else
      dk_step -s "sin permisos sudo" "$1"
    fi
  }

  # Un temporal se conserva si algo dentro cambió hace poco o si contiene
  # sockets (tmux, ssh-agent, etc.).
  _dk_in_use() {
    [[ -n "$(find "$1" \( -mmin "-${tmp_min_age}" -o -type s \) -print -quit 2>/dev/null)" ]]
  }

  _dk_size_kb() {
    du -sk -- "$1" 2>/dev/null | cut -f1
  }

  # --- Sistema --------------------------------------------------------------

  _dk_clean_coredumps() {
    local dir=/var/lib/systemd/coredump

    if [[ "$dry_run" == "1" ]]; then
      find "$dir" -type f -printf '  [simulación] eliminaría %p\n' 2>/dev/null
      return 0
    fi

    sudo test -d "$dir" || {
      echo "  No hay volcados."
      return 0
    }
    sudo find "$dir" -type f -print -delete | sed 's/^/  - /'
  }

  _dk_clean_rotated_logs() {
    # Sin -prune: find no lo permite junto con -delete. Los journals se
    # excluyen por ruta y los gestiona journalctl.
    local -a filter=(
      /var/log -xdev -type f
      ! -path '/var/log/journal/*'
      -regextype posix-extended
      -regex '.*(\.gz|\.xz|\.old|\.[0-9]+|-[0-9]{8})$'
    )

    if [[ "$dry_run" == "1" ]]; then
      # Sin sudo algunas carpetas no se pueden leer; en simulación no es error.
      find "${filter[@]}" -printf '  [simulación] eliminaría %p\n' 2>/dev/null
      return 0
    fi

    sudo find "${filter[@]}" -print -delete | sed 's/^/  - /'
  }

  # --- Usuario --------------------------------------------------------------

  _dk_clean_tmp() {
    local dir entry kb pid
    local claude_tmp="/tmp/claude-${uid}"
    local -i removed=0 kept=0 failed=0 total_kb=0 stale_sockets=0

    _dk_tmp_entry() {
      if _dk_in_use "$1"; then
        ((kept += 1))
        return 0
      fi

      kb="$(_dk_size_kb "$1")"
      ((total_kb += ${kb:-0}))

      if dk_force_rm -q "$1"; then
        ((removed += 1))
      else
        ((failed += 1))
      fi
    }

    # Entradas propias y, con sudo, también las de root (las crean contenedores
    # Docker con volúmenes montados). Nunca las del sistema: systemd-private-*,
    # sockets X11/ICE ni snap.
    local -a owner=(-user "$uid")
    ((sudo_ok == 1)) && owner=(\( -user "$uid" -o -user 0 \))

    for dir in /tmp /var/tmp; do
      [[ -d "$dir" ]] || continue

      while IFS= read -r -d '' entry; do
        [[ "$entry" == "$claude_tmp" ]] && continue
        _dk_tmp_entry "$entry"
      done < <(find "$dir" -mindepth 1 -maxdepth 1 "${owner[@]}" ! -type s \
        ! -name 'systemd-private-*' ! -name '.*-unix' ! -name 'snap-private-tmp' \
        -print0 2>/dev/null)
    done

    # Sockets de attach de JVM ya terminadas (/tmp/.java_pid<PID>). El recorrido
    # anterior excluye los sockets para no tocar tmux ni ssh-agent; estos se
    # acumulan con cada ejecución de pruebas. Se conserva si el PID sigue vivo.
    while IFS= read -r -d '' entry; do
      pid="${entry##*/.java_pid}"
      [[ "$pid" =~ ^[0-9]+$ && ! -d "/proc/$pid" ]] || continue

      if [[ "$dry_run" == "1" ]] || rm -f -- "$entry" 2>/dev/null; then
        ((stale_sockets += 1))
      else
        ((failed += 1))
      fi
    done < <(find /tmp -mindepth 1 -maxdepth 1 -user "$uid" -type s -name '.java_pid*' -print0 2>/dev/null)

    # Scratchpads de Claude Code: solo sesiones sin uso reciente.
    if [[ -d "$claude_tmp" ]]; then
      while IFS= read -r -d '' entry; do
        _dk_tmp_entry "$entry"
      done < <(find "$claude_tmp" -mindepth 2 -maxdepth 2 -print0 2>/dev/null)

      [[ "$dry_run" == "1" ]] ||
        find "$claude_tmp" -mindepth 1 -maxdepth 1 -type d -empty -delete 2>/dev/null
    fi

    printf '  %s: %d · sockets de JVM terminadas: %d · conservados por uso reciente: %d · con error: %d · tamaño: %s\n' \
      "$([[ "$dry_run" == "1" ]] && echo "Se eliminarían" || echo "Eliminados")" \
      "$removed" "$stale_sockets" "$kept" "$failed" "$(numfmt --to=iec --suffix=B $((total_kb * 1024)))"

    ((failed == 0))
  }

  _dk_clean_user_cache() {
    local cache_dir="${XDG_CACHE_HOME:-$HOME/.cache}"
    local keep=",${cache_keep},"
    local entry name rc=0

    if [[ ! -d "$cache_dir" ]]; then
      echo "  No existe $cache_dir."
      return 0
    fi

    shopt -s nullglob dotglob

    for entry in "$cache_dir"/*; do
      name="${entry##*/}"

      if [[ "$keep" == *",${name},"* ]]; then
        echo "  Se conserva: $entry"
        continue
      fi

      dk_force_rm "$entry" || rc=1
    done

    shopt -u nullglob dotglob
    return "$rc"
  }

  _dk_clean_tool_caches() {
    dk_force_rm \
      "$HOME/.npm/_cacache" \
      "$HOME/.npm/_npx" \
      "$HOME/.npm/_logs" \
      "${NVM_DIR:-$HOME/.nvm}/.cache" \
      "$HOME/.local/share/Trash"
  }

  # Borra todo lo que hay en "dir" salvo la versión más nueva y "protect".
  _dk_prune_versions() {
    local dir="$1" label="$2" protect="${3:-}"
    local latest entry rc=0

    if [[ ! -d "$dir" ]]; then
      echo "  ${label}: no está instalado."
      return 0
    fi

    latest="$(find "$dir" -mindepth 1 -maxdepth 1 -printf '%f\n' | sort -V | tail -n 1)"

    while IFS= read -r -d '' entry; do
      if [[ "${entry##*/}" == "$latest" || "$entry" == "$protect" ]]; then
        echo "  ${label}: se conserva ${entry##*/}"
        continue
      fi

      dk_force_rm "$entry" || rc=1
    done < <(find "$dir" -mindepth 1 -maxdepth 1 -print0)

    return "$rc"
  }

  _dk_clean_old_versions() {
    local rc=0
    local -a old_bins=()

    _dk_prune_versions "$HOME/.local/share/claude/versions" "Claude Code" \
      "$(readlink -f "$HOME/.local/bin/claude" 2>/dev/null)" || rc=1

    _dk_prune_versions "$HOME/.codex/packages/app-server-daemon/releases" \
      "Codex app-server" || rc=1

    shopt -s nullglob
    old_bins=("$HOME"/.local/bin/*.old)
    shopt -u nullglob

    if ((${#old_bins[@]} > 0)); then
      dk_force_rm "${old_bins[@]}" || rc=1
    fi

    return "$rc"
  }

  # Codex usa su caché y sus logs mientras está abierto.
  _dk_codex_running() {
    pgrep -u "$uid" -x codex >/dev/null 2>&1 ||
      pgrep -u "$uid" -f '/codex(\.js)?( |$)|app-server-daemon' >/dev/null 2>&1
  }

  # Cachés, temporales y logs de Codex. Se conservan las conversaciones
  # (sessions, thread_history, history.jsonl), las skills, las memorias, la
  # configuración y la sesión iniciada.
  _dk_clean_codex_cache() {
    local codex_home="${CODEX_HOME:-$HOME/.codex}"
    local -a targets=()

    if [[ ! -d "$codex_home" ]]; then
      echo "  Codex no está instalado."
      return 0
    fi

    shopt -s nullglob
    targets=(
      "$codex_home/cache"
      "$codex_home/.tmp"
      "$codex_home/tmp"
      "$codex_home/plugins/cache"
      "$codex_home/models_cache.json"
      "$codex_home"/logs_*.sqlite
      "$codex_home"/logs_*.sqlite-wal
      "$codex_home"/logs_*.sqlite-shm
    )
    shopt -u nullglob

    dk_force_rm "${targets[@]}"
  }

  # Salidas de build regenerables en los repositorios Git de DK_BUILD_ROOTS:
  # target/ y .flattened-pom.xml junto a un pom.xml, node_modules/ junto a un
  # package.json, __pycache__ y cachés de pytest, ruff y mypy. Solo se borran si
  # Git las ignora, y se conservan si algo cambió en los últimos DK_TMP_MIN_AGE
  # minutos (un build en curso).
  _dk_clean_build_outputs() {
    local root path parent kb
    local -a roots=()
    local -i removed=0 kept=0 failed=0 total_kb=0

    IFS=',' read -r -a roots <<<"$build_roots"

    for root in "${roots[@]}"; do
      if [[ ! -d "$root" ]]; then
        echo "  No existe $root."
        continue
      fi

      while IFS= read -r -d '' path; do
        parent="${path%/*}"

        case "${path##*/}" in
          target | .flattened-pom.xml) [[ -f "$parent/pom.xml" ]] || continue ;;
          node_modules) [[ -f "$parent/package.json" ]] || continue ;;
        esac

        git -C "$parent" check-ignore -q -- "$path" 2>/dev/null || continue

        if _dk_in_use "$path"; then
          ((kept += 1))
          continue
        fi

        kb="$(_dk_size_kb "$path")"
        ((total_kb += ${kb:-0}))

        if dk_force_rm -q "$path"; then
          ((removed += 1))
        else
          ((failed += 1))
        fi
      done < <(find "$root" -name .git -prune -o \
        \( -type d \( -name target -o -name node_modules -o -name __pycache__ \
        -o -name .pytest_cache -o -name .ruff_cache -o -name .mypy_cache \) -prune -print0 \) \
        -o \( -type f -name .flattened-pom.xml -print0 \) 2>/dev/null)
    done

    printf '  %s: %d · conservadas por uso reciente: %d · con error: %d · tamaño: %s\n' \
      "$([[ "$dry_run" == "1" ]] && echo "Se eliminarían" || echo "Eliminadas")" \
      "$removed" "$kept" "$failed" "$(numfmt --to=iec --suffix=B $((total_kb * 1024)))"

    ((failed == 0))
  }

  _dk_clean_dev_caches() {
    local gomodcache=""

    if command -v go >/dev/null 2>&1; then
      gomodcache="$(go env GOMODCACHE 2>/dev/null)"
    fi

    dk_force_rm \
      "$HOME/.m2/repository" \
      "$HOME/.m2/build-cache" \
      "$HOME/.gradle/caches" \
      "$HOME/.gradle/wrapper/dists" \
      ${gomodcache:+"$gomodcache"}
  }

  # --- Exportación ----------------------------------------------------------

  _dk_export_check() {
    local conf=/etc/wsl.conf default_user rc=0

    default_user="$(awk -F= '
      /^[[:space:]]*\[/ { section = $0 }
      section ~ /\[user\]/ && $1 ~ /^[[:space:]]*default[[:space:]]*$/ {
        gsub(/[[:space:]]/, "", $2); print $2
      }' "$conf" 2>/dev/null)"

    if [[ -z "$default_user" ]]; then
      echo "  ✘ $conf no define el usuario por defecto: tras un import entrarías como root." >&2
      echo "    Agrega en $conf:" >&2
      echo "      [user]" >&2
      echo "      default=$(id -un)" >&2
      rc=1
    elif ! id "$default_user" >/dev/null 2>&1; then
      echo "  ✘ El usuario por defecto '$default_user' de $conf no existe." >&2
      rc=1
    else
      echo "  Usuario por defecto tras importar: $default_user"
    fi

    if grep -Eq '^[[:space:]]*systemd[[:space:]]*=[[:space:]]*true' "$conf" 2>/dev/null; then
      echo "  systemd: activado (Docker arrancará con systemd tras importar)."
    else
      echo "  Aviso: systemd no está activado en $conf." >&2
    fi

    return "$rc"
  }

  _dk_next_steps() {
    local distro="${WSL_DISTRO_NAME:-fedoraremix}"
    # shellcheck disable=SC1003  # prefijo literal \\?\ de las rutas de Windows
    local base="" prefix='\\?\'

    if command -v powershell.exe >/dev/null 2>&1; then
      base="$(timeout 20 powershell.exe -NoProfile -Command \
        "(Get-ChildItem HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Lxss | Get-ItemProperty | Where-Object DistributionName -eq '${distro}').BasePath" \
        2>/dev/null | tr -d '\r')"
      base="${base#"$prefix"}"
    fi

    [[ -n "$base" ]] || base='<carpeta-de-la-distro>'

    cat <<EOF

Siguientes pasos en PowerShell (Windows):
  wsl --shutdown

  Exportar (el .tar solo incluye los archivos, no el espacio vacío del VHDX):
    wsl --export ${distro} <destino>\\${distro}.tar

  Importar en otro equipo o carpeta:
    wsl --import ${distro} <carpeta-nueva> <destino>\\${distro}.tar --version 2

  Recuperar en Windows el espacio del VHDX actual (${base}\\ext4.vhdx),
  en PowerShell como administrador:
    wsl --manage ${distro} --set-sparse true
  o con diskpart:
    select vdisk file="${base}\\ext4.vhdx"
    attach vdisk readonly
    compact vdisk
    detach vdisk
EOF
  }

  # --- Ejecución ------------------------------------------------------------

  echo
  echo "========================================"
  echo "Limpieza del sistema"
  echo "========================================"
  [[ "$dry_run" == "1" ]] && echo "MODO SIMULACIÓN: no se borrará nada."
  echo
  df -h /
  used_start="$(df --output=used -B1 / | tail -n 1)"

  if dk_step "Validar permisos sudo" sudo -v; then
    sudo_ok=1
  fi

  _dk_section "Sistema"

  _dk_sudo_step "Limpiar caché de DNF" sudo dnf clean all

  if command -v journalctl >/dev/null 2>&1; then
    _dk_sudo_step "Reducir journals a ${journal_limit}" \
      sudo journalctl --vacuum-size="$journal_limit"
  else
    dk_step -s "journalctl no está disponible" "Reducir journals"
  fi

  if command -v systemd-tmpfiles >/dev/null 2>&1; then
    _dk_sudo_step "Limpiar temporales expirados del sistema" sudo systemd-tmpfiles --clean
  else
    dk_step -s "systemd-tmpfiles no está disponible" "Limpiar temporales expirados del sistema"
  fi

  _dk_sudo_step "Eliminar volcados de memoria (coredumps)" _dk_clean_coredumps
  _dk_sudo_step "Eliminar logs rotados de /var/log" _dk_clean_rotated_logs
  _dk_sudo_step "Eliminar caché de root" sudo rm -rf /root/.cache

  _dk_section "Usuario"

  if [[ "$clean_tmp" == "1" ]]; then
    dk_step "Eliminar temporales del usuario sin uso en ${tmp_min_age} min (/tmp, /var/tmp)" _dk_clean_tmp
  else
    dk_step -s "DK_CLEAN_TMP=0" "Eliminar temporales del usuario"
  fi

  if [[ "$clean_user_cache" == "1" ]]; then
    dk_step "Vaciar ~/.cache (se conserva: ${cache_keep})" _dk_clean_user_cache
  else
    dk_step -s "DK_CLEAN_USER_CACHE=0" "Vaciar ~/.cache"
  fi

  dk_step "Eliminar cachés de npm, nvm y papelera" _dk_clean_tool_caches

  conda_bin="${CONDA_EXE:-$HOME/anaconda3/bin/conda}"
  if [[ -x "$conda_bin" ]]; then
    dk_step "Eliminar paquetes y tarballs sin uso de conda (los environments no se tocan)" \
      "$conda_bin" clean --all --yes
  else
    dk_step -s "conda no está instalado" "Limpiar caché de conda"
  fi

  if [[ "$clean_old_versions" == "1" ]]; then
    dk_step "Eliminar versiones viejas de Claude Code, Codex y binarios *.old" _dk_clean_old_versions
  else
    dk_step -s "DK_CLEAN_OLD_VERSIONS=0" "Eliminar versiones viejas"
  fi

  if [[ "$clean_codex_cache" != "1" ]]; then
    dk_step -s "DK_CLEAN_CODEX_CACHE=0" "Eliminar cachés y logs de Codex"
  elif _dk_codex_running; then
    dk_step -s "Codex está en ejecución" "Eliminar cachés y logs de Codex"
  else
    dk_step "Eliminar cachés, temporales y logs de Codex (se conservan conversaciones y skills)" \
      _dk_clean_codex_cache
  fi

  if [[ "$clean_build_outputs" == "1" ]]; then
    dk_step "Eliminar salidas de build ignoradas por Git (${build_roots})" _dk_clean_build_outputs
  else
    dk_step -s "DK_CLEAN_BUILD_OUTPUTS=0" "Eliminar salidas de build"
  fi

  if [[ "$clean_dev_caches" == "1" ]]; then
    dk_step "Eliminar ~/.m2/repository, build-cache de Maven, cachés de Gradle y módulos de Go" \
      _dk_clean_dev_caches
  else
    dk_step -s "DK_CLEAN_DEV_CACHES=0 (se conservan ~/.m2, Gradle y módulos de Go)" \
      "Eliminar cachés de desarrollo"
  fi

  _dk_section "Final"

  dk_step "Sincronizar escrituras pendientes" sync

  if [[ "$run_fstrim" == "1" ]] && command -v fstrim >/dev/null 2>&1; then
    _dk_sudo_step "Marcar bloques libres (fstrim)" sudo fstrim -av
  else
    dk_step -s "DK_FSTRIM=0 o fstrim no disponible" "Marcar bloques libres (fstrim)"
  fi

  if _dk_is_wsl; then
    dk_step "Verificar configuración para exportar e importar" _dk_export_check
  fi

  echo
  echo "Espacio después de la limpieza:"
  df -h /
  used_end="$(df --output=used -B1 / | tail -n 1)"
  freed=$((used_start - used_end))
  if [[ "$dry_run" != 1 ]] && ((freed > 0)); then
    echo "Liberado por esta limpieza: $(numfmt --to=iec --suffix=B "$freed")"
  fi

  if [[ "$show_usage" == "1" ]]; then
    echo
    echo "Directorios principales con mayor uso:"
    if [[ "$dry_run" != "1" && "$sudo_ok" == "1" ]]; then
      sudo du -xhd1 / 2>/dev/null | sort -h | tail -n 15
    else
      du -xhd1 "$HOME" 2>/dev/null | sort -h | tail -n 15
    fi
  fi

  dk_report "Resumen del sistema" || rc=1

  if _dk_is_wsl; then
    _dk_next_steps
  fi

  return "$rc"
)

# Limpieza completa (en WSL, deja la distro lista para exportarla o compactarla):
#   1. dk_wipe          Docker: contenedores, imágenes, volúmenes, build cache y Minikube.
#   2. dk_system_clean  Sistema, temporales, cachés y versiones viejas de herramientas.
#
# Un destino Docker no válido cancela la limpieza completa. Los demás errores
# se registran y permiten continuar con la fase del sistema. La ejecución real
# pide confirmación, mantiene sudo activo y conserva los 10 logs más recientes.
#
# Acepta las variables de dk_wipe y dk_system_clean. DK_DRY_RUN=1 simula todo.
dk_deep_wipe() (
  set -uo pipefail

  local log_dir="${XDG_STATE_HOME:-$HOME/.local/state}/dk-deep"
  local dry_run="${DK_DRY_RUN:-0}"
  local force="${DK_WIPE_FORCE:-0}"
  local log_file answer keepalive_pid
  log_file=""

  if [[ $dry_run != 0 && $dry_run != 1 ]]; then
    printf 'DK_DRY_RUN debe ser 0 o 1.\n' >&2
    return 2
  fi

  if command -v docker >/dev/null 2>&1; then
    dk_local_daemon || return
  fi

  _dk_deep_main() {
    local used_start used_end freed rc_docker=0 rc_fedora=0

    if [[ -n $log_file ]]; then
      echo "Log: $log_file"
    fi
    used_start="$(df --output=used -B1 / | tail -n 1)"

    DK_WIPE_FORCE=1 dk_wipe
    rc_docker=$?
    if ((rc_docker == 2)); then
      return "$rc_docker"
    fi

    dk_system_clean
    rc_fedora=$?

    used_end="$(df --output=used -B1 / | tail -n 1)"
    freed=$((used_start - used_end))

    echo
    echo "========================================"
    echo "Resultado de dk:deep"
    echo "========================================"

    if ((rc_docker == 0)); then
      echo "  Docker:     ✔ OK"
    else
      echo "  Docker:     ✘ ERROR (código $rc_docker), revisa el resumen de Docker arriba" >&2
    fi

    if ((rc_fedora == 0)); then
      echo "  Sistema:    ✔ OK"
    else
      echo "  Sistema:    ✘ ERROR (código $rc_fedora), revisa el resumen del sistema arriba" >&2
    fi

    if [[ "$dry_run" != 1 ]] && ((freed > 0)); then
      echo "  Espacio liberado en total: $(numfmt --to=iec --suffix=B "$freed")"
    fi

    if [[ -n $log_file ]]; then
      echo "  Log completo: $log_file"
    fi

    ((rc_docker == 0 && rc_fedora == 0))
  }

  cat <<EOF
dk:deep libera todo el espacio posible (en WSL, deja la distro lista para exportar). Se eliminará:
  - Docker: todos los contenedores, imágenes, redes, volúmenes (salvo DK_KEEP_VOLUMES),
    la caché de construcción y los clústeres de Minikube.
  - Sistema: caché de DNF, journals (> ${DK_JOURNAL_LIMIT:-100M}), coredumps, logs rotados, caché de root.
  - Usuario: ~/.cache (salvo ${DK_CACHE_KEEP-odc-data}), cachés de npm y nvm, paquetes sin uso de conda,
    temporales de /tmp y /var/tmp sin uso en ${DK_TMP_MIN_AGE:-60} min y sockets de JVM terminadas,
    versiones viejas de Claude Code y Codex, binarios *.old de ~/.local/bin
    y cachés y logs de Codex.
Se conservan los entornos de Conda, las instalaciones de Node, los paquetes del sistema
y las conversaciones, skills y configuración de Claude Code y Codex.
EOF
  if [[ ${DK_CLEAN_BUILD_OUTPUTS:-0} == 1 ]]; then
    echo "  - Builds: target/, node_modules/, .flattened-pom.xml y cachés de Python ignorados por Git"
    echo "    en ${DK_BUILD_ROOTS-$HOME/Workspace}."
  fi
  if [[ ${DK_CLEAN_DEV_CACHES:-0} == 1 ]]; then
    echo "  - Desarrollo: ~/.m2/repository, build-cache de Maven, cachés de Gradle y módulos de Go."
  fi

  if [[ "$dry_run" == "1" ]]; then
    echo
    echo "MODO SIMULACIÓN: muestra las operaciones previstas."
    _dk_deep_main
    return
  fi

  if [[ "$force" != "1" ]]; then
    if [[ ! -t 0 ]]; then
      echo "Ejecución no interactiva: usa DK_WIPE_FORCE=1 para confirmar." >&2
      return 2
    fi

    echo
    read -r -p "Escribe WIPE para continuar: " answer

    if [[ "$answer" != "WIPE" ]]; then
      echo "Operación cancelada."
      return 0
    fi
  fi

  if ! sudo -v; then
    echo "Error: no se obtuvieron permisos sudo." >&2
    return 1
  fi

  mkdir -p "$log_dir" || return
  log_file="$(mktemp --suffix=.log "$log_dir/$(date +%Y%m%d-%H%M%S)-XXXXXX")" || return

  # Renueva sudo mientras dura la limpieza para no pedir la clave a mitad.
  (while sleep 50; do sudo -n true 2>/dev/null || exit; done) </dev/null >/dev/null 2>&1 &
  keepalive_pid=$!
  # shellcheck disable=SC2064
  trap "kill $keepalive_pid 2>/dev/null" EXIT

  local -a result
  _dk_deep_main 2>&1 | tee -a "$log_file"
  result=("${PIPESTATUS[@]}")
  if ((result[1] != 0)); then
    printf 'No se pudo completar el log en %s.\n' "$log_file" >&2
    return 1
  fi

  find "$log_dir" -maxdepth 1 -type f -name '*.log' -printf '%T@ %p\0' |
    sort -zrn | tail -z -n +11 | cut -z -d ' ' -f2- | xargs -0 -r rm -f -- || return

  return "${result[0]}"
)

case "${1:-}" in
  wipe) dk_wipe ;;
  system) dk_system_clean ;;
  deep) dk_deep_wipe ;;
  *)
    printf 'Uso: %s wipe|system|deep\n' "${0##*/}" >&2
    exit 2
    ;;
esac
