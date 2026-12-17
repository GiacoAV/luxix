# Open problems

The live list of what NOVAX9 has not solved yet, and where help lands best. Most items need a GX9; a few need no
reverse-engineering at all. Each says what it is, where it stands, and what would move it. Where an issue exists,
please discuss it there, not here.

See also: the [field notes](IMPORTANT_NOTICE.md) (lessons and hazards), the [address map](GX9-MAPPING.md) (published
addresses), the [developer guide](DEVELOPER.md), and
[how to contribute](https://hoangphi01.github.io/novax9/pages/contribute.html).

## Anyone with a GX9 can help (no RE needed)

- **Check the battery level on a low battery ([#11](https://github.com/hoangphi01/novax9/issues/11)).** Since 0.2.3
  the menu shows the camera's real charge (checked with a full battery). If the level looks wrong when the battery is
  nearly empty, post a photo of the HOME screen next to the camera's own battery icon.
- **Does the film look survive a restart? ([#12](https://github.com/hoangphi01/novax9/issues/12)).** Shoot, power
  cycle, shoot again without changing film, and compare the saved files on a computer. Confirmed fine on 0.2.1 by
  @plasmasd ([#15](https://github.com/hoangphi01/novax9/issues/15)); more bodies and lenses still welcome.
- **Retest the autofocus stretch on the latest build ([#5](https://github.com/hoangphi01/novax9/issues/5)).** With an
  autofocus lens (for example an Olympus 12-40 or 14-150), half-press and watch live view, and report whether the
  stretch or flicker still happens on the current release. A short clip helps. New lead (@Ameridru, Panasonic Leica
  DG 12-60mm): the stretch showed handheld but not with the camera resting on a table - try both.

## Reverse-engineering wanted

- **The battery level address ([#11](https://github.com/hoangphi01/novax9/issues/11)).** Find where the GX9 keeps the
  live battery percentage so the menu icon can be real. Two candidate leads and a tester build are described in
  [DEVELOPER.md](DEVELOPER.md).
- **A clean "new power-on" signal ([#7](https://github.com/hoangphi01/novax9/issues/7) family).** The power switch is a
  soft power-off that keeps RAM, so state from the previous session can survive into the next boot. We want a
  read-only signal that a boot is genuinely new (a boot counter, an RTC jump, a VD-count restart) so a guard can reset
  cleanly at power-on. The mechanism is understood; the clean signal is the open part.
- **Wi-Fi transfer with NOVAX9 loaded.** Untested. A parallel mod hit a Wi-Fi hang from a double-entry bug (see the
  field notes); NOVAX9 is immune by construction, but transfer itself has not been exercised with the mod loaded.
  Anyone with a GX9 and the Wi-Fi app can check.
- **Faster film switching - done in 0.2.3.** Later films used to apply up to ~0.6 s slower because the pack was read
  from the start each time; 0.2.3 seeks straight to the film record (kept here as a record).

## Features and polish

- **Disable in-camera noise reduction ([#8](https://github.com/hoangphi01/novax9/issues/8)).** A requested option;
  needs the NR control located.
- **Quick presses can be missed while the menu redraws.** Improving, not gone.
- **Custom LUTs from the card - done in 0.3.0.** Up to 16 `.S5L` + 16 `.CUB` files load from `A:\CUSTLUTS` (names of
  at most 8 letters; see the [install guide](https://hoangphi01.github.io/novax9/install.html#custom-luts)). Kept here
  as a record.
- **Save favorites, recipes and settings to the card.** In 0.3.0 they live in memory only: kept over the power
  switch, cleared when the battery comes out. Writing to the card is the riskiest thing a mod can do, so it gets its
  own safety programme (a simulator, an independent review, spare-card tests) before it ships. No date yet.

## The hardest part: the display

Issues [#5](https://github.com/hoangphi01/novax9/issues/5), [#7](https://github.com/hoangphi01/novax9/issues/7) and
[#9](https://github.com/hoangphi01/novax9/issues/9) all touch the display path, which on the GX9 is composited across
several engines on the GPU. This is the deepest and riskiest work: a careless change there can trigger a reboot loop
that actuates the in-body stabiliser (see the field notes). It is where NOVAX9 has spent the most effort; the map is
now public in [GX9-DISPLAY.md](GX9-DISPLAY.md) (start with its hazards section). Open there right now: the rear-LCD
backlight dip on menu moves in strong light with Monitor Luminance AUTO, and the AF half-press stretch.

## Before you dig in

- Read the [field notes](IMPORTANT_NOTICE.md) and the [developer map](DEVELOPER.md) first.
- Develop offline, and keep card-out as your recovery.
- See [Contribute](https://hoangphi01.github.io/novax9/pages/contribute.html) for how to send work back.
