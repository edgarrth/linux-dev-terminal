# shellcheck shell=bash
# Backups scoped to the current user; no files are modified by sourcing this module.
prepare_backup() {
  umask 077
  mkdir -p -- "$FT_STATE/backups" "$HOME/.local/bin"
  FT_BACKUP=$(mktemp -d "$FT_STATE/backups/$(date +%Y%m%d-%H%M%S)-XXXXXX")
  FT_TEMP=$(mktemp -d)
  ft_previous_shell=$(getent passwd "$ft_user" | cut -d: -f7)
  printf '%s\n' "$ft_previous_shell" > "$FT_BACKUP/shell.before"
  printf '%s\n' "$ft_user" > "$FT_BACKUP/user.txt"
  printf '%s\n' "$FT_VERSION" > "$FT_BACKUP/repo-version"
  date +%s%N > "$FT_BACKUP/created-ns"
}
