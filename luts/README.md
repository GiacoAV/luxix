# luts/ - community film looks

Colour looks shared by the community as `.cube` 3D LUTs. You do not need to reverse-engineer anything to help here:
if you can build a look in a colour tool, you can contribute it.

**In-camera status:** since **NOVAX9 0.3.0** these looks load on the GX9 through the camera's CUSTOM LUTS screen. They
also work in desktop editors (Lightroom, Capture One, DaVinci Resolve, Premiere).

**Load a set on your GX9 (0.3.0 and later):**
1. Make a folder called `CUSTLUTS` at the root of the SD card (FAT32), next to `GX9LDR.BIN`.

   The easiest way to prepare a set: the [LUT converter](https://hoangphi01.github.io/novax9/pages/convert.html) gives
   each file an 8-letter name and sets its full title, in your browser (nothing is uploaded). The same tool runs on
   the command line as [`tools/novalut/s5l.py`](../tools/novalut/).
2. Copy the `.cube` files you want into it and **rename each one to at most 8 letters or digits with the ending
   `.CUB`** - for example `Leica_Classic_Color.cube` -> `LEICACC.CUB`, `Ricoh_Kodak_Chrome.cube` -> `RKCHROME.CUB`.
   The camera skips longer names and the four-letter `.cube` ending.
3. Up to 16 `.CUB` files (plus 16 `.S5L`), 2 to 33 points. Every set below is 33-point, so it fits.
4. Put the card back and open **HOME -> CUSTOM LUTS**. Each look shows the `TITLE` line from inside its file (for
   example "Leica Classic Color"; a long title is shortened to fit), so the author's name for the look stays.

The full rules are in the [install guide](https://hoangphi01.github.io/novax9/install.html#custom-luts).

## The sets

| Set | Author | Looks | Notes |
|---|---|---|---|
| [ricoh-street/](zctorbuildsthing/ricoh-street/) | @zctorbuildsthing | Kodak Chrome, Color Film, Royal Supra, Natural Negative, Xpro Teal | Approximates the Ricoh GR "Street Collection" recipes published by ricohrecipes.com ([#13](https://github.com/hoangphi01/novax9/pull/13)) |
| [leica/](zctorbuildsthing/leica/) | @zctorbuildsthing | Classic Color, Standard, Monochrom | An original homage to the Leica look, not derived from any Leica file ([#13](https://github.com/hoangphi01/novax9/pull/13)) |

Brand and film names describe the look being evoked. The sets are not affiliated with or endorsed by those companies.

## How to add a set

1. Fork this repo, then put your work in **`luts/<your-github-handle>/<set-name>/`** - one folder per contributor,
   so the credit stays with you.
2. Use standard **`.cube`** files in **sRGB**, `LUT_3D_SIZE` 17 or 33 (65-point files cannot load in the camera), with
   values from 0 to 1, and a `TITLE "..."` line that names the look - the camera shows that title.
3. Add a short **`README.md`** to the set: what each look is meant to do, what a 3D LUT cannot carry (grain,
   sharpening, vignetting), where the idea came from, and credit to any published recipe you followed.
4. Optional but welcome: the generator you used and a `preview.png` (a grey ramp plus a few colour patches), so others
   can check and tweak the look.
5. Open a pull request into `main` and say how you checked the looks.

**Only share what is yours to share.** Original work, or a look you built yourself from a published recipe (credited).
Never re-upload LUTs from paid or licensed packs, or files copied from a camera maker's software. By opening a PR you
agree the files ship under the repo's licence (GPLv3), with your name on your folder.

Not a LUT person? You can still suggest a film or a look in an issue - a short, concrete description is enough.
