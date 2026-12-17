# Leica-style — homage .cube LUTs

Three sRGB 3D LUTs (`.cube`, `LUT_3D_SIZE 33`) that evoke the Leica rendering
signature: neutral-cool white balance, a firm S-curve with rolled-off highlights
and deep blacks, restrained/natural saturation, a subtle cool-shadow /
warm-highlight split-tone, plus a deep monochrome look.

This is a **homage to the look**, built from scratch — NOT Leica's proprietary
colour science, and not derived from any Leica profile or file. Not affiliated
with or endorsed by Leica.

## The looks

| File | Character |
|---|---|
| `Leica_Classic_Color.cube` | neutral-cool, restrained saturation, warm-highlight/cool-shadow glow |
| `Leica_Standard.cube` | punchier everyday grade, deeper contrast |
| `Leica_Monochrom.cube` | deep neutral B&W, strong micro-contrast |

`preview.png` shows a grey ramp + skin/sky/foliage/red patches through each look.

## What a 3D LUT can and cannot carry

Baked in: white balance, tone curve (contrast, highlight roll-off, black point),
saturation, per-channel colour shaping, split-tone. A colour LUT **cannot** carry
sharpening, grain, local contrast/clarity, or lens corrections — add those in your
editor if you want them.

Usable now in Lightroom / Capture One / DaVinci / Premiere. **Not tested
in-camera** — the GX9 cannot load user `.cube` files on NOVAX9 0.2.0 yet.

> Maintainer note (2026-12-17): since NOVAX9 0.3.0 these load in-camera through CUSTOM LUTS - rename to an 8.3 `.CUB` name (see [../../README.md](../../README.md) and the LUT converter at https://hoangphi01.github.io/novax9/pages/convert.html).

## Regenerate

```
python3 -m venv venv && ./venv/bin/pip install numpy pillow
./venv/bin/python make_leica_cube.py <output-dir>   # writes the 3 .cube files
./venv/bin/python preview.py                          # writes preview.png
```

`make_leica_cube.py` runs a self-test first (identity round-trip, R-fastest node
order, black/white/mid sanity, monochrome neutrality) and refuses to write if it
fails.

## Licence

Original work. If contributed to NOVAX9 it falls under the repo licence,
**GPLv3**, per CONTRIBUTING.md. "Leica" is used only to name the
look being evoked; not affiliated with Leica Camera AG or Panasonic.
