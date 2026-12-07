#!/usr/bin/env python3
"""Genera themes/<tema>/ y los esquemas de Windows Terminal a partir de tools/theme-source/.

Las fuentes usan la paleta Catppuccin Mocha; cada tema reemplaza esos colores por los suyos.
Uso: python3 tools/build-themes.py (después de editar tools/theme-source/).
"""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'tools/theme-source'
PALETTES = {
    'catppuccin-mocha': {},
    'axiz-dark': {
        '#11111b': '#090c12',
        '#1e1e2e': '#121722',
        '#181825': '#0d111b',
        '#313244': '#242d40',
        '#45475a': '#384258',
        '#585b70': '#505e78',
        '#6c7086': '#77829a',
        '#cdd6f4': '#e1e6f0',
        '#89b4fa': '#89b4fa',
        '#f38ba8': '#ff6474',
        '#cba6f7': '#a9a4ff',
        '#a6e3a1': '#8fd6a8',
        '#74c7ec': '#70c5e9',
        '#fab387': '#f5ac83',
        '#f9e2af': '#f4cd8c',
    },
    'tokyo-night': {
        '#11111b': '#15161e',
        '#1e1e2e': '#1a1b26',
        '#181825': '#16161e',
        '#313244': '#292e42',
        '#45475a': '#3b4261',
        '#585b70': '#565f89',
        '#6c7086': '#737aa2',
        '#cdd6f4': '#c0caf5',
        '#89b4fa': '#7aa2f7',
        '#f38ba8': '#f7768e',
        '#cba6f7': '#bb9af7',
        '#a6e3a1': '#9ece6a',
        '#74c7ec': '#7dcfff',
        '#fab387': '#ff9e64',
        '#f9e2af': '#e0af68',
        '#b4befe': '#a9b1d6',
        '#94e2d5': '#73daca',
        '#89dceb': '#2ac3de',
    },
}
FILES = (
    'starship.toml',
    'tmux.conf',
    'lazygit.yml',
    'btop.conf',
    'btop.theme',
    'yazi/theme.toml',
    'fzf-options.txt',
)


def recolor(text, palette):
    for old, new in palette.items():
        text = text.replace(old, new)
    return text


for theme, palette in PALETTES.items():
    for name in FILES:
        output = ROOT / 'themes' / theme / name
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(recolor((SOURCE / name).read_text(), palette))
    # Esquemas de Windows Terminal (solo WSL): catppuccin-mocha.json es la fuente de los demás.
    if theme != 'catppuccin-mocha':
        win = json.loads((ROOT / 'config/windows/catppuccin-mocha.json').read_text())
        win['name'] = 'Axiz Dark (Axiz Dev)' if theme == 'axiz-dark' else 'Tokyo Night (Axiz Dev)'
        win = {
            k: palette.get(v.lower(), v) if isinstance(v, str) and v.startswith('#') else v
            for k, v in win.items()
        }
        (ROOT / 'config/windows' / f'{theme}.json').write_text(json.dumps(win, indent=2) + '\n')
