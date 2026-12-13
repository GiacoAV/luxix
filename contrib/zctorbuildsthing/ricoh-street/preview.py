#!/usr/bin/env python3
"""Render a test chart through each recipe and save a montage PNG to eyeball."""
import numpy as np
from PIL import Image, ImageDraw
import make_ricoh_cubes as m

# test chart row: grey ramp (11 steps) + skin, sky, foliage, red, neutral
ramp = [(v, v, v) for v in np.linspace(0.02, 0.98, 11)]
patches = [(0.78,0.58,0.47),  # skin
           (0.33,0.52,0.72),  # sky
           (0.30,0.46,0.26),  # foliage
           (0.62,0.16,0.16),  # red
           (0.50,0.50,0.50)]  # neutral grey
chart = np.array(ramp + patches, dtype=float)   # (16,3)

SW, SH, PAD, LBL = 54, 54, 2, 150
rows = [('ORIGINAL', None)] + [(r['name'].replace('Ricoh_',''), r) for r in m.RECIPES]
W = LBL + len(chart)*(SW+PAD) + PAD
H = len(rows)*(SH+PAD) + PAD
img = Image.new('RGB', (W, H), (24,24,24))
d = ImageDraw.Draw(img)

def to8(a): return tuple(int(round(c*255)) for c in np.clip(a,0,1))

for ri,(label,rec) in enumerate(rows):
    out = chart.copy() if rec is None else m.render(chart.copy(), rec)
    y = PAD + ri*(SH+PAD)
    d.text((6, y+SH//2-6), label, fill=(230,230,230))
    for ci,px in enumerate(out):
        x = LBL + ci*(SW+PAD)
        d.rectangle([x, y, x+SW, y+SH], fill=to8(px))
img.save('preview.png')
print('wrote preview.png', img.size)
