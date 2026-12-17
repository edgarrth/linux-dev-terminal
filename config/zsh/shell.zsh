# Configuración gestionada por axiz-dev-terminal ($AXIZ_DIR/shell.zsh).
# La reinstalación respalda este archivo antes de actualizarlo; personaliza en ~/.zshrc.
[[ -o interactive ]] || return
[[ ${_AXIZ_INITIALIZED:-0} == 1 ]] && return
typeset -g _AXIZ_INITIALIZED=1

typeset -U path
path=("$HOME/.local/bin" $path)
export PATH
# El tema es un dato, no un script: solo se acepta un nombre simple con carpeta instalada.
_axiz_theme=axiz-dark
[[ -r "$AXIZ_DIR/axiz/theme" ]] && read -r _axiz_theme < "$AXIZ_DIR/axiz/theme"
if [[ ! $_axiz_theme =~ ^[a-z0-9-]+$ || ! -r "$AXIZ_DIR/themes/$_axiz_theme/starship.toml" ]]; then
  _axiz_theme=axiz-dark
fi
export AXIZ_THEME="$_axiz_theme"
export STARSHIP_CONFIG="$AXIZ_DIR/themes/$AXIZ_THEME/starship.toml"
unset _axiz_theme
export VIRTUAL_ENV_DISABLE_PROMPT=1

# Historial persistente, compartido entre pestañas; conserva límites mayores.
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

source "$AXIZ_DIR/aliases.zsh"
[[ -r "$AXIZ_DIR/env.zsh" ]] && source "$AXIZ_DIR/env.zsh"

# fzf: Ctrl+T archivos, Alt+C directorios; Ctrl+R si Atuin no está activo.
# Un valor vacío explícito permite desactivar los atajos de fzf.
export FZF_DEFAULT_COMMAND=${FZF_DEFAULT_COMMAND-'fd --type f --hidden --exclude .git'}
export FZF_CTRL_T_COMMAND=${FZF_CTRL_T_COMMAND-'fd --type f --hidden --exclude .git'}
export FZF_ALT_C_COMMAND=${FZF_ALT_C_COMMAND-'fd --type d --hidden --exclude .git'}
_axiz_fzf_style='--height=45% --layout=reverse --border'
[[ -r "$AXIZ_DIR/themes/$AXIZ_THEME/fzf-options.txt" ]] && read -r _axiz_fzf_style < "$AXIZ_DIR/themes/$AXIZ_THEME/fzf-options.txt"
_axiz_fzf_preview="--preview 'bat --color=always --style=numbers --line-range=:200 {}' --preview-window=right:55%:wrap"
# Las opciones exportadas pueden venir de una Zsh padre: se retira solo el prefijo propio
# para no duplicarlo al cambiar de tema en una shell anidada.
if [[ -n ${_AXIZ_FZF_STYLE:-} && ${FZF_DEFAULT_OPTS:-} == "$_AXIZ_FZF_STYLE "* ]]; then
  FZF_DEFAULT_OPTS=${FZF_DEFAULT_OPTS#"$_AXIZ_FZF_STYLE "}
fi
export _AXIZ_FZF_STYLE="$_axiz_fzf_style"
export FZF_DEFAULT_OPTS="$_axiz_fzf_style ${FZF_DEFAULT_OPTS:-}"
if [[ ${FZF_CTRL_T_OPTS:-} != *"$_axiz_fzf_preview"* ]]; then
  export FZF_CTRL_T_OPTS="$_axiz_fzf_preview ${FZF_CTRL_T_OPTS:-}"
fi
unset _axiz_fzf_style _axiz_fzf_preview
if (( $+commands[fzf] )); then
  source <(fzf --zsh)
fi

# Integraciones habilitadas en user.toml (atuin, direnv, hotkeys): una sola llamada a la CLI.
typeset -a _axiz_flags=()
[[ -x "$HOME/.local/bin/axiz" ]] && _axiz_flags=(${=$("$HOME/.local/bin/axiz" _flags 2>/dev/null)})

# Alias y funciones de terminal (gt:, dk:, kc:...), si se eligieron al instalar (aliases en
# user.toml). Los alias y funciones que ya existan, por ejemplo en ~/.zshrc, tienen prioridad.
if (( ${_axiz_flags[(Ie)aliases]} )) && [[ -r "$AXIZ_DIR/commands.zsh" ]]; then
  typeset -A _axiz_aliases=("${(@kv)aliases}") _axiz_galiases=("${(@kv)galiases}")
  typeset -A _axiz_functions=("${(@kv)functions}")
  () {
    setopt localoptions noaliases
    source "$AXIZ_DIR/commands.zsh"
  }
  # Clave por clave: `aliases+=(...)` vacía el hash especial de alias en Zsh.
  for _axiz_name _axiz_value in "${(@kv)_axiz_aliases}"; do
    aliases[$_axiz_name]=$_axiz_value
  done
  for _axiz_name _axiz_value in "${(@kv)_axiz_galiases}"; do
    galiases[$_axiz_name]=$_axiz_value
  done
  for _axiz_name in ${(k)_axiz_functions}; do
    [[ $functions[$_axiz_name] == "$_axiz_functions[$_axiz_name]" ]] ||
      functions[$_axiz_name]=$_axiz_functions[$_axiz_name]
    if (( ! ${+_axiz_aliases[$_axiz_name]} && $+aliases[$_axiz_name] )); then
      builtin unalias -- "$_axiz_name"
    fi
  done
  unset _axiz_aliases _axiz_galiases _axiz_functions _axiz_name _axiz_value
fi

# Atuin: se respeta una integración personal existente; si no, perfil local sin sincronización.
if (( $+commands[atuin] && ${_axiz_flags[(Ie)atuin]} )); then
  if (( ! $+functions[_atuin_search_widget] && ! $+functions[_atuin_search] && ! $+functions[atuin-search] )); then
    _axiz_state="${XDG_STATE_HOME:-$HOME/.local/state}/axiz-dev-terminal/atuin"
    (umask 077; mkdir -p -- "$_axiz_state")
    export ATUIN_HOME="$_axiz_state"
    export ATUIN_CONFIG_DIR="$AXIZ_DIR/atuin"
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

if (( $+commands[direnv] && ${_axiz_flags[(Ie)direnv]} )); then
  # Hook opcional: el instalador nunca aprueba un .envrc; direnv allow es explícito por proyecto.
  eval "$(direnv hook zsh)"
fi

if (( $+commands[zoxide] )); then
  eval "$(zoxide init zsh)"
fi

ZSH_AUTOSUGGEST_STRATEGY=(history completion)
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=244'
_axiz_plugin=/usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh
if (( ! $+functions[_zsh_autosuggest_start] )) && [[ -r $_axiz_plugin ]]; then
  source $_axiz_plugin
fi

if (( $+commands[starship] )); then
  eval "$(starship init zsh)"
fi

# Atajos ZLE: activos en el prompt, no dentro de las aplicaciones. Solo actúan con la línea vacía
# para no perder un comando a medio escribir.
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
if (( ${_axiz_flags[(Ie)hotkeys]} )); then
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

unset _axiz_flags

# Debe cargarse después de los widgets e integraciones anteriores.
_axiz_plugin=/usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
if (( ! $+functions[_zsh_highlight] )) && [[ -r $_axiz_plugin ]]; then
  source $_axiz_plugin
fi
unset _axiz_plugin

# Home solo en una terminal interactiva real: no dentro de tmux, SSH ni shells anidadas.
if [[ -t 1 && -z ${TMUX:-} && -z ${SSH_CONNECTION:-} && -z ${AXIZ_WELCOME_SHOWN:-} && ${TERM:-dumb} != dumb && -x "$HOME/.local/bin/axiz" ]]; then
  export AXIZ_WELCOME_SHOWN=1
  "$HOME/.local/bin/axiz" home || true
fi

# El entorno del proyecto se elige explícitamente; aquí nunca se crea ni se actualiza.
if [[ -n ${AXIZ_PROJECT_CONDA:-} && ${CONDA_PREFIX:-} != "$AXIZ_PROJECT_CONDA" ]]; then
  if (( $+functions[conda] )); then
    conda activate "$AXIZ_PROJECT_CONDA" || print -u2 'AXiZ: no se pudo activar el entorno Conda del proyecto.'
  fi
fi
