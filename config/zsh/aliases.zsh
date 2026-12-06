# No reemplaza ls/cat ni los alias personales que ya existan.
(( $+aliases[l] ))  || alias l='eza --icons --group-directories-first'
(( $+aliases[ll] )) || alias ll='eza -lh --icons --git --group-directories-first'
(( $+aliases[la] )) || alias la='eza -lah --icons --git --group-directories-first'
(( $+aliases[lt] )) || alias lt='eza --tree --level=2 --icons --group-directories-first'
