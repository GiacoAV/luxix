# Open problems

The live list of what NOVAX9 has not solved yet, and where help lands best. Most items need a GX9; a few need no
reverse-engineering at all. Each says what it is, where it stands, and what would move it. Where an issue exists,
please discuss it there, not here.

See also: the [field notes](IMPORTANT_NOTICE.md) (lessons and hazards), the [address map](GX9-MAPPING.md) (published
addresses), the [developer guide](DEVELOPER.md), and
[how to contribute](https://hoangphi01.github.io/novax9/pages/contribute.html).

## Anyone with a GX9 can help (no RE needed)

- **Confirm the battery readout ([#11](https://github.com/hoangphi01/novax9/issues/11)).** The menu header shows a
  placeholder battery icon because the real level is not wired up yet. A read-only tester build puts candidate values
  on screen; photograph it with a full and a nearly empty battery so we can tell which one is the real charge.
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
- **Faster film switching.** Later films in the pack apply up to ~0.6 s slower because the pack is read from the start
  each time; an index or a cached offset would fix it. This is shipped behaviour, not a crash.

## Features and polish

- **Disable in-camera noise reduction ([#8](https://github.com/hoangphi01/novax9/issues/8)).** A requested option;
  needs the NR control located.
- **Quick presses can be missed while the menu redraws.** Improving, not gone.
- **Custom `.cube` LUTs from the card.** The on-card LUT format and the host-side tooling are designed; the in-camera
  reader is the next step.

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
