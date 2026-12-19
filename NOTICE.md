# NOTICE - code in this repository that comes from NOVA

NOVAX9 is its own firmware for the LUMIX GX9, inspired by **NOVA** by frxncyyy. Most of NOVAX9 was written for the
GX9; a few files come from NOVA. Every such file says so in its first lines, and is listed here.

## Upstream: NOVA (frxncyyy/nova)

- Project: NOVA - https://github.com/frxncyyy/nova
- Licence: MIT License + Commons Clause License Condition v1.0 (free to use and share, **not for sale**)
- Licensor: frxncyyy

The files below keep NOVA's licence terms, not the GPL. Any copy must keep this notice and NOVA's licence.

| File in this repository | From NOVA | NOVAX9 changes |
|---|---|---|
| `code/colour/src/lutc.c`, `code/colour/src/lutc.h` | `developer/src/lutc.c`, `lutc.h` | none (identical) |
| `code/colour/src/plat.h` | `developer/src/plat.h` | the screen size can be set by the build |
| `code/colour/src/cube.c`, `code/colour/src/cube.h` | `developer/src/cube.c`, `cube.h` | the push parser between the `NOVAX9 addition` markers; NOVA's code is unchanged |

Tools that need NOVA's own `cube2gx3.py` (`tools/novalut/s5l.py` and its tests) do not ship it: download it from
NOVA (see `tools/novalut/README.md`).

## Everything else

The rest of the code here is NOVAX9's own, GPLv3 or later (see `LICENSE`), Copyright (C) 2026 hoangphi01 and the
NOVAX9 contributors. The NOVAX9 name, logo, artwork, photographs and the website's visual identity are not covered by
any of these licences (see `LICENSE`, "Design and brand").
