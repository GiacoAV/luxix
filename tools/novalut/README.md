# tools/novalut - make custom LUT files for NOVAX9, and check the converter

The Python tool behind the [LUT converter](https://hoangphi01.github.io/novax9/pages/convert.html), plus the golden
vectors that keep the two in step. GX9 only (model MC282, NOVAX9 0.3.0 or later).

| File | What it is |
|---|---|
| `s5l.py` | The reference tool. `bake` a `.cube` into an `.S5L` (17 or 33 points), `cub` check and rename a `.cube` for the camera's `.CUB` path, `info` an `.S5L`, `to9` the 9x9x9 table the camera builds from a file. Writes 8.3 names the camera lists. |
| `lr.py` | Lightroom / Camera Raw presets (`.xmp`, `.lrtemplate`): the parsers and an **approximate** Lightroom-like colour model. `preset_cube()` samples it into a 33-point `.cube`, which then goes through `s5l.py` like any other. The web converter's [`preset.js`](../../site/assets/js/preset.js) is its JavaScript port. |
| `s5l_slotmap.py` | A data table from [LumiMod/Luminol](https://github.com/LumiMod) (MIT, notice inside), so `.S5L` files also work on a Luminol S5. |
| `vectors.json.gz` | 205 golden cases: inline `.cube` files and the sets in [`luts/`](../../luts/), with the SHA-256 and 8.3 name of the expected output - or the fact that the camera refuses the file; plus 30 Lightroom preset cases (title, warnings, the model on the 9x9x9 grid, the outputs) - 43 refusals in all. Every accepted case also carries the colour match `meter.js` must give (`expect_meter`: the camera's 9x9x9 table, the colour count, mean / p95 / max, the tint, the grey flag) and every preset its settings count (`expect_count`). |
| `test_vectors.py` | Replays every case through `s5l.py` (and `lr.py` for presets). Byte-identical or FAIL. |
| `test_s5l.py` | (2026-12-20) Builds the camera's own S5L reader [`code/colour/src/s5l.c`](../../code/colour/src/s5l.c) on the host and checks it against `s5l.py` for every `luts/` set and every read-chunk size. |
| `test_cube_push.py` | (2026-12-20) The camera's push `.cube` parser ([`code/colour/src/cube.c`](../../code/colour/src/cube.c), NOVAX9 block) builds the same table as NOVA's `cube_convert` for every chunking, fails closed, reads a last line without a newline, a BOM and the `#LUMIXPHOTOSTYLE` tag. |
| `nlut.py` | (2026-12-20) Read and write the NOVALUTS film-pack format (`NOVALUTS.BIN`). |
| `test_convert.mjs` | Replays every case through the site's [`convert.js`](../../site/assets/js/convert.js), [`preset.js`](../../site/assets/js/preset.js) and [`meter.js`](../../site/assets/js/meter.js) (the colour match). Byte-identical or FAIL; a preset's model must match within 2e-6 (float maths), and when its cube text is identical the converted files must be too; the colour match must give the same 9x9x9 table and colour count, its statistics within 1e-9. |

## You also need `cube2gx3.py` from the original NOVA

`s5l.py` reads and applies `.cube` files with `cube2gx3.py` from **[NOVA by frxncyyy](https://github.com/frxncyyy/nova)**
(the GX80 project NOVAX9 is inspired by). It is not copied here - NOVA keeps its own licence - so download it from
the source and put it beside `s5l.py`:

```sh
cd tools/novalut
curl -O https://raw.githubusercontent.com/frxncyyy/nova/main/developer/tools/cube2gx3.py
pip install numpy
```

`cube2gx3.py` is in `.gitignore` here: never commit it to this repo. The two checks the camera makes that
`cube2gx3.py` does not (DOMAIN_MAX above DOMAIN_MIN on every channel, at least 2 points) live in `s5l.py`, so the
upstream file gives exactly the vectors' results.

## Use

```sh
python3 s5l.py bake Leica_Standard.cube --out /Volumes/LUMIX/CUSTLUTS     # -> LEICASTA.S5L (17 points, delta)
python3 s5l.py bake Leica_Standard.cube --size 33 --clip --out ./out         # 33 points, Luminol-identical colours
python3 s5l.py cub  Leica_Standard.cube --out /Volumes/LUMIX/CUSTLUTS     # -> LEICASTA.CUB (checked + titled)
python3 s5l.py info LEICASTA.S5L
```

The name comes from the LUT's `TITLE` line ("Leica Standard" -> `LEICASTA`), else from the file name; `MAP.TXT` in
the output folder lists which file came from which `.cube`.

The card rules are in the [install guide](https://hoangphi01.github.io/novax9/install.html#custom-luts): up to 16
`.S5L` and 16 `.CUB` in `A:\CUSTLUTS`, 8.3 names, `.CUB` 2 to 33 points and at most 2 MiB.

## Check

```sh
python3 test_vectors.py          # the Python tool still makes the vectors' bytes
node test_convert.mjs            # the web converter makes the same bytes (Node 18+)
```

Both print `205/205 vectors agree`. A change to either tool that moves a single byte fails here; if the change is
intended, the vectors are regenerated from the Python tool and both sides must agree again.

## Lightroom presets are approximate

Adobe does not publish the maths behind its sliders. `lr.py` follows what each control is meant to do (which tones
or hues it targets, which way it moves them) in a fixed order: white balance shift, exposure, tone (contrast, the
four tone zones, the parametric and point curves), HSL, black and white mix, colour grading / split toning,
saturation and vibrance. The result is close, not Lightroom pixel for pixel. Clarity, texture, dehaze, grain,
vignette, sharpening, noise reduction, lens corrections and camera / look profiles cannot be a colour LUT: they are
listed as warnings, never dropped silently. For an exact look, let Lightroom render a HALD CLUT image and turn that
into a `.cube`.

```sh
python3 -c "import lr; b,t,w = lr.preset_cube(open('My Look.xmp','rb').read(), 'My Look.xmp'); open(t+'.cube','wb').write(b); print(t, w)"
```

## Colours

Every table follows one colour convention, written up in
[CAPTURE-LUT-SPEC.md section 4.1](../../docs/CAPTURE-LUT-SPEC.md#41-which-channel-is-which---and-the-mirrored-colours-trap) -
including the asymmetric test that catches swapped Cb/Cr labels.

Licence: GPLv3 (this folder), except `s5l_slotmap.py` (MIT, LumiMod) and `cube2gx3.py` (NOVA's licence, not included).
