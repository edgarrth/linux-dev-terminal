# Configuracion gestionada por fedora-wsl-dev-terminal.
# Personaliza aqui; una reinstalacion guarda respaldo antes de actualizar.
[[ -o interactive ]] || return
[[ ${_FEDORA_DEV_TERMINAL_INITIALIZED:-0} == 1 ]] && return
typeset -g _FEDORA_DEV_TERMINAL_INITIALIZED=1

typeset -U path
path=("$HOME/.local/bin" $path)
export PATH
export STARSHIP_CONFIG="$FEDORA_DEV_TERMINAL_DIR/starship.toml"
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

# fzf: Ctrl+R historial, Ctrl+T archivos, Alt+C directorios.
# Un valor vacio explicito permite desactivar los atajos de fzf.
export FZF_DEFAULT_COMMAND=${FZF_DEFAULT_COMMAND-'fd --type f --hidden --exclude .git'}
export FZF_CTRL_T_COMMAND=${FZF_CTRL_T_COMMAND-'fd --type f --hidden --exclude .git'}
export FZF_ALT_C_COMMAND=${FZF_ALT_C_COMMAND-'fd --type d --hidden --exclude .git'}
_fedora_dev_fzf_style="--height=45% --layout=reverse --border --color=bg:#1e1e2e,fg:#cdd6f4,hl:#f38ba8,bg+:#313244,fg+:#cdd6f4,hl+:#f38ba8,info:#cba6f7,prompt:#a6e3a1,pointer:#f5e0dc,marker:#b4befe,spinner:#f5e0dc,header:#f38ba8"
_fedora_dev_fzf_preview="--preview 'bat --color=always --style=numbers --line-range=:200 {}' --preview-window=right:55%:wrap"
# Las opciones exportadas pueden llegar de una Zsh padre. No duplicarlas.
if [[ ${FZF_DEFAULT_OPTS:-} != *"$_fedora_dev_fzf_style"* ]]; then
  export FZF_DEFAULT_OPTS="$_fedora_dev_fzf_style ${FZF_DEFAULT_OPTS:-}"
fi
if [[ ${FZF_CTRL_T_OPTS:-} != *"$_fedora_dev_fzf_preview"* ]]; then
  export FZF_CTRL_T_OPTS="$_fedora_dev_fzf_preview ${FZF_CTRL_T_OPTS:-}"
fi
unset _fedora_dev_fzf_style _fedora_dev_fzf_preview
if (( $+commands[fzf] )); then
  source <(fzf --zsh)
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

# Debe cargarse despues de los widgets/integraciones anteriores.
if (( ! $+functions[_zsh_highlight] )); then
  source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
fi
