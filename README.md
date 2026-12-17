<p align="center">
  <img alt="NOVAX9 - Custom Firmware for LUMIX GX9" src="assets/img/banner.png" width="820">
</p>

<h3 align="center">The <b>FIRST</b> working custom firmware for the Panasonic LUMIX GX9: film looks, Real-Time LUTs and a film menu, live in the viewfinder</h3>

<p align="center"><b>[PUBLIC VERSION]</b> · landing page: <a href="https://hoangphi01.github.io/novax9/">hoangphi01.github.io/novax9</a></p>

<p align="center">
  <img alt="For GX9 / GX7 Mark III (model MC282)" src="https://img.shields.io/badge/for-GX9%20%2F%20GX7%20Mark%20III%20(MC282)-FEB518?style=flat-square">
  <img alt="Latest release: 0.3.0" src="https://img.shields.io/badge/latest-0.3.0-3fae6e?style=flat-square">
  <img alt="Stable release: 0.2.3" src="https://img.shields.io/badge/stable-0.2.3-3fb950?style=flat-square">
  <img alt="Released 17 Dec 2026" src="https://img.shields.io/badge/released-17%20Dec%202026-c98a52?style=flat-square">
  <img alt="Inspired by NOVA by frxncyyy" src="https://img.shields.io/badge/inspired%20by-NOVA%20by%20frxncyyy-blueviolet?style=flat-square">
  <img alt="Licence: GPLv3" src="https://img.shields.io/badge/licence-GPLv3-blue?style=flat-square">
</p>

---

> **NOVAX9 0.3.0 is out** - the major update: your own LUTs from the card (`A:\CUSTLUTS`), a quick switch in live
> view (hold AF/AE LOCK), up to 10 favorites, colour recipes, a strength for every look and a SETTINGS screen. It is a
> card-only update for 0.1.x and 0.2.x (replace `GX9LDR.BIN`, then cold boot); a fresh install still flashes the
> firmware once (see the install guide). **0.2.3 stays the stable version** - if 0.3.0 gives you trouble, come back
> to it.
> **[Download 0.3.0 from the releases page](https://github.com/hoangphi01/novax9/releases/tag/v0.3.0)** and follow the
> **[install guide](https://hoangphi01.github.io/novax9/install.html)**. This repo is the public landing site plus the
> released binaries and the one-time unlock tool. NOVAX9 will be fully open-sourced; it opens up in stages for
> safety - the GX9 is far harder and riskier to modify than the GX80, so the proven install path comes first and
> more follows with each release.

## What's new

A short daily log of what's happening (updated as we go). Full history:
[Changelog](https://hoangphi01.github.io/novax9/changelog.html) ·
[Known issues](https://hoangphi01.github.io/novax9/pages/limitations.html).

- **2026-12-17 - [0.3.0 released](https://github.com/hoangphi01/novax9/releases/tag/v0.3.0): your own looks, one press away.** CUSTOM LUTS: up to 16 `.S5L` +
  16 `.CUB` files from a `CUSTLUTS` folder on the card, names of at most 8 letters (rename `.cube` to `.CUB`), each
  shown by its title, on live view and saved photos. A quick switch in live view: hold AF/AE LOCK, the rear dial
  changes the look, the front dial its strength. FAVORITES (up to 10), RECIPES (wheel, HSL, curve, WB), a strength
  for every look (the HOME bar), and SETTINGS (chip and quick switch on/off, reset). Opening the menu from the quick
  switch shows no camera menu in between. Everything you change lives in memory - 0.3.0 never writes to the card
  ([how 0.3.0 protects your camera](https://hoangphi01.github.io/novax9/pages/safety.html#v030)). Card-only;
  **0.2.3 stays the stable version**. See the [changelog](https://hoangphi01.github.io/novax9/changelog.html).
- **2026-12-16 - [0.2.3 (Stable) released](https://github.com/hoangphi01/novax9/releases/tag/v0.2.3): the menu opens
  instantly, and the screen stays steady.** Holding DISP opens NOVAX9 straight away and closing goes straight back to
  live view - the camera's own menu no longer shows in between. Moving around the menu no longer dims or flickers the
  rear screen in bright light (Monitor Luminance AUTO). Films far down the list apply as fast as the first ones. The
  battery icon shows the real charge ([#11](https://github.com/hoangphi01/novax9/issues/11)). Power off and on with
  the menu open returns to a clean live view ([#7](https://github.com/hoangphi01/novax9/issues/7)). New About page
  (HOME, last tile). Known: with an autofocus lens on the rear screen the camera's menu may still show for a moment
  on open. Card-only. Marked **stable**: the version to come back to. Thanks to @Muyky, @FuchaZ and @xwx-maker. See
  the [changelog](https://hoangphi01.github.io/novax9/changelog.html).
- **2026-12-15 - [0.2.2 released](https://github.com/hoangphi01/novax9/releases/tag/v0.2.2): a clean menu.** The
  camera's own AF frame corners and DISP overlays such as the level gauge and the histogram no longer show on top of the
  NOVAX9 menu, in every DISP mode. When you hold DISP the camera's own menu shows for a moment before NOVAX9 opens, and
  again for a moment when you close it - that is normal. Opened from the camera's menu, Photo Style or the control
  panel, NOVAX9 opens right there and closes back to that screen. Fixed: opening the menu from the control panel and
  closing it could leave a garbled screen. Card-only (replace `GX9LDR.BIN`; `NOVALUTS.BIN` is unchanged). Thanks to
  @plasmasd for the full 0.2.1 test report and the histogram case ([#15](https://github.com/hoangphi01/novax9/issues/15))
  and @Ameridru for the handheld stretch data ([#5](https://github.com/hoangphi01/novax9/issues/5)). See the
  [changelog](https://hoangphi01.github.io/novax9/changelog.html).
- **2026-12-14 - [0.2.1 released](https://github.com/hoangphi01/novax9/releases/tag/v0.2.1): menu redraw 2.4x
  faster.** Each move in the film menu takes 2.4x less work to draw, with exactly the same pixels, so quick presses no
  longer get lost. New navigation: the arrows stay inside the grid and carry on into the neighbouring tab at the edges,
  either dial changes the tab (each tab remembers your place), a half-press of the shutter goes straight back to live
  view, holding Q.MENU (trash) closes from any screen, and holding DISP reopens where you left. Fixed: a brief glitch
  when opening the menu right after switching on, and every power-on is now marked as new, so the camera always reloads
  the film you pick for the saved photo ([#12](https://github.com/hoangphi01/novax9/issues/12) - tested fine on 0.2.0
  too). Card-only (replace `GX9LDR.BIN`; `NOVALUTS.BIN` is unchanged). Thanks to @kaweewattt and @angelevil-code. See
  the [changelog](https://hoangphi01.github.io/novax9/changelog.html).
- **2026-12-13 (evening) - the first community film looks.** @zctorbuildsthing contributed two `.cube` LUT sets:
  five looks after the Ricoh GR "Street Collection" recipes and three Leica-style looks
  ([#13](https://github.com/hoangphi01/novax9/pull/13)). They now live in the new [`luts/`](luts/) folder, open to anyone
  who builds looks. They work in desktop editors today; NOVAX9 cannot load your own `.cube` files in-camera yet.
- **2026-12-13 (later) - three ways to help, no reverse-engineering needed.** A read-only tester build,
  [0.2.0BATT](https://github.com/hoangphi01/novax9/releases/tag/v0.2.0-batt), shows where the camera may keep its
  battery level - photos with a full and a nearly empty battery finish the menu's battery icon
  ([#11](https://github.com/hoangphi01/novax9/issues/11)). A restart test for saved photos is open on 0.2.0
  ([#12](https://github.com/hoangphi01/novax9/issues/12)), and the autofocus stretch now looks independent of the film
  look - retests on 0.2.0 help ([#5](https://github.com/hoangphi01/novax9/issues/5)). New on the page: saved-photo
  results by @JimiZhou, and the third batch of [field notes](docs/IMPORTANT_NOTICE.md).
- **2026-12-13 - [0.2.0 released](https://github.com/hoangphi01/novax9/releases/tag/v0.2.0): a completely new
  interface.** The film menu is redesigned - hold DISP for a HOME screen with the active look, then a FILMS shelf of
  film-box flaps (brand, name, ISO) in six tabs, with the selected film's process and description at the bottom;
  larger, clearer type and true shapes on the rear screen and in the viewfinder. Fixed: bringing your eye to the
  viewfinder no longer loses the view (a regression since 0.1.2), and autofocus half-press no longer freezes the camera
  (tester-confirmed on 0.1.3FIXFREEZE). Switching off with the menu open and straight back on should no longer leave the
  menu frozen under white stripes ([#7](https://github.com/hoangphi01/novax9/issues/7)) - please report if you still
  see it. Still open: the camera's focus-frame corners and DISP overlays can show over the menu (cosmetic), and some
  Olympus lenses can still freeze the menu or stretch live view ([#9](https://github.com/hoangphi01/novax9/issues/9),
  [#5](https://github.com/hoangphi01/novax9/issues/5)). Card-only (replace `GX9LDR.BIN`; `NOVALUTS.BIN` is unchanged).
  Thanks to @kaweewattt, @Ameridru, @zctorbuildsthing and @JimiZhou. See the
  [changelog](https://hoangphi01.github.io/novax9/changelog.html).
- **2026-12-11 - [0.1.3 released](https://github.com/hoangphi01/novax9/releases/tag/v0.1.3): the film look now saves to
  your photos.** The saved-photo bug - saved JPEGs not carrying the look, and freezing on the first film after a switch
  - is fixed and verified on real hardware; the occasional garbled frame on a quick switch is gone too. Card-only
  update (replace `GX9LDR.BIN`, no re-flash). It took ~25 card builds and ~8 abandoned directions; the fix converged
  with hardware-verified findings from @Muyky and @FuchaZ. See the [changelog](https://hoangphi01.github.io/novax9/changelog.html).
- **2026-12-11** - Acknowledged the saved-photo / on-screen-review colour issue and added a temporary workaround to the
  install guide (turn the camera off and on before shooting a new film). Opened the colour/capture-path
  reverse-engineering so contributors can help: a "where to start" map in
  [docs/DEVELOPER.md](docs/DEVELOPER.md), the help-wanted issues
  [#4](https://github.com/hoangphi01/novax9/issues/4) and [#5](https://github.com/hoangphi01/novax9/issues/5), a
  [`contrib/`](contrib/) folder for PRs, and the original [GX80 NOVA source](https://github.com/frxncyyy/nova) as a
  reference. Huge thanks to @zctorbuildsthing, @JimiZhou, @Muyky and @FuchaZ - the saved-JPEG fix is closing in (a
  shared "change-detection signature" finding, independently confirmed on real hardware). Later the same day:
  published the **install/boot loader map** (how the flashed firmware runs the engine from the SD card every boot -
  NOVAX9's persistence design, and the first *persistent* custom firmware for the GX9) in
  [docs/DEVELOPER.md](docs/DEVELOPER.md#how-novax9-loads), a public capture-path [`code/`](code/) skeleton, and the
  first batch of build field notes in [IMPORTANT_NOTICE.md](docs/IMPORTANT_NOTICE.md); and folded in @Muyky's and
  @FuchaZ's hardware-verified findings (one capture funnel, the full-channel apply flag, an SMP-safe cache, and a
  playback guard), crediting the fellow GX9 reverse-engineers.
- **2026-12-10** - Public launch: v0.1.0, then two card-only fixes v0.1.1 / v0.1.2 (film look restored). First
  community issues and hardware testers.
- **2026-12-09** - Announced.

## Running on a real GX9

Not a mock-up - NOVAX9 live on an actual LUMIX GX9: the 0.2.0 film menu, a film applied in live view, and saved photos graded in the camera.

<p align="center">
  <img alt="NOVAX9 0.2.0 FILMS shelf on a real LUMIX GX9 (COLOUR tab, a grid of Kodak and Fujifilm film boxes)" src="demo/gx9-v020-film-grid.jpg" width="48%">
  <img alt="NOVAX9 live view on a real LUMIX GX9 with the Portra 800 film applied" src="demo/gx9-liveview-portra800.jpg" width="48%">
</p>

<p align="center"><sub>Photographed on a real GX9 (model MC282). The look is applied live in the camera, not in post.
Also on the GX9: <a href="demo/gx9-v020-home.jpg">the 0.2.0 HOME screen</a> · previous menu (0.1.x): <a href="demo/gx9-film-menu.jpg">the old list-style film menu</a>.</sub></p>

<p align="center">
  <img alt="Four saved JPEGs of the same scene graded in the camera by NOVAX9: Ultramax 400, Gold 200, Classic Negative and BW400CN" src="demo/gx9-jimizhou-four-films.jpg" width="80%">
</p>

<p align="center"><sub><b>Saved photos, straight out of the camera:</b> Ultramax 400 / Gold 200 / Classic Negative / BW400CN, graded in
the camera (NOVAX9 0.1.3, China-market GX9). Photos: <a href="https://github.com/JimiZhou">@JimiZhou</a> -
<a href="https://github.com/hoangphi01/novax9/issues/2#issuecomment-7648802418">original test</a>.</sub></p>

> [!IMPORTANT]
> **Must read before any firmware or service-mode work: [IMPORTANT_NOTICE.md](docs/IMPORTANT_NOTICE.md)** - the
> safety notice, plus the first of our shared field notes (GX9 service mode).

> [!WARNING]
> **This project is ONLY for the Panasonic Lumix GX9** (also sold as the Japanese **GX7 Mark III**;
> internal model code **`MC282`**).
>
> - **Do NOT install this on a GX80 / GX85 / GX7 Mark II** (model `MC262`). For those cameras use the
>   original project: **[frxncyyy/nova](https://github.com/frxncyyy/nova)**.
> - The **original GX80 NOVA does NOT work on the GX9**, and this GX9 work does not run on the GX80 family.
>   The firmwares are different builds; installing the wrong one can harm the camera.
> - Always check your camera's model before doing anything here.

> [!CAUTION]
> **`GX9__V15.bin` is NOT Panasonic's stock firmware** - it is the modified NOVAX9 build. You must **set the
> policy first** (the one-time unlock, Step 3 of the install guide) before you flash it; flashing it on a camera
> that has not been unlocked can fail or throw an error. Always do the steps in order - unlock, then flash. The
> filename has two underscores (`GX9__V15.bin`) - Panasonic's exact format, type it exactly.

> [!NOTE]
> **0.3.0 (latest) runs on a real GX9; 0.2.3 stays the stable version.** A card-side payload applies real film /
> Real-Time LUTs to live view and saved photos on every cold boot, with a full-screen film menu (a HOME screen with the
> active look, and a FILMS shelf of film boxes in 6 tabs), a live-view film-name chip, a status-bar clock, a real
> battery level and an About page. New in 0.3.0: your own LUTs (CUSTOM LUTS), a quick switch in live view (hold
> AF/AE LOCK), favorites, colour recipes, a strength for every look, and settings. With an autofocus lens the camera's
> menu may still show for a moment on open. Card out = stock GX9.
> This is an **experimental pre-release** - read the install guide fully; a firmware flash can brick a camera.

## Status (updated 2026-12-17)

What works today and what is next. (Feature-level; the project opens up in stages for safety - the GX9 is far riskier to modify than the GX80.)

| Area | Status | Notes |
|---|---|---|
| Flash + recovery | ![done](https://img.shields.io/badge/done-3fb950?style=flat-square) | One-time firmware flash; card-out = stock; reboot-loop recovery |
| Runs from the SD card | ![done](https://img.shields.io/badge/done-3fb950?style=flat-square) | Loads every cold boot; remove the card for a stock GX9 |
| Real film LUTs | ![done](https://img.shields.io/badge/done-3fb950?style=flat-square) | 96 film stocks applied live to the image |
| On-screen film menu | ![2.4x faster in 0.2.1](https://img.shields.io/badge/2.4x_faster-0.2.1-3fae6e?style=flat-square) | Redraws 2.4x faster since 0.2.1. Redesigned in 0.2.0: HOME screen + FILMS shelf of film boxes (brand, name, ISO), 6 tabs, process + description line; larger type, true shapes on both screens |
| Live-view film chip | ![done](https://img.shields.io/badge/done-3fb950?style=flat-square) | Shows the active film's name over live view |
| Film look on **saved photos** | ![fixed in 0.1.3](https://img.shields.io/badge/fixed-0.1.3-3fae6e?style=flat-square) | **Fixed in 0.1.3**, verified on hardware - saved JPEGs carry the film and track a switch. The reverse-engineering (now a reference map) is in [docs/DEVELOPER.md](docs/DEVELOPER.md) and [CAPTURE-LUT-SPEC.md](docs/CAPTURE-LUT-SPEC.md). |
| Viewfinder (EVF) view | ![fixed in 0.2.0](https://img.shields.io/badge/fixed-0.2.0-3fae6e?style=flat-square) | Bringing your eye to the viewfinder no longer loses the view (regression since 0.1.2) |
| Freeze on autofocus half-press | ![fixed in 0.2.0](https://img.shields.io/badge/fixed-0.2.0-3fae6e?style=flat-square) | Tester-confirmed on 0.1.3FIXFREEZE; included in 0.2.0 |
| Menu frozen under white stripes after a quick off/on ([#7](https://github.com/hoangphi01/novax9/issues/7)) | ![fixed in 0.2.3](https://img.shields.io/badge/fixed-0.2.3-3fae6e?style=flat-square) | 0.2.3 detects every new power-on: switching off and on with the menu open returns to a clean live view (verified on hardware) |
| Olympus lenses: menu freeze / AF stretch ([#9](https://github.com/hoangphi01/novax9/issues/9), [#5](https://github.com/hoangphi01/novax9/issues/5)) | ![open](https://img.shields.io/badge/open-6b7280?style=flat-square) | Still open; recovery: power off, or battery + card out together for ~20 s. Lens reports help; the stretch also happens with no film selected, and a new report shows it with the Panasonic Leica 12-60mm mostly when handheld, so retests on 0.3.0 help most |
| Film look after a restart without changing film ([#12](https://github.com/hoangphi01/novax9/issues/12)) | ![fixed in 0.2.1](https://img.shields.io/badge/fixed-0.2.1-3fae6e?style=flat-square) | Tested fine on 0.2.0; 0.2.1 marks every power-on as new, so the camera always reloads the film you pick |
| A quick button press in the menu is sometimes ignored | ![improved in 0.2.1](https://img.shields.io/badge/improved-0.2.1-c98a52?style=flat-square) | The camera does not read the buttons while the menu redraws; 0.2.1 redraws 2.4x faster so it is much rarer. If a press is missed, press again or a little slower |
| Films far down the list take a little longer to apply | ![fixed in 0.2.3](https://img.shields.io/badge/fixed-0.2.3-3fae6e?style=flat-square) | Was up to about 0.6 s longer from the later tabs; 0.2.3 jumps straight to the film |
| Some film descriptions are cut short | ![open](https://img.shields.io/badge/open-6b7280?style=flat-square) | Cosmetic; longer descriptions end in "..." on the film screen |
| Glitch when opening the menu right after switching on | ![fixed in 0.2.1](https://img.shields.io/badge/fixed-0.2.1-3fae6e?style=flat-square) | NOVAX9 now waits until the screen is ready before drawing the menu |
| Status-bar clock | ![done](https://img.shields.io/badge/done-3fb950?style=flat-square) | Real time |
| Button input | ![new controls in 0.2.1](https://img.shields.io/badge/new_controls-0.2.1-3fae6e?style=flat-square) | Hold DISP opens HOME (and reopens where you left); SET opens the film shelf; arrows browse the grid and carry on into the next tab at the edges; either dial changes the tab; SET applies; half-press or hold Q.MENU (trash) closes; a short Q.MENU press goes back one step |
| Battery in the status bar ([#11](https://github.com/hoangphi01/novax9/issues/11)) | ![fixed in 0.2.3](https://img.shields.io/badge/fixed-0.2.3-3fae6e?style=flat-square) | Follows the camera's real charge, percentage on HOME, red at 20 % or less. Checked with a full battery; low-battery reports welcome |
| Focus frame, level gauge and histogram over the menu ([#15](https://github.com/hoangphi01/novax9/issues/15)) | ![fixed in 0.2.2](https://img.shields.io/badge/fixed-0.2.2-3fae6e?style=flat-square) | No longer drawn over the NOVAX9 menu in any DISP mode |
| Camera menu showing for a moment as NOVAX9 opens and closes | ![fixed in 0.2.3](https://img.shields.io/badge/fixed-0.2.3-3fae6e?style=flat-square) | Since 0.2.3 NOVAX9 opens and closes with nothing in between. With an autofocus lens on the rear screen the camera's menu may still show for a moment on open (known issue) |
| Rear screen dims or flickers while moving in the menu (bright light, Monitor Luminance AUTO) | ![fixed in 0.2.3](https://img.shields.io/badge/fixed-0.2.3-3fae6e?style=flat-square) | The screen stays steady (verified on hardware) |
| About page | ![new in 0.2.3](https://img.shields.io/badge/new-0.2.3-3fae6e?style=flat-square) | HOME, last tile: version and build date, camera firmware, film pack, credits, support |
| Garbled screen after using the menu from the control panel | ![fixed in 0.2.2](https://img.shields.io/badge/fixed-0.2.2-3fae6e?style=flat-square) | Opening and closing NOVAX9 from the control panel now leaves the screen clean |
| Your own LUTs (CUSTOM LUTS) | ![new in 0.3.0](https://img.shields.io/badge/new-0.3.0-3fae6e?style=flat-square) | Up to 16 `.S5L` + 16 `.CUB` from `A:\CUSTLUTS`, names of at most 8 letters (rename `.cube` to `.CUB`), 2-33 points, shown by their title; live view and saved photos |
| Quick switch in live view | ![new in 0.3.0](https://img.shields.io/badge/new-0.3.0-3fae6e?style=flat-square) | Hold AF/AE LOCK: rear dial / Left-Right change the look, front dial the strength; SET or half-press keeps, Q.MENU puts back. A short press stays the camera's AF/AE LOCK |
| Favorites | ![new in 0.3.0](https://img.shields.io/badge/new-0.3.0-3fae6e?style=flat-square) | Up to 10 films and custom LUTs (hold SET); the quick switch steps through them |
| Strength for every look | ![new in 0.3.0](https://img.shields.io/badge/new-0.3.0-3fae6e?style=flat-square) | Each look keeps its own strength, 10 % steps; the HOME bar is the strength of the look in use; LUT ON / LUT OFF pill |
| Settings | ![new in 0.3.0](https://img.shields.io/badge/new-0.3.0-3fae6e?style=flat-square) | Status chip On/Off, quick switch On/Off (gives AF/AE LOCK back), reset; Language arrives in 0.3.1 |
| Camera menu showing for a moment when opening the menu from the quick switch | ![fixed in 0.3.0](https://img.shields.io/badge/fixed-0.3.0-3fae6e?style=flat-square) | One way into the menu: DISP or Down from the quick switch opens with nothing in between |
| Favorites, recipes and settings kept over a battery pull | ![planned](https://img.shields.io/badge/planned-6b7280?style=flat-square) | 0.3.0 keeps them in memory only (kept over the power switch); saving to the card comes with its own safety checks |
| Colour recipes | ![new in 0.3.0](https://img.shields.io/badge/new-0.3.0-3fae6e?style=flat-square) | Up to 3 recipes on a look: WHEEL (12 hues), HSL (8 colours), CURVE (RGB/R/G/B), WB (warmth/tint); live view and saved photos |
| Next - 0.3.1 | ![next](https://img.shields.io/badge/next-0.3.1-c98a52?style=flat-square) | Film DETAIL screen + FINE-TUNE (contrast/highlight/shadow/saturation) + Language |
| V-Log capture + more LUTs | ![planned](https://img.shields.io/badge/planned-6b7280?style=flat-square) | |
| Cinema video (open gate, 4K, bitrate) | ![planned](https://img.shields.io/badge/planned-6b7280?style=flat-square) | |
| S9-style menu + touch | ![planned](https://img.shields.io/badge/planned-6b7280?style=flat-square) | |

> **Saved-photo grade - FIXED in 0.1.3.** The one hard bug (the film look reached live view but not the saved JPEG,
> and froze on the first film after a switch) is fixed and verified on hardware. The colour/capture-path
> reverse-engineering - the mapped addresses, the pipeline, every dead end, and the solution - is kept as a reference
> in [docs/DEVELOPER.md](docs/DEVELOPER.md#the-saved-photo-capture-path-bug---fixed-in-013-kept-as-a-reference-map)
> and written up as [CAPTURE-LUT-SPEC.md](docs/CAPTURE-LUT-SPEC.md) for anyone bringing film looks to another Panasonic body. (The
> install/flash internals, the content key, and the full loader source stay private - they carry brick/safety risk.)

## Download & install

> [!CAUTION]
> **Only one `.bin` set on the card at a time.** The NOVAX9 loader runs exactly one card payload, `a:\GX9LDR.BIN`,
> and other GX9 projects now ship their own `GX9LDR.BIN` (with companion files such as `NOVALUTS.BIN` or
> `NOVAUI.BIN`) for the same loader. Keep only one project's files on the card. To switch, delete the old set
> completely (leftover companion files can be picked up by the other payload), copy the new set from one release,
> then do a **cold boot** (battery out and back in): a soft power-off can keep the previous payload running from RAM.
> Never mix files from two packages. Developers: the payload contract is in
> [GX9-MAPPING.md - the GXLD header](docs/GX9-MAPPING.md#the-gxld-card-payload-header).

1. **Download** - the one-time firmware `GX9__V15.bin` and the unlock tool `gx9_setpolicy.py` from
   **[0.1.0](https://github.com/hoangphi01/novax9/releases/tag/v0.1.0)**, and the latest card files `GX9LDR.BIN` +
   `NOVALUTS.BIN` from **[0.3.0, the latest](https://github.com/hoangphi01/novax9/releases/tag/v0.3.0)**, or **[0.2.3, the stable version](https://github.com/hoangphi01/novax9/releases/tag/v0.2.3)**
   to roll back (each release has its own `SHA256SUMS`). Already installed? Just replace `GX9LDR.BIN` - no re-flash.
2. Read the **[install guide](https://hoangphi01.github.io/novax9/install.html)** fully, then:
   back up, run the one-time unlock, flash the firmware (it shows as **Ver 1.6**), copy the card files, cold boot.
3. Verify each file against `SHA256SUMS`. **GX9 only** (MC282, firmware 1.5). Full battery; never interrupt the flash.
   Card out = stock, any time.
4. **One project per card.** Several GX9 mods (some built on NOVAX9's own loader) use the same card file names
   `GX9LDR.BIN` / `NOVALUTS.BIN`; files from different packages mixed on one card can restart-loop the camera. Keep only
   one package's files on the card, use the files from the NOVAX9 releases (checked against `SHA256SUMS`), and remove the
   other package's files before switching, then cold boot (for a different firmware, uninstall NOVAX9 first). See the
   caution box above.

### The install flow

```mermaid
flowchart TD
    A["Check camera<br/>GX9 / MC282, firmware 1.5"] --> B["Back up<br/>save factory settings to the card"]
    B --> C["Unlock (one-time)<br/>set the policy via the on-card service menu"]
    C --> D["Flash NOVAX9 firmware<br/>GX9__V15.bin - shows as Ver 1.6"]
    D --> E["Copy card files<br/>runtime + film pack to a FAT32 SD"]
    E --> F["Cold boot<br/>battery out and back in"]
    F --> G(["Film look live in view<br/>hold DISP for the film menu"])
    G -. "card out" .-> H["Stock GX9 again"]
    C:::once
    D:::once
    classDef once fill:#3a2d1b,stroke:#feb518,color:#fff;
```

The two amber steps - **Unlock** and **Flash** - are the irreversible ones; do them on a full battery and never
interrupt them. Everything else (the card files, the look) is reversible: card out = stock. The same flow, as an
editable draw.io diagram, is in [docs/install-flow.drawio](docs/install-flow.drawio).

> [!WARNING]
> Modifying firmware carries risk and can brick a camera. NOVAX9 is experimental, GX9 only, and not affiliated
> with or endorsed by Panasonic. No warranty - use at your own risk.

## What this is

NOVAX9 is its own film-look firmware for the LUMIX **GX9** - inspired by **NOVA** for the GX80 (film simulations,
Real-Time LUTs and extra video/exposure tools), and built on public GX9 research shared by the community:
[flickering-star](https://github.com/flickering-star/lumix-firmware-research), [@Muyky](https://github.com/Muyky),
[@FuchaZ](https://github.com/FuchaZ), [@xwx-maker](https://github.com/xwx-maker),
[@angelevil-code](https://github.com/angelevil-code) and others. It has its own interface and its own features.
The GX9 runs the same Panasonic firmware code base as the GX80 (same RTOS, same display stack, same Photo Style
menu), which is what made NOVAX9 feasible.

- **Landing page:** [hoangphi01.github.io/novax9](https://hoangphi01.github.io/novax9/)
- **Get Started:** [get-started.html](https://hoangphi01.github.io/novax9/get-started.html) - what you need and the flow at a glance.
- **Install:** [install.html](https://hoangphi01.github.io/novax9/install.html) - the full step-by-step install.
- **Documentation:** [documentation.html](https://hoangphi01.github.io/novax9/documentation.html) - what the GX9 is, why a community mod, what NOVAX9 does, how it loads, the licence.
- **FAQ:** [faq.html](https://hoangphi01.github.io/novax9/faq.html) - common questions from GX9 owners.
- NOVAX9 opens up in stages for safety - the GX9 is far riskier to modify than the GX80 - so more source and notes land with each release, once the path is proven safe to share.

## Why the GX9 is harder than the GX80

The GX80 can be modified with a desktop app - plug it in over USB, click once, and it is done. On the GX9 that is
impossible, for specific technical reasons. This is what is actually different, and why NOVAX9's install has manual
on-camera steps instead of a one-click tool:

- **No one-click USB installer is possible** - on the GX80 a one-time region unlock keeps a hidden USB service mode
  alive on every normal boot, so a computer app can flash the whole mod over the cable. On the GX9 that service link
  can only read and write the camera's temporary memory: nothing it changes survives a power-off, and it cannot run
  code. There is no cable-driven shortcut, so the unlock is done by hand, through the camera's own on-card service menu.
- **A deeper, self-healing lock** - the firmware is encrypted and signature-checked, and the setting that lets the
  camera accept an unsigned add-on lives in protected memory that restores itself to locked; it must be changed in
  exactly the right place or the camera quietly reverts it on the next boot.
- **No recovery net** - the GX80 has a built-in rescue route; the GX9 has none that can be relied on. A bad flash can
  leave a black screen with no USB, so every step is proven in a simulator before it ever touches a real camera.
- **GPU display, and nothing to build on** - the menu and film overlay are composited on the GPU across several CPU
  cores, so drawing safely over live view is far trickier than on the GX80 - and unlike the GX80, the GX9 had no
  existing mod to start from, so every piece was reverse-engineered from zero.

The safe install path is hardened and proven first; more of the project opens up with each release - the goal is to
share it freely, without putting anyone's camera at risk.

## Site structure

This repo is the public landing site (served by GitHub Pages from `main`, folder `/`). Downloads live on the
GitHub **Releases** page; a dictionary of every file is in [DOCS_GUIDE.md](DOCS_GUIDE.md).

```
.
+- _src/                 THE SOURCES of every page (edit here, then run tools/build-site.py)
+- vi/  ja/  zh/         The site in Vietnamese, Japanese and Simplified Chinese (built)
+- index.html            Home (hero, features, gallery, roadmap, licence, credits)
+- get-started.html      Get Started (what you need, how it installs and runs, the flow)
+- install.html          Install (full step-by-step, per-OS commands, controls, recovery)
+- documentation.html    High-level, public-safe project documentation
+- faq.html              Frequently asked questions (FAQ structured data)
+- changelog.html        Every release and what changed
+- pages/                Subpages (root stays clean; published pages never move)
|  +- guide.html         Guide (how to use NOVAX9 on the camera, screen by screen)
|  +- convert.html       LUT converter (.cube, or a Lightroom preset approximately, to a camera-ready .CUB / .S5L, in the browser)
|  +- gallery.html       Gallery (real GX9 photos)
|  +- limitations.html   Known limitations and issues
|  +- safety.html        Safety (how NOVAX9 protects your camera)
|  +- contribute.html    Contribute (tests and reports that help most)
|  +- tribute.html       Tribute (credits)
|  +- blog/              Blog posts (the build story, release write-ups) - public-safe only
+- README.md  CONTRIBUTING.md  DOCS_GUIDE.md
+- docs/
|  +- SAFE_RULE.md         Rules that keep the repo + live site healthy (link safety, DANGEROUS rules)
|  +- IMPORTANT_NOTICE.md  Safety notice + the first shared field notes (GX9 service mode)
|  +- DEVELOPER.md         A developer's map: how NOVAX9 is built and where to help
|  +- WEB_STATUS.md        Maintainer tracker for the site
|  +- OPEN-PROBLEMS.md     Open problems and ideas where help is welcome
|  +- GX9-MAPPING.md       GX9 address map (incl. the GXLD card payload header)
|  +- GX9-DISPLAY.md       GX9 display map
|  +- CAPTURE-LUT-SPEC.md  The capture-LUT interface + the colour convention (which channel is which)
|  +- LOCALIZATION.md      The site's languages, translation rules and glossary
+- tools/                Open tooling: gx9_updinfo.py (UPD inspector), novalut/ (s5l.py, lr.py + golden vectors), build-site.py, site checks
+- code/                 Public capture-path skeleton + the key-free flash-safety verifier
+- luts/                 Community .cube look sets (credited)
+- demo/                 Real-hardware photos of NOVAX9 running on a GX9 (used on the home page + README)
+- assets/
|  +- css/site.css       Shared design system (one stylesheet for every page)
|  +- js/site.js         Language menu, mobile nav, OS tabs, back-to-top
|  +- fonts/             Be Vietnam Pro, self-hosted (SIL OFL)
|  +- img/               banner, favicons, sim_menu, shots/, gallery/, v030/ (0.3.0 screens on the home page)
+- robots.txt  sitemap.xml  LICENSE
```

Every page shares the same header, footer, fonts and CSS variables. Each page in `_src/` carries its text in every
language (`data-i` attributes + one `I18N` dictionary); `tools/build-site.py` renders English at the root and
`/vi/`, `/ja/`, `/zh/` beside it (see [docs/LOCALIZATION.md](docs/LOCALIZATION.md)).

## The look NOVAX9 brings

Real-time film-emulation looks applied live to the image you frame and shoot, chosen from a full-screen film
menu - on both the rear screen and the electronic viewfinder. Since 0.3.0 you can add your own LUTs from the card
and switch looks in live view with one button (hold AF/AE LOCK).

<p align="center">
  <img alt="NOVAX9 0.2.0 film menu - the FILMS shelf, COLOUR tab" src="assets/img/shots/v020-film-grid.png" width="760">
</p>

The 0.2.0 menu above is the real NOVAX9 interface; photos of it on a real
GX9 are in [Running on a real GX9](#running-on-a-real-gx9).

## Contributing and development

NOVAX9 is open to contributions - website, docs, translations, hardware testing and film suggestions are all
welcome. Start with:

- **[CONTRIBUTING.md](CONTRIBUTING.md)** - what we welcome, how to open issues and PRs, and the commit standard.
- **[DEVELOPER.md](docs/DEVELOPER.md)** - how NOVAX9 is built, what is public today, and where to focus.

The full loader/payload source is not public yet, but the reverse-engineering *maps* are: the colour / capture-path
RE for the saved-photo bug (fixed in 0.1.3) and the install/boot loader map (see [DEVELOPER.md](docs/DEVELOPER.md)). It opens up
in stages, for safety - the content key, the firmware-signing key and the full source stay private for now. More
opens up with each release.

## Credits and licence

- **Design, NOVAX9 and reverse-engineering:** **[hoangphi01](https://github.com/hoangphi01)** - the NOVAX9 interface
  design, design system and website, and NOVAX9 for the GX9 (MC282): the firmware reverse-engineering and the code.
- Inspired by the original **NOVA** by **[frxncyyy](https://github.com/frxncyyy/nova)** (GX80 / GX85 / GX7 Mark II),
  where the idea began.
- Built on public GX9 research shared by the community:
  [flickering-star/lumix-firmware-research](https://github.com/flickering-star/lumix-firmware-research) (the GX9
  native LUT table walk that NOVAX9's LUT converter follows); the fellow GX9 reverse-engineers
  [@Muyky](https://github.com/Muyky) and [@FuchaZ](https://github.com/FuchaZ), whose independent, hardware-verified
  work on the GX9 capture path helped NOVAX9; [@xwx-maker](https://github.com/xwx-maker),
  [@angelevil-code](https://github.com/angelevil-code) and others; and `iampaulc/open-camera-firmware` as a reference.
- Community film looks: [@zctorbuildsthing](https://github.com/zctorbuildsthing) - the first `.cube` look sets
  (Ricoh GR Street Collection recipes and a Leica-style homage) in [`luts/`](luts/).
- Licence: the code is **GPLv3** (free to use, study, modify and share; forks stay open). NOVAX9 is free and never sold.
  Third-party data and fonts keep their own licences.
- **Design and brand:** the NOVAX9 interface design, design system and website are designed by hoangphi01
  (Copyright 2026 hoangphi01). The NOVAX9 name and logo, the artwork and photographs, and the website's text, images and
  visual identity are not covered by the GPL - all rights reserved. A fork must use its own name and logo; "Based on
  NOVAX9 by hoangphi01" is a welcome credit. See [LICENSE](LICENSE).

<p align="center"><sub>Unofficial community project. Not affiliated with or endorsed by Panasonic. No warranty. Use at your own risk.</sub></p>
