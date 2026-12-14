# contrib/ - community reverse-engineering & patches

A home for work the community shares back: reverse-engineering notes, disassembly, proof-of-concept patches,
test results, and tools around the open problems. The current open work is the autofocus half-press stretch and the
film-menu freeze with some lenses (#5, #9), the **battery level** for the menu header (#11, pinned - a read-only
tester build is out) and the camera's own overlays showing over the menu - see the
[issue tracker](https://github.com/hoangphi01/novax9/issues). The solved saved-photo / capture-path bug stays a
good worked example of the method - see the "Where to start" map in
[../docs/DEVELOPER.md](../docs/DEVELOPER.md).

Colour looks (`.cube` LUT sets) have their own folder: [`../luts/`](../luts/).

## How to contribute code here

1. **Fork** this repo and make a branch.
2. Put your work in **`contrib/<your-github-handle>/`** - one folder per contributor, so nothing collides. Add a
   short `README.md` in your folder saying what it is, which camera/region/firmware you tested on, and how to use it.
3. Open a **pull request** into `main`. Describe what you found or changed and how you verified it.
4. Discuss on the issue your work addresses (the pinned help-wanted issues are the current focus); link your PR there.

## What is welcome

- **RE notes & disassembly** - address maps, call graphs, annotated findings on the develop/capture path.
- **Proof-of-concept patches** - e.g. a candidate capture-encode hook. Say exactly what it patches and the stock
  bytes it expects (keep the preimage-guard discipline so a wrong camera/region is a safe no-op, not a mis-patch).
- **Test results** - what you ran, on which body (region + firmware), what happened, pixel-verified where possible.
- **Tooling** - scripts that help others reproduce or measure.

## Ground rules

Read [SAFE_RULE.md &sect;5 "For contributors and testers"](../docs/SAFE_RULE.md#5-for-contributors-and-testers-keep-your-camera---and-others-safe)
before you flash or patch anything - it is the short list that keeps your camera and everyone else's safe.

- **GX9 only** (model MC282). Say which region build you tested (`MC282.upd` vs `MC282e.upd`) - the capture-path
  hook site may differ between regions.
- **Safety first.** Firmware/flash work can brick a camera. Do not post anything that makes bricking or recovery
  worse. The install/flash internals, the content key, and the full loader/payload source are intentionally not
  published here - please do not try to reconstruct or post key material or the flash hook.
- **Your own work, your own licence header is fine**, but by opening a PR you agree it can ship under the repo's
  licence. Credit stays with you (your folder, your name).
- Be kind and honest; this is a hobbyist, non-commercial project not affiliated with Panasonic.

Thank you - this project moves faster because people test on real hardware and share back.
