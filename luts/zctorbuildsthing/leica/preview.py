#!/usr/bin/env python3
"""Render a test chart through each Leica look and save a montage PNG to eyeball."""
import numpy as np
from PIL import Image, ImageDraw
import make_leica_cube as m

ramp = [(v, v, v) for v in np.linspace(0.02, 0.98, 11)]
patches = [(0.78,0.58,0.47),  # skin
           (0.33,0.52,0.72),  # sky
           (0.30,0.46,0.26),  # foliage
           (0.62,0.16,0.16),  # red
           (0.50,0.50,0.50)]  # neutral grey
chart = np.array(ramp + patches, dtype=float)

SW, SH, PAD, LBL = 54, 54, 2, 150
rows = [('ORIGINAL', None),
        ('Classic Color', m.leica_color),
        ('Standard', m.leica_standard),
        ('Monochrom', m.leica_monochrom)]
W = LBL + len(chart)*(SW+PAD) + PAD
H = len(rows)*(SH+PAD) + PAD
img = Image.new('RGB', (W, H), (24,24,24))
d = ImageDraw.Draw(img)

def to8(a): return tuple(int(round(c*255)) for c in np.clip(a,0,1))

for ri,(label,fn) in enumerate(rows):
    out = chart.copy() if fn is None else fn(chart.copy())
    y = PAD + ri*(SH+PAD)
    d.text((6, y+SH//2-6), label, fill=(230,230,230))
    for ci,px in enumerate(out):
        x = LBL + ci*(SW+PAD)
        d.rectangle([x, y, x+SW, y+SH], fill=to8(px))
img.save('preview.png')
print('wrote preview.png', img.size)
