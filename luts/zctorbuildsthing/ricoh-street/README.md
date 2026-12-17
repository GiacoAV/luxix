# Ricoh GR "Street Collection" — approximated .cube LUTs

Five sRGB 3D LUTs (`.cube`, `LUT_3D_SIZE 33`) that approximate the Ricoh GR III /
GR IIIx JPEG recipes from **The Street Collection**:
<https://ricohrecipes.com/the-street-collection/>

The recipes themselves are **in-camera Ricoh settings**, not LUTs. These files
re-create the *tone and colour* of each recipe as a device-independent LUT so the
look can be used in Lightroom / Capture One / DaVinci / Premiere — and, once
NOVAX9 ships user-`.cube` support, in-camera on the GX9.

## The looks

| File | Recipe | Base sim | WB | Character |
|---|---|---|---|---|
| `Ricoh_Kodak_Chrome.cube` | Kodak Chrome | Positive Film | Daylight A10 G4 | warm Kodak-slide, punchy |
| `Ricoh_Color_Film.cube` | Color Film | Standard | Auto A9 G2 | generic colour film, neutral-warm |
| `Ricoh_Royal_Supra.cube` | Royal Supra | Positive Film | Shade B6 G4 | cool, high-contrast negative |
| `Ricoh_Natural_Negative.cube` | Natural Negative | Positive Film | Daylight A8 G2 | subdued natural print colour |
| `Ricoh_Xpro_Teal.cube` | Xpro Teal | Cross Process | CT5500K A5 G1 | cross-process, teal shift |

(The 6th recipe, *Color Slide*, is patron-locked on the source site, so it is not
included.)

## What a 3D LUT can and cannot carry

**Baked in:** white balance + WB shift, saturation, hue, overall contrast,
highlight/shadow contrast, high/low-key brightness, colour-tone bias, the
cross-process split-tone.

**NOT baked in (spatial / sensor, impossible in a colour LUT):** Clarity,
Sharpness, Grain, Shading / vignetting, Peripheral Illumination Correction,
Highlight/Shadow dynamic-range Correction, High-ISO NR. These are listed per
recipe in `make_ricoh_cubes.py` so you can still dial them in your editor.

So this is an **approximation of the colour look**, not a byte-exact recipe port.
The unit->operation scale factors (`K_WB_WARM`, `K_SAT`, …) are hand-picked
estimates checked against the montage in `preview.png`, not measured against a
real GR — treat them as a starting point and edit them in `make_ricoh_cubes.py`
to taste. `preview.png` shows a grey ramp + skin/sky/foliage/red patches through
each look so you can judge the cast before using them.

## Tested

Developed and checked on **desktop** (the `preview.png` montage; usable now in
Lightroom / Capture One / DaVinci / Premiere). **Not tested in-camera** — the GX9
cannot load user `.cube` files on NOVAX9 0.2.0 yet (user-LUT support is still
"soon"). No camera/region/firmware claim is made for in-camera use.

> Maintainer note (2026-12-17): since NOVAX9 0.3.0 these load in-camera through CUSTOM LUTS - rename to an 8.3 `.CUB` name (see [../../README.md](../../README.md) and the LUT converter at https://hoangphi01.github.io/novax9/pages/convert.html).

## Regenerate

```
python3 -m venv venv && ./venv/bin/pip install numpy
./venv/bin/python make_ricoh_cubes.py <output-dir>
```

Runs a self-test first (identity round-trip, R-fastest node order, tone sanity,
warm/cool WB direction) and refuses to write if it fails.

## Credit & licence

The recipe settings were published by **ricohrecipes.com** (The Street
Collection) — full credit to them for the original looks. This is an unofficial
fan re-creation; not affiliated with or endorsed by Ricoh/Pentax,
ricohrecipes.com, or Panasonic.

The `.cube` files and `make_ricoh_cubes.py` in this folder are original work
(a numeric colour transform derived from the published settings). If contributed
to NOVAX9 they fall under the repo licence, **GPLv3**, per
CONTRIBUTING.md. This does not relicense ricohrecipes.com's own content.
