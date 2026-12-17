# No reemplaza ls/cat ni los alias personales que ya existan.
(( $+aliases[l] || $+galiases[l] || $+functions[l] )) || alias l='eza --icons --group-directories-first'
(( $+aliases[ll] || $+galiases[ll] || $+functions[ll] )) || alias ll='eza -lh --icons --git --group-directories-first'
(( $+aliases[la] || $+galiases[la] || $+functions[la] )) || alias la='eza -lah --icons --git --group-directories-first'
(( $+aliases[lt] || $+galiases[lt] || $+functions[lt] )) || alias lt='eza --tree --level=2 --icons --group-directories-first'
