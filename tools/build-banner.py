#!/usr/bin/env python3
"""Regenera el banner Braille a partir de assets/axiz-logo.webp. Solo este script requiere Pillow."""

from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
im = Image.open(ROOT / 'assets/axiz-logo.webp').convert('RGB').crop((4, 3, 205, 95))
mask = Image.new('L', im.size)
mask.putdata(
    [
        255
        if (r + g + b) / 3 > 128
        or (122 <= x + 4 < 155 and r > 27 and r > g * 1.35 and r > b * 1.12)
        else 0
        for y in range(im.height)
        for x in range(im.width)
        for r, g, b in [im.getpixel((x, y))]
    ]
)
mask = mask.resize((88, 40), Image.Resampling.LANCZOS)
bits = ((1, 8), (2, 16), (4, 32), (64, 128))
rows = []
for y in range(0, 40, 4):
    row = ''
    for x in range(0, 88, 2):
        n = sum(
            bits[j][i] for j in range(4) for i in range(2) if mask.getpixel((x + i, y + j)) > 82
        )
        row += chr(0x2800 + n) if n else ' '
    rows.append(row.rstrip())
(ROOT / 'config/axiz/banner.txt').write_text('\n'.join(rows) + '\n')
