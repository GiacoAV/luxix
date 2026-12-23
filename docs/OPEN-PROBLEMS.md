# Open problems

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

The live list of what NOVAX9 has not solved yet, and where help lands best. Most items need a GX9; a few need no
reverse-engineering at all. Each says what it is, where it stands, and what would move it. Where an issue exists,
please discuss it there, not here.

See also: the [field notes](IMPORTANT_NOTICE.md) (lessons and hazards), the [address map](GX9-MAPPING.md) (published
addresses), the [developer guide](DEVELOPER.md), and
[how to contribute](https://hoangphi01.github.io/novax9/pages/contribute.html).

## Anyone with a GX9 can help (no RE needed)

- **Check the battery level on a low battery ([#11](https://github.com/hoangphi01/novax9/issues/11)).** Solved in
  0.2.3: the menu shows the camera's real charge (checked with a full battery). Only a low-battery confirmation is
  still wanted: if the level looks wrong when the battery is nearly empty, post a photo of the HOME screen next to the
  camera's own battery icon.
- **Does the film look survive a restart? ([#12](https://github.com/hoangphi01/novax9/issues/12)) - done.** Fixed in
  0.2.1 (every power-on is marked as new, so the camera always reloads the film you pick) and confirmed fine on 0.2.1
  by @plasmasd ([#15](https://github.com/hoangphi01/novax9/issues/15)). Kept here as a record.
- **Retest the autofocus stretch on the latest build ([#5](https://github.com/hoangphi01/novax9/issues/5)).** With an
  autofocus lens (for example an Olympus 12-40 or 14-150), half-press and watch live view, and report whether the
  stretch or flicker still happens on the current release. A tester could not reproduce it on 0.3.0, so a report
  from 0.3.1 - seen or not seen - tells us the most. A short clip helps. New lead (@Ameridru, Panasonic Leica
  DG 12-60mm): the stretch showed handheld but not with the camera resting on a table - try both.

## Reverse-engineering wanted

- **The battery level address ([#11](https://github.com/hoangphi01/novax9/issues/11)) - solved in 0.2.3.** The menu
  icon follows the camera's real charge. Kept here as a record; the only open ask is the low-battery confirmation
  above.
- **A clean "new power-on" signal ([#7](https://github.com/hoangphi01/novax9/issues/7) family) - shipped in 0.2.3.**
  The power switch is a soft power-off that keeps RAM, so state from the previous session could survive into the next
  boot. 0.2.3 detects every new power-on, so switching off and on with the menu open returns to a clean live view
  (verified on hardware). Kept here as a record.
- **Wi-Fi transfer with NOVAX9 loaded.** Untested. A parallel mod hit a Wi-Fi hang from a double-entry bug (see the
  field notes); NOVAX9 is immune by construction, but transfer itself has not been exercised with the mod loaded.
  Anyone with a GX9 and the Wi-Fi app can check.
- **Faster film switching - done in 0.2.3.** Later films used to apply up to ~0.6 s slower because the pack was read
  from the start each time; 0.2.3 seeks straight to the film record (kept here as a record).

## Features and polish

- **Film DETAIL screen and FINE-TUNE - done in 0.3.1.** PLAY on a film shows it up close; PLAY again tunes strength,
  contrast, highlight, shadow, saturation and a 12-hue colour wheel for any look. Kept here as a record.
- **Next - 0.3.2: the camera's menus in Vietnamese, then Chinese and Japanese.** In progress.
- **Disable in-camera noise reduction ([#8](https://github.com/hoangphi01/novax9/issues/8)).** A requested option;
  needs the NR control located.
- **Film grain ([#16](https://github.com/hoangphi01/novax9/issues/16)).** A requested idea. A 3D LUT cannot carry
  grain, so it would need its own step in the image path; idea stage.
- **Long film descriptions are cut short - done in 0.3.1.** DISP. on a film opens its full description. Kept here as
  a record.
- **Quick presses can be missed while the menu redraws.** Improving, not gone.
- **Custom LUTs from the card - done in 0.3.0.** Up to 16 `.S5L` + 16 `.CUB` files load from `A:\CUSTLUTS` (names of
  at most 8 letters; see the [install guide](https://hoangphi01.github.io/novax9/install.html#custom-luts)). Kept here
  as a record.
- **Save fine-tune values, favorites, recipes and settings to the card.** In 0.3.1 they live in memory only: kept over the power
  switch, cleared when the battery comes out. Writing to the card is the riskiest thing a mod can do, so it gets its
  own safety programme (a simulator, an independent review, spare-card tests) before it ships. No date yet.

## The hardest part: the display

Issues [#5](https://github.com/hoangphi01/novax9/issues/5), [#7](https://github.com/hoangphi01/novax9/issues/7) and
[#9](https://github.com/hoangphi01/novax9/issues/9) all touch the display path, which on the GX9 is composited across
several engines on the GPU. This is the deepest and riskiest work: a careless change there can trigger a reboot loop
that actuates the in-body stabiliser (see the field notes). It is where NOVAX9 has spent the most effort; the map is
now public in [GX9-DISPLAY.md](GX9-DISPLAY.md) (start with its hazards section). Open there right now: the AF
half-press stretch ([#5](https://github.com/hoangphi01/novax9/issues/5)), the film-menu freeze with some Olympus
lenses ([#9](https://github.com/hoangphi01/novax9/issues/9)), and the camera-menu flash on open with an AF lens.

## Before you dig in

- Read the [field notes](IMPORTANT_NOTICE.md) and the [developer map](DEVELOPER.md) first.
- Develop offline, and keep card-out as your recovery.
- See [Contribute](https://hoangphi01.github.io/novax9/pages/contribute.html) for how to send work back.
