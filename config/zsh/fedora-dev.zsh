# Configuracion gestionada por fedora-wsl-dev-terminal.
# Personaliza aqui; una reinstalacion guarda respaldo antes de actualizar.
[[ -o interactive ]] || return
[[ ${_FEDORA_DEV_TERMINAL_INITIALIZED:-0} == 1 ]] && return
typeset -g _FEDORA_DEV_TERMINAL_INITIALIZED=1

typeset -U path
path=("$HOME/.local/bin" $path)
export PATH
# Axiz selection is data, not a sourced script; validate names against allowlist.
_axiz_theme=axiz-dark
if [[ -r "$FEDORA_DEV_TERMINAL_DIR/axiz/theme" ]]; then
  read -r _axiz_theme < "$FEDORA_DEV_TERMINAL_DIR/axiz/theme"
fi
case "$_axiz_theme" in
  catppuccin-mocha|axiz-dark|tokyo-night) ;;
  *) _axiz_theme=axiz-dark ;;
esac
export STARSHIP_CONFIG="$FEDORA_DEV_TERMINAL_DIR/themes/$_axiz_theme/starship.toml"
[[ -r "$STARSHIP_CONFIG" ]] || export STARSHIP_CONFIG="$FEDORA_DEV_TERMINAL_DIR/starship.toml"
export AXIZ_THEME="$_axiz_theme"
unset _axiz_theme
export VIRTUAL_ENV_DISABLE_PROMPT=1

# Historial persistente, compartido entre pestanas; conserva limites mayores.
HISTFILE=${HISTFILE:-${ZDOTDIR:-$HOME}/.zsh_history}
(( HISTSIZE < 20000 )) && HISTSIZE=20000
(( SAVEHIST < 20000 )) && SAVEHIST=20000
setopt APPEND_HISTORY SHARE_HISTORY EXTENDED_HISTORY
setopt HIST_IGNORE_DUPS HIST_REDUCE_BLANKS HIST_IGNORE_SPACE

if (( ! $+functions[compdef] )); then
  autoload -Uz compinit
  compinit -i
fi
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-zA-Z}={A-Za-z}'

source "$FEDORA_DEV_TERMINAL_DIR/aliases.zsh"

# fzf: Ctrl+T archivos, Alt+C directorios; Ctrl+R fallback si Atuin no está activo.
# Un valor vacio explicito permite desactivar los atajos de fzf.
export FZF_DEFAULT_COMMAND=${FZF_DEFAULT_COMMAND-'fd --type f --hidden --exclude .git'}
export FZF_CTRL_T_COMMAND=${FZF_CTRL_T_COMMAND-'fd --type f --hidden --exclude .git'}
export FZF_ALT_C_COMMAND=${FZF_ALT_C_COMMAND-'fd --type d --hidden --exclude .git'}
_fedora_dev_fzf_style="--height=45% --layout=reverse --border --color=bg:#1e1e2e,fg:#cdd6f4,hl:#f38ba8,bg+:#313244,fg+:#cdd6f4,hl+:#f38ba8,info:#cba6f7,prompt:#a6e3a1,pointer:#f5e0dc,marker:#b4befe,spinner:#f5e0dc,header:#f38ba8"
if [[ -r "$FEDORA_DEV_TERMINAL_DIR/themes/$AXIZ_THEME/fzf-options.txt" ]]; then
  read -r _fedora_dev_fzf_style < "$FEDORA_DEV_TERMINAL_DIR/themes/$AXIZ_THEME/fzf-options.txt"
fi
_fedora_dev_fzf_preview="--preview 'bat --color=always --style=numbers --line-range=:200 {}' --preview-window=right:55%:wrap"
# Las opciones exportadas pueden llegar de una Zsh padre. No duplicarlas.
# Remove only our previously injected option prefix when changing themes in a nested shell.
if [[ -n ${_AXIZ_FZF_STYLE:-} && ${FZF_DEFAULT_OPTS:-} == "$_AXIZ_FZF_STYLE "* ]]; then
  FZF_DEFAULT_OPTS=${FZF_DEFAULT_OPTS#"$_AXIZ_FZF_STYLE "}
fi
export _AXIZ_FZF_STYLE="$_fedora_dev_fzf_style"
export FZF_DEFAULT_OPTS="$_fedora_dev_fzf_style ${FZF_DEFAULT_OPTS:-}"
if [[ ${FZF_CTRL_T_OPTS:-} != *"$_fedora_dev_fzf_preview"* ]]; then
  export FZF_CTRL_T_OPTS="$_fedora_dev_fzf_preview ${FZF_CTRL_T_OPTS:-}"
fi
unset _fedora_dev_fzf_style _fedora_dev_fzf_preview
if (( $+commands[fzf] )); then
  source <(fzf --zsh)
fi

# Atuin: preserve an existing user-managed integration, otherwise use a local-only Axiz profile.
if (( $+commands[atuin] )) && [[ -x "$HOME/.local/bin/axiz" ]] && "$HOME/.local/bin/axiz" setting atuin; then
  if (( ! $+functions[_atuin_search_widget] && ! $+functions[_atuin_search] && ! $+functions[atuin-search] )); then
    _axiz_state="${XDG_STATE_HOME:-$HOME/.local/state}/fedora-dev-terminal/atuin"
    (umask 077; mkdir -p -- "$_axiz_state")
    export ATUIN_HOME="$_axiz_state"
    export ATUIN_CONFIG_DIR="$FEDORA_DEV_TERMINAL_DIR/atuin"
    export ATUIN_DB_PATH="$_axiz_state/history.db"
    export ATUIN_KEY_PATH="$_axiz_state/key"
    export ATUIN_SESSION_PATH="$_axiz_state/session"
    export ATUIN_AUTO_SYNC=false ATUIN_UPDATE_CHECK=false
    _axiz_atuin_init=$(atuin init zsh --disable-up-arrow --disable-ai 2>/dev/null) || \
      _axiz_atuin_init=$(atuin init zsh --disable-up-arrow 2>/dev/null)
    if [[ -n "$_axiz_atuin_init" ]]; then
      eval "$_axiz_atuin_init"
    fi
    unset _axiz_state _axiz_atuin_init
  fi
fi

if (( $+commands[direnv] )) && [[ -x "$HOME/.local/bin/axiz" ]] && "$HOME/.local/bin/axiz" setting direnv; then
  # No .envrc is ever approved by the installer. Opt-in hook; direnv allow is explicit.
  eval "$(direnv hook zsh)"
fi

if (( $+commands[zoxide] )); then
  eval "$(zoxide init zsh)"
fi

ZSH_AUTOSUGGEST_STRATEGY=(history completion)
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=244'
if (( ! $+functions[_zsh_autosuggest_start] )); then
  source /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh
fi

if (( $+commands[starship] )); then
  eval "$(starship init zsh)"
fi

# ZLE shortcuts are active at the shell prompt, not inside an application.
# Keep an unfinished command intact: run a workspace only from an empty buffer.
_axiz_open() {
  if [[ -n "$BUFFER" ]]; then
    zle -M 'AXiZ: termina o limpia el comando actual antes de cambiar de layout.'
    return
  fi
  BUFFER="axiz $1"
  zle accept-line
}
_axiz_home() { _axiz_open home; }
_axiz_dev() { _axiz_open dev; }
_axiz_docker() { _axiz_open docker; }
_axiz_kube() { _axiz_open kube; }
_axiz_cloud() { _axiz_open cloud; }
_axiz_db() { _axiz_open db; }
_axiz_api() { _axiz_open api; }
_axiz_ia() { _axiz_open ia; }
_axiz_system() { _axiz_open system; }
_axiz_menu() { _axiz_open ''; }
if [[ -x "$HOME/.local/bin/axiz" ]] && "$HOME/.local/bin/axiz" setting hotkeys; then
  typeset -a _axiz_widgets=(home dev docker kube cloud db api ia system)
  for (( _axiz_i=1; _axiz_i<=${#_axiz_widgets}; _axiz_i++ )); do
    _axiz_widget="_axiz_${_axiz_widgets[_axiz_i]}"
    zle -N "$_axiz_widget"
    bindkey "^[$((_axiz_i-1))" "$_axiz_widget"
  done
  zle -N _axiz_menu
  bindkey '^[m' _axiz_menu
  bindkey '^[M' _axiz_menu
  unset _axiz_widgets _axiz_widget _axiz_i
fi

# Debe cargarse despues de los widgets/integraciones anteriores.
if (( ! $+functions[_zsh_highlight] )); then
  source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
fi

# Startup banner only in a real interactive terminal, not inside tmux/SSH or nested shells.
if [[ -t 1 && -z ${TMUX:-} && -z ${SSH_CONNECTION:-} && -z ${AXIZ_WELCOME_SHOWN:-} && ${TERM:-dumb} != dumb && -x "$HOME/.local/bin/axiz" ]]; then
  export AXIZ_WELCOME_SHOWN=1
  "$HOME/.local/bin/axiz" startup || true
fi

# The selected project environment is explicit; never create or update it here.
if [[ -n ${AXIZ_PROJECT_CONDA:-} && ${CONDA_PREFIX:-} != "$AXIZ_PROJECT_CONDA" ]]; then
  if (( $+functions[conda] )); then
    conda activate "$AXIZ_PROJECT_CONDA" || print -u2 'AXiZ: no se pudo activar el entorno Conda del proyecto.'
  fi
fi
