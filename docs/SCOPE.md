# Scope - what NOVAX9 is, and what it takes on

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

NOVAX9 brings film looks to the Panasonic LUMIX **GX9** (DC-GX9, sold in Japan as the DC-GX7MK3, model MC282): live
in the viewfinder and on the rear screen, and in every saved JPEG. It is free, open, and built to stay reversible -
take the SD card out and the camera is a stock GX9 again. This page says what fits that aim and what does not, so ideas
and pull requests land in the right place. Ideas are welcome in
[Discussions - Ideas](https://github.com/hoangphi01/novax9/discussions/categories/ideas).

## The principles every change keeps

- **Safety first.** Nothing ships that has not passed the simulator checks and a test on a real GX9; the parts of the
  camera that can crash it are never written (see [SAFE_RULE.md](SAFE_RULE.md) and the site's Safety page).
- **Card out = stock.** NOVAX9 loads from the card; it never changes how the camera behaves without it.
- **Read-only for now.** NOVAX9 does not write to the card or to the camera's settings. Saving to the card comes
  later, only after its own safety programme.
- **GX9 only.** Every build is tested on a GX9 before release; a body we cannot test is a body we cannot ship for.
- **Fits the camera.** The payload has a fixed memory ceiling; a feature that does not fit, or slows live view, waits.

## In scope

- **Film looks and colour:** the built-in films, custom LUTs (.CUB / .S5L), recipes, strength, and their quality.
- **Live-view experience:** the quick switch, the status chip, menus that open cleanly on the LCD and in the EVF.
- **The saved photo:** the look in every JPEG, matching what live view shows.
- **Fixes for real reports:** freezes, stretch or flicker with a given lens, start-up or restart problems.
- **Install and recovery:** clearer steps, safer checks, better tools (the LUT converter, the policy tool).
- **Languages:** the site in more languages now; the camera menu in more languages as memory allows.
- **Open tooling and documentation:** what helps others build safely on the GX9.

## Out of scope (for now)

- **Other cameras.** GX80 / GX85 / GX7 Mark II owners: use the original [NOVA by frxncyyy](https://github.com/frxncyyy/nova).
  Ports to other bodies (for example the LX100 II) belong in their own project; we gladly link to them.
- **Writing to the card or to camera settings** before the card-saving safety programme is done.
- **Anything that needs a firmware key we would have to hand out**, or turnkey patching tools that could brick a camera.
- **Features that only work by risking the hardware** (for example writing display or stabiliser registers).

Not sure where an idea fits? Ask in Discussions; a clear "not now" is also an answer.
