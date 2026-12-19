# NOVAX9 colour engine (`code/colour/`)

The C that builds every look NOVAX9 puts on a LUMIX GX9 (model MC282): the 9x9x9 look table, Strength, FINE-TUNE,
recipes and the colour wheel, the custom-LUT readers (`.CUB` and `.S5L`), and the packer that turns a table into the
GX9's own LUT-block format. These are the **same files the GX9 payload links**, published with a header that says
where each one comes from. They build and run on a computer; nothing here touches a camera.

This is the first part of the NOVAX9 source to open up (2026-12-20). The payload runtime - the hooks, the display, the
interface, the card loader - follows in a later release, after the 0.3.2 memory rework settles its layout.

## Where each file comes from

Every file starts with one of three headers. **NOVA** is [frxncyyy/nova](https://github.com/frxncyyy/nova), the GX80
project NOVAX9 is inspired by.

| File | Origin | Licence | What it does |
|---|---|---|---|
| `src/lutc.c`, `src/lutc.h` | **From NOVA, unchanged** | MIT + Commons Clause | The 9x9x9 YCbCr table: sampling, applying, Strength (`lut9_strength`), composing two tables |
| `src/plat.h` | **Based on NOVA** (screen size can be set by the build) | MIT + Commons Clause | Basic types and platform glue |
| `src/cube.c`, `src/cube.h` | **Based on NOVA** + a NOVAX9 block between `NOVAX9 addition` markers | MIT + Commons Clause | `.cube` to the 9x9x9 table; NOVAX9 added the push parser the GX9 card loader feeds in chunks, the BOM skip and the `#LUMIXPHOTOSTYLE` tag |
| `src/recipe.c`, `src/recipe.h` | **NOVAX9 own code** | GPLv3 or later | Recipes (WHEEL, HSL, CURVE, WB), the colour wheel and FINE-TUNE (Contrast, Highlight, Shadow, Saturation) |
| `src/s5l.c`, `src/s5l.h` | **NOVAX9 own code** | GPLv3 or later | The S5L1 custom-LUT reader (17 or 33 point, CRC-checked, read in chunks) |
| `src/lutnative.c`, `src/lutnative.h` | **NOVAX9 own code** | GPLv3 or later | The 9x9x9 table to and from the GX9's native LUT-block words (channel pairing and node order as in [CAPTURE-LUT-SPEC 4.1](../../docs/CAPTURE-LUT-SPEC.md)) |
| `test/recipe_host.c`, `test/run.sh` | **NOVAX9 own code** | GPLv3 or later | Host harness: identity recipe = exact copy, the 6-bit round trip, random recipes without a crash |

Tests in `tools/novalut/` (NOVAX9 own code): `test_s5l.py` (the C S5L reader against the Python tool, every chunk
size) and `test_cube_push.py` (the push parser builds the same table as NOVA's `cube_convert`, fails closed, reads a
last line without a newline). `nlut.py` reads and writes the NOVALUTS film-pack format.

## Run the checks

```sh
sh code/colour/test/run.sh                 # needs cc
python3 -I tools/novalut/test_s5l.py       # needs numpy, and NOVA's cube2gx3.py beside s5l.py (see tools/novalut/README.md)
python3 -I tools/novalut/test_cube_push.py
```

## Notes

- Code comments mention NOVAX9's private notes and simulator (`BLUEPRINT`, `CUSTLUTS-SPEC`, `gx9emu_*`, `RC` build
  names). Those are not public yet; the comments are left as they are so the code matches the camera build exactly.
  The public colour convention is [CAPTURE-LUT-SPEC section 4.1](../../docs/CAPTURE-LUT-SPEC.md).
- The NOVA files keep NOVA's licence (MIT + Commons Clause: free to use and share, not for sale). See
  [NOTICE.md](../../NOTICE.md). Everything marked NOVAX9 own code is GPLv3 or later, Copyright (C) 2026 hoangphi01
  and the NOVAX9 contributors.
- Never use this code to sell anything: NOVA's Commons Clause forbids it, and NOVAX9 is free.
