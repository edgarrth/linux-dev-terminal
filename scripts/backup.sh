# shellcheck shell=bash
# Directorio de respaldo de esta instalación (por usuario). Cargar el módulo no modifica nada.
prepare_backup() {
  umask 077
  mkdir -p -- "$AX_STATE/backups" "$HOME/.local/bin"
  AX_BACKUP=$(mktemp -d "$AX_STATE/backups/$(date +%Y%m%d-%H%M%S)-XXXXXX")
  AX_TEMP=$(mktemp -d)
  AX_PREVIOUS_SHELL=$(getent passwd "$AX_USER" | cut -d: -f7)
  printf '%s\n' "$AX_PREVIOUS_SHELL" >"$AX_BACKUP/shell.before"
  printf '%s\n' "$AX_USER" >"$AX_BACKUP/user.txt"
  printf '%s\n' "$AX_VERSION" >"$AX_BACKUP/repo-version"
  date +%s%N >"$AX_BACKUP/created-ns"
}
