# luts/ - community film looks

Colour looks shared by the community as `.cube` 3D LUTs. You do not need to reverse-engineer anything to help here:
if you can build a look in a colour tool, you can contribute it.

**In-camera status:** NOVAX9 0.2.0 cannot load your own `.cube` files on the GX9 yet. The looks here work today in
desktop editors (Lightroom, Capture One, DaVinci Resolve, Premiere). We plan to convert selected sets into the
camera's film library after they have been checked on a real GX9, with the author credited in the menu. There is no
date for that yet; this page will say when it happens.

## The sets

| Set | Author | Looks | Notes |
|---|---|---|---|
| [ricoh-street/](zctorbuildsthing/ricoh-street/) | @zctorbuildsthing | Kodak Chrome, Color Film, Royal Supra, Natural Negative, Xpro Teal | Approximates the Ricoh GR "Street Collection" recipes published by ricohrecipes.com ([#13](https://github.com/hoangphi01/novax9/pull/13)) |
| [leica/](zctorbuildsthing/leica/) | @zctorbuildsthing | Classic Color, Standard, Monochrom | An original homage to the Leica look, not derived from any Leica file ([#13](https://github.com/hoangphi01/novax9/pull/13)) |

Brand and film names describe the look being evoked. The sets are not affiliated with or endorsed by those companies.

## How to add a set

1. Fork this repo, then put your work in **`luts/<your-github-handle>/<set-name>/`** - one folder per contributor,
   so the credit stays with you.
2. Use standard **`.cube`** files in **sRGB**, `LUT_3D_SIZE` 17, 33 or 65, with values from 0 to 1.
3. Add a short **`README.md`** to the set: what each look is meant to do, what a 3D LUT cannot carry (grain,
   sharpening, vignetting), where the idea came from, and credit to any published recipe you followed.
4. Optional but welcome: the generator you used and a `preview.png` (a grey ramp plus a few colour patches), so others
   can check and tweak the look.
5. Open a pull request into `main` and say how you checked the looks.

**Only share what is yours to share.** Original work, or a look you built yourself from a published recipe (credited).
Never re-upload LUTs from paid or licensed packs, or files copied from a camera maker's software. By opening a PR you
agree the files ship under the repo's licence (MIT with the Commons Clause), with your name on your folder.

Not a LUT person? You can still suggest a film or a look in an issue - a short, concrete description is enough.
