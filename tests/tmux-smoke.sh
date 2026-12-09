#!/usr/bin/env bash
# Real tmux, no cloud calls. Run only where zsh and tmux are installed.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
if ! command -v tmux >/dev/null || [[ ! -x /usr/bin/zsh ]]; then
  echo 'AVISO: prueba tmux real omitida; requiere tmux y zsh.'
  exit 0
fi
export AXIZ_TMUX_SOCKET="axiz-ci-$$"
export TERM=xterm-256color
export COLUMNS=180 LINES=65
unset TMUX || true
work=$(mktemp -d)
trap 'tmux -L "$AXIZ_TMUX_SOCKET" kill-server 2>/dev/null || true; rm -rf "$work"' EXIT
export HOME="$work/home"
mkdir -p "$HOME" "$work/project with spaces"
# TUIs simuladas: mantienen los paneles vivos sin invocar herramientas ni APIs externas.
mkdir "$work/fakebin"
# Cada una guarda su argv en $work/argv-<tool> para comprobar los argumentos de cada rol.
for tool in lazygit btop yazi nvim k9s lazydocker codex claude agy kiro-cli; do
  printf '#!/bin/sh\necho "$*" >"%s/argv-%s"\nexec sleep 120\n' "$work" "$tool" >"$work/fakebin/$tool"
  chmod +x "$work/fakebin/$tool"
done
export PATH="$work/fakebin:$PATH"
python3 bin/axiz dev "$work/project with spaces" --detached
name=$(tmux -L "$AXIZ_TMUX_SOCKET" list-sessions -F '#S')
[[ $(tmux -L "$AXIZ_TMUX_SOCKET" list-panes -t "$name:editor" | wc -l) -eq 3 ]]
# Ocultar/mostrar sin relanzar y creación diferida de agentes sobre un tmux real.
read -r sid wid socket < <(tmux -L "$AXIZ_TMUX_SOCKET" display-message -p -t "$name:editor" '#{session_id} #{window_id} #{socket_path}')
codex_pane=$(tmux -L "$AXIZ_TMUX_SOCKET" list-panes -s -t "$name" -F '#{pane_id} #{@axiz_role}' | awk '$2=="codex" {print $1}')
# Roles por defecto: F1 principal (codex con escritura), F2 primer asesor (claude en plan).
python3 bin/axiz _toggle main "$sid" "$wid" "$socket"
[[ $(tmux -L "$AXIZ_TMUX_SOCKET" list-panes -t "$name:editor" | wc -l) -eq 2 ]]
python3 bin/axiz _toggle main "$sid" "$wid" "$socket"
[[ $(tmux -L "$AXIZ_TMUX_SOCKET" list-panes -t "$name:editor" -F '#{pane_id}' | grep -Fc "$codex_pane") -eq 1 ]]
python3 bin/axiz _toggle advisor1 "$sid" "$wid" "$socket"
[[ $(tmux -L "$AXIZ_TMUX_SOCKET" list-panes -t "$name:editor" -F '#{@axiz_role}' | grep -c '^claude$') -eq 1 ]]
argv_of() { # espera a que el panel arranque y muestra los argumentos del agente simulado
  for _ in {1..50}; do
    if [[ -s "$work/argv-$1" ]]; then break; fi
    sleep 0.1
  done
  cat "$work/argv-$1"
}
argv_of codex | grep -q 'workspace-write'
argv_of claude | grep -q 'plan'
# Kiro está desactivado por defecto: su atajo falla sin abrir un panel.
if python3 bin/axiz _toggle kiro "$sid" "$wid" "$socket" 2>/dev/null; then exit 1; fi
[[ ! -e "$work/argv-kiro-cli" ]]
[[ $(tmux -L "$AXIZ_TMUX_SOCKET" list-panes -s -t "$name" -F '#{pane_id}' | grep -Fc "$codex_pane") -eq 1 ]]
python3 bin/axiz dev "$work/project with spaces" --detached
[[ $(tmux -L "$AXIZ_TMUX_SOCKET" list-sessions | wc -l) -eq 1 ]]
export COLUMNS=80 LINES=24
python3 bin/axiz cloud "$work/project with spaces" --detached
[[ $(tmux -L "$AXIZ_TMUX_SOCKET" list-windows -t "$(tmux -L "$AXIZ_TMUX_SOCKET" list-sessions -F '#S' | grep '^axiz-cloud-')" | wc -l) -ge 3 ]]
echo 'Smoke tmux real: layout amplio, fallback compacto y reutilización OK.'
