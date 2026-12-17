# tools/novalut - make custom LUT files for NOVAX9, and check the converter

The Python tool behind the [LUT converter](https://hoangphi01.github.io/novax9/pages/convert.html), plus the golden
vectors that keep the two in step. GX9 only (model MC282, NOVAX9 0.3.0 or later).

| File | What it is |
|---|---|
| `s5l.py` | The reference tool. `bake` a `.cube` into an `.S5L` (17 or 33 points), `cub` check and rename a `.cube` for the camera's `.CUB` path, `info` an `.S5L`, `to9` the 9x9x9 table the camera builds from a file. Writes 8.3 names the camera lists. |
| `s5l_slotmap.py` | A data table from [LumiMod/Luminol](https://github.com/LumiMod) (MIT, notice inside), so `.S5L` files also work on a Luminol S5. |
| `vectors.json.gz` | 165 golden cases: inline `.cube` files and the sets in [`luts/`](../../luts/), with the SHA-256 and 8.3 name of the expected output - or the fact that the camera refuses the file (35 cases). |
| `test_vectors.py` | Replays every case through `s5l.py`. Byte-identical or FAIL. |
| `test_convert.mjs` | Replays every case through the site's [`convert.js`](../../assets/js/convert.js). Byte-identical or FAIL. |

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

Both print `165/165 vectors agree`. A change to either tool that moves a single byte fails here; if the change is
intended, the vectors are regenerated from the Python tool and both sides must agree again.

## Colours

Every table follows one colour convention, written up in
[CAPTURE-LUT-SPEC.md section 4.1](../../docs/CAPTURE-LUT-SPEC.md#41-which-channel-is-which---and-the-mirrored-colours-trap) -
including the asymmetric test that catches swapped Cb/Cr labels.

Licence: GPLv3 (this folder), except `s5l_slotmap.py` (MIT, LumiMod) and `cube2gx3.py` (NOVA's licence, not included).
