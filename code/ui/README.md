# NOVAX9 design tokens and the GX9 font bake (`code/ui/`)

The one table every NOVAX9 screen is drawn from, and the tool that bakes the GX9 fonts. NOVAX9 own code (GPLv3 or
later); the fonts are Barlow / Barlow Condensed under the SIL Open Font Licence (`fonts/OFL.txt`).

| File | What it is |
|---|---|
| `ui_tokens.py` | The design tokens: colours, spacing, layout sizes, the five text roles, the colour-wheel geometry. Writes the three files below (`--check` fails if they are stale). |
| `nova_style.h` | Generated: the tokens as C (`NC_*` colours, `NS_*` spacing, `NL_*` layout, `NF_*` font roles) - the header the GX9 payload includes. |
| `tokens.css` | Generated: the same tokens as CSS variables, for HTML mockups of a screen. |
| `UI_TOKENS.md` | Generated: the tokens as a readable table, with the rules every NOVAX9 screen follows. |
| `mkassets_gx9.py` | Bakes the GX9 font set (packed glyph records) into `out/gx9_assets.c` + `.h` (needs Pillow and fontTools). |
| `fontpack.h` | The packed font record format that the drawing code reads. |
| `fonts/` | Barlow and Barlow Condensed (SIL OFL 1.1). |

```sh
python3 code/ui/ui_tokens.py --check     # the committed outputs match the table
python3 code/ui/mkassets_gx9.py          # writes code/ui/out/ (not committed)
```

The outputs are byte for byte what the camera build uses, apart from comment headers. Comments mention NOVAX9's
private notes (`STYLE_RULE`, `docs/re/...`, `work/ui/...`); those are not public yet.

**Design and brand:** the code is GPL, but the NOVAX9 name, logo and visual identity are not (see `LICENSE`, "Design
and brand"). Use the tokens to learn from or to build your own look - a fork must use its own name and logo.
