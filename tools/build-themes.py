#!/usr/bin/env python3
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
PALETTES = {
    'catppuccin-mocha': {},
    'axiz-dark': {'#11111b':'#090c12','#1e1e2e':'#121722','#181825':'#0d111b','#313244':'#242d40','#45475a':'#384258','#585b70':'#505e78','#6c7086':'#77829a','#cdd6f4':'#e1e6f0','#89b4fa':'#89b4fa','#f38ba8':'#ff6474','#cba6f7':'#a9a4ff','#a6e3a1':'#8fd6a8','#74c7ec':'#70c5e9','#fab387':'#f5ac83','#f9e2af':'#f4cd8c'},
    'tokyo-night': {'#11111b':'#15161e','#1e1e2e':'#1a1b26','#181825':'#16161e','#313244':'#292e42','#45475a':'#3b4261','#585b70':'#565f89','#6c7086':'#737aa2','#cdd6f4':'#c0caf5','#89b4fa':'#7aa2f7','#f38ba8':'#f7768e','#cba6f7':'#bb9af7','#a6e3a1':'#9ece6a','#74c7ec':'#7dcfff','#fab387':'#ff9e64','#f9e2af':'#e0af68','#b4befe':'#a9b1d6','#94e2d5':'#73daca','#89dceb':'#2ac3de'},
}
FILES = {'starship.toml':'starship.toml','tmux/axiz.conf':'tmux.conf','lazygit/config.yml':'lazygit.yml','btop/btop.conf':'btop.conf','btop/axiz.theme':'btop.theme','yazi/theme.toml':'yazi/theme.toml'}
for theme, palette in PALETTES.items():
    for source, target in FILES.items():
        text = (ROOT/'config'/source).read_text()
        for old, new in palette.items(): text = text.replace(old, new)
        output = ROOT/'themes'/theme/target
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text)

    # Windows schemes are registered together, preserving the original profile GUID.
    if theme != 'catppuccin-mocha':
        win = json.loads((ROOT/'config/windows/catppuccin-mocha.json').read_text())
        win['name'] = 'Axiz Dark (Axiz Dev)' if theme == 'axiz-dark' else 'Tokyo Night (Axiz Dev)'
        for key, value in win.items():
            if isinstance(value, str) and value.startswith('#'):
                win[key] = palette.get(value.lower(), value)
        (ROOT/'config/windows'/f'{theme}.json').write_text(json.dumps(win, indent=2)+'\n')
    fzf = '--height=45% --layout=reverse --border --color=bg:#1e1e2e,fg:#cdd6f4,hl:#f38ba8,bg+:#313244,fg+:#cdd6f4,hl+:#f38ba8,info:#cba6f7,prompt:#a6e3a1,pointer:#f5e0dc,marker:#b4befe,spinner:#f5e0dc,header:#f38ba8'
    for old, new in palette.items(): fzf = fzf.replace(old, new)
    (ROOT/'themes'/theme/'fzf-options.txt').write_text(fzf+'\n')
