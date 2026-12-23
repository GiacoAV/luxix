# Developer guide

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

A developer's map of NOVAX9: how it is built, what is public today, and where you can help. GX9 only
(model MC282). Please read [IMPORTANT_NOTICE.md](IMPORTANT_NOTICE.md) and the contributor-safety rules in
[SAFE_RULE.md](SAFE_RULE.md#5-for-contributors-and-testers-keep-your-camera---and-others-safe) first - firmware
and service-mode work carry real risk, and a few simple rules (card-out = stock, preimage-guard every patch,
never hook a hot function) keep your camera and everyone else's safe.

## How NOVAX9 is put together

NOVAX9 installs in two parts:

- **A one-time firmware step** - a tiny flash-resident loader plus one hook, applied once. It does nothing on
  its own.
- **The card-side runtime** - the engine that lives on the SD card (`GX9LDR.BIN` + the film pack
  `NOVALUTS.BIN`) and loads on every cold boot. It applies the film LUTs and draws the on-screen menu.

Because the engine lives on the card, the camera stays reversible: **card out = a stock GX9**.

## What is public today, and why

The project **opens up in stages**, because the GX9 is far harder and riskier to modify than the GX80. Sharing
the hardened, proven parts first means opening up never puts anyone's camera at risk.

- **Public now:** this landing site (edit it freely), the install guide, the release binaries (the one-time firmware
  in 0.1.0, the latest card runtime in 0.3.1 (0.2.3 stays the stable version)) + the one-time unlock tool, the first field notes in [IMPORTANT_NOTICE.md](IMPORTANT_NOTICE.md), the
  **colour/develop-path reverse-engineering for the saved-photo bug (fixed in 0.1.3)** (addresses + what we have tried),
  see "Where to start" below, the **install/boot loader map** (how the flashed firmware loads the
  card payload), see "How NOVAX9 loads" just below, and - new on 2026-12-15 - the **display map**
  ([GX9-DISPLAY.md](GX9-DISPLAY.md)): how the menu reaches the screen, the no-race descriptor patch, the lens
  freeze/stretch reconfigure, LCD vs EVF, the focus-frame buffer-screen rule, HDMI / TV output (how to tell it apart and decline, added 2026-12-19), and the display hazards. **Source code, part 1 (2026-12-20):** the NOVAX9 colour engine in [`../code/colour/`](../code/colour/) - the same C the camera build links (look table, Strength, FINE-TUNE, recipes and the colour wheel, the `.CUB` / `.S5L` readers, the GX9 LUT packer), with host tests; each file says whether it is NOVAX9's own (GPLv3) or from NOVA ([NOTICE.md](../NOTICE.md)). Beside it: the design tokens and the GX9 font bake ([`../code/ui/`](../code/ui/)), the payload interface headers ([`../code/payload-api/`](../code/payload-api/)) and the translation tools ([`../tools/site/`](../tools/site/)). Testers are already disassembling our shipped `GX9__V15.bin`
  and `GX9LDR.BIN` themselves (and have independently published the loader addresses), so documenting them here
  matches what is already out and exposes nothing that was really hidden.
- **Still private:** the recovered **content key**, the **firmware-signing private key**, and the **rest of the
  loader/payload source** (the runtime: hooks, display, interface, card loader - next, after 0.3.2) (plus the simulator code and build tools). Those are key material or carry real brick
  risk if handed over as turnkey code, so they open up only in stages once safe. The loader map and the
  colour-path RE are shared because they are already derivable from the public binaries and enable nothing
  dangerous on their own.

**Open tooling.** The repo's [`tools/`](../tools/) folder holds small, read-only helpers. `gx9_updinfo.py` lists
the components of a Panasonic UPD firmware package (offsets, sizes, load destinations, encryption flags, CBC IVs)
for any `UPD\0` image - it inspects the container only and does **not** decrypt (that needs the content key, which
is not included). [`tools/novalut/`](../tools/novalut/) (2026-12-17) is the custom-LUT tool behind the web converter:
`s5l.py` bakes / checks / inspects `.S5L` and `.CUB` files, `lr.py` turns a Lightroom preset into an approximate
`.cube`, and 205 golden vectors (`test_vectors.py`, `test_convert.mjs`) prove the Python tools and the site's
`convert.js` / `preset.js` agree and refuse the same broken files. It uses `cube2gx3.py` from [NOVA by frxncyyy](https://github.com/frxncyyy/nova), which is linked,
not copied (NOVA keeps its own licence). More tooling opens up in stages; see the Changelog.

## How NOVAX9 loads (install / boot map)

This is NOVAX9's install/boot design: a one-time **policy unlock** plus a minimal **loader shim** that runs the
engine from the SD card on every boot - the first publicly released *persistent* custom firmware for the GX9 (as
opposed to RAM-only injection that does not survive a power cycle). It is deliberately a *map*, not a build
recipe: the content key and the firmware-signing key are not here, and the loader source stays private. These
addresses are in the decrypted `program` region; file offset = address - `0x03e80000`. Verify against your own
disassembly. Community testers have independently reverse-engineered the same addresses from the shipped binary,
so documenting them here just matches what is already out.

Compared with Panasonic's stock 1.5, the NOVAX9 firmware changes only two components (`program` and `eep_fix`),
a few hundred bytes total:

- **Policy byte `0x03f1801a` (and its `eep_fix` mirror): `00 -> 01`** - lets the camera accept the update package.
  This is the one-time unlock the public `gx9_setpolicy.py` performs; it carries no key.
- **One `bl` at `0x0407d06a` is retargeted to an added loader at `0x047e0000`** (~352 bytes, in the all-`0xFF`
  RAM/flash slack). The rest of `program` is untouched.
- **The added loader** reads `a:\GX9LDR.BIN` from the card root into RAM at `0x04758000` (size-capped), validates a
  small `GXLD` header (magic + size + entry), and jumps the payload at **entry offset `+0x0C`**. It also reads the
  key-bitmap struct `0x062191a8` and checks that the capture-path site `0x0403f31e` still holds its stock opcode
  `0xfb37f7ff` before running (a preimage guard - a different build refuses cleanly).
- **The card payload (`GX9LDR.BIN`)** is the engine: it installs the capture/live hook at `0x0403f31e`, the
  key-scan hook at `0x041b5c12`, and reads `a:\NOVALUTS.BIN` (an `NLUT` pack: 8-byte header `NLUT` + `u16 count` +
  `u16 stride = 2212`, then fixed 2212-byte records of name + group + a 729x3 table).

Because the engine lives on the card, **card-out = stock** and routine updates are card-only (replace `GX9LDR.BIN`
/ `NOVALUTS.BIN`, no reflash). The only reflash-level change is the loader shim above, which is rare. What is *not*
in this map, and stays private: the content key, the firmware-signing key, and the full loader/payload source.

## GX9 address map

The published address map - the install/loader addresses, the memory and boot layout, and the input/dial map - now lives in one place: [GX9-MAPPING.md](GX9-MAPPING.md). It is derivable from the shipped binary or a service-mode read, and mirrors what the community has published. The content key and the EEPROM/flash write paths are not in it. The display side has its own map:
[GX9-DISPLAY.md](GX9-DISPLAY.md).

## Where you can help now (focus areas)

The current unsolved problems, with where each stands and what would move it, are in
[OPEN-PROBLEMS.md](OPEN-PROBLEMS.md). The focus areas:

| Area | What that looks like |
|---|---|
| **The website** (this repo) | Copy, design, accessibility, SEO, bug fixes. Static HTML/CSS/JS - no build step. |
| **Translations** | Improve a translation or add a language: the per-page `window.I18N` dictionaries in `site/` (EN, DE, ES, FR, IT, VI, RU, UK, JA, ZH today; rules and glossary in [LOCALIZATION.md](LOCALIZATION.md)). |
| **Docs + guides** | Clarify the install guide, FAQ, or field notes; fix mistakes. |
| **Hardware testing** | Try the install on your own GX9 and report what worked, including recovery experiences. |
| **Film looks** | Suggest film stocks / LUTs to add to the 96-film library. |
| **Firmware RE: the capture path** | **Fixed in 0.1.3** - the film LUT now grades the saved JPEG. The full map, the dead ends, and the solution are kept below and in [CAPTURE-LUT-SPEC.md](CAPTURE-LUT-SPEC.md) as a reference for other projects. |
| **Quick hardware tests (no RE)** | Two open asks anyone with a GX9 can do: on 0.3.1, check the menu's battery level against the camera's own icon with a nearly empty battery ([#11](https://github.com/hoangphi01/novax9/issues/11)); retest the autofocus stretch / menu freeze on 0.3.1 with an Olympus 12-40 or 14-150 ([#5](https://github.com/hoangphi01/novax9/issues/5)). (The white-stripes case, [#7](https://github.com/hoangphi01/novax9/issues/7), is fixed in 0.2.3.) |
| **Firmware RE: the status bar** | The menu clock is live, and since 0.2.3 so is the **battery level** (the camera's live battery voltage). The earlier leads are kept as a record - see [The status bar: clock and battery](#the-status-bar-clock-and-battery-11) below. |
| **Firmware source (full)** | Not public yet; it opens up in stages - watch the repo and the Changelog. |

## Sharing your work - the `contrib/` folder

There is a place to upload what you make: the **[`contrib/`](../contrib/)** folder. Put your work in
**`contrib/<your-github-handle>/`** (one folder per contributor, so nothing collides), add a short `README.md`
saying what it is and which camera/region/firmware you tested on, and open a pull request into `main`. RE notes,
disassembly, proof-of-concept capture-hook patches, test results and tooling are all welcome - see
[`contrib/README.md`](../contrib/README.md) for the full how-to and ground rules, and
[SAFE_RULE.md &sect;5](SAFE_RULE.md#5-for-contributors-and-testers-keep-your-camera---and-others-safe) for the
contributor-safety rules (preimage-guard patches, keep card-out = stock, never hook a hot function). For the
capture-path bug, link your PR from the pinned help-wanted issue.

## The saved-photo (capture-path) bug - FIXED in 0.1.3 (kept as a reference map)

> **Resolved in [0.1.3](https://github.com/hoangphi01/novax9/releases/tag/v0.1.3)** (verified on real hardware).
> Nothing below is deleted - the whole map, the dead ends, and the solution are kept here as a reference for anyone
> bringing film looks to another Panasonic body or studying the GX9 capture path. The grading contract is written up in
> [CAPTURE-LUT-SPEC.md](CAPTURE-LUT-SPEC.md). Huge thanks to [@Muyky](https://github.com/Muyky) and
> [@FuchaZ](https://github.com/FuchaZ), whose hardware-verified findings converged on the fix.

This was the open problem and the best place for a reverse-engineer to help. All addresses are in the decrypted
`program` region (load base `0x03e80000`); file offset = address - `0x03e80000`. These are shared to give you a
starting map - please verify against your own disassembly.

A buildable starting skeleton lives in [`../code/`](../code/) (empty capture-path hook, a preimage guard, a
build script, and an offline invariant check). Read [`../code/HOWTO.md`](../code/HOWTO.md) to go from a toolchain
to a tested candidate fix without needing a camera. It carries no key, no flash/boot internals and no film
engine - the public capture-path slice only.

The grading contract itself is written up as a standalone spec: [**CAPTURE-LUT-SPEC.md**](CAPTURE-LUT-SPEC.md) -
the single apply funnel, the two apply callers (`0x0403f31e` live+capture, `0x0403f7b6` playback), the `sec`
fields, the `0x07` vs `0x05` luma flag, the `+0xb70` signature byte layout, the HOT rule, and (section 4.1) which
chroma channel is which - the GX80-equal Cb/Cr pairing and the asymmetric test that catches mirrored colours. No key, no source -
an interface an independent project can build against.

> **Community lead - hardware-verified (credit: [@Muyky](https://github.com/Muyky) and
> [@FuchaZ](https://github.com/FuchaZ)).** Independent reverse-engineers have verified a fix for this exact bug
> on real DC-GX9 v1.5 (MC282) hardware, and it **converges with our own finding** that a per-film
> change-detection signature is the missing piece. Their result: there is only **one** hardware 3D-LUT funnel in
> the firmware for **both live view and the still JPEG** (static-cross-referenced across the decrypted program +
> postboot), so the fix is to grade at that single funnel with the full-channel apply flag (the luma-dropping
> variant is wrong) plus an 8-byte signature at `sec + 0xb70` that changes whenever the active film changes (the
> committer compares it per unit and re-uploads the table when it differs). This is the strongest current lead -
> read it first:
> - [@Muyky](https://github.com/Muyky)'s write-up on the pinned issue (the funnel address, the apply flag, the
>   signature, SMP I-cache notes) and their open RAM-only build
>   **[Muyky/gx9-film-test](https://github.com/Muyky/gx9-film-test)** (`poc/gx9_tramp.S`, `poc/gx9_ldr.c`).
> - **[FuchaZ/gx9-firmware-lab#1](https://github.com/FuchaZ/gx9-firmware-lab/issues/1)** - independent HW verification.
>
> We are grateful for their work and very much hope to collaborate with them on it. Our own candidate build
> applies the same shape (full-channel flag + a per-film signature at the funnel); credit for the
> hardware-verified model is theirs.

**The symptom.** The film LUT shows correctly in **live view**, but **saved JPEGs do not carry it** (and, on the
builds that activate a Photo Style, the post-shot **review image is corrupted** - noise or a black frame). As
tester @zctorbuildsthing found by disassembling `GX9LDR.BIN`, the card runtime hooks nothing itself - the
frame-routing hook is firmware-side, live view is fed preview frames, and the **stills/encode path is never
routed through the colour engine**. The fix is to mirror the live-view grade onto the capture/encode path.

**The capture pipeline we have mapped (disasm-grounded):**

- **Capture-request builder** `0x040513bc`, with the gate at **`0x04051a42`**: if the active Photo Style id
  (`[sl+0x188]`) is the custom-LUT style **`0x0c`** (CinelikeV), it takes a slot index (`[r7+0xab]`, 0..4), loads
  a per-slot LUT pointer from the slot table **`0x05f7eb5c`**, and stores it into **`request+0x18c`**.
- **Stills builder** **`0x041c7e80`** (per-frame, single caller `0x041d0cbe`): reads `request+0x18c` and copies
  the 8 sub-lattices (125/100/100/80/100/80/80/64 nodes, `{u16 a, u16 bc}` each) into the capture-context LUT
  buffer **`[ctx]+0x14f0`**. **This function is HOT (runs per frame) - do NOT trampoline/wrap it; doing so
  corrupts saved JPEGs via timing.**
- **Per-capture rebuild** - capture command #3 handler **`0x0425392e`** (jump table `0x04263120`): per shot it
  re-derives the file LUT from the per-slot custom-style params at **`0x05f801ac`** -> builder `0x0423c224` ->
  master packed LUT `0x0619e0bc` -> **expander `0x0423c662`** -> writes the node source **`0x074f2544`** ->
  develop. So **`0x074f2544` is the expander's OUTPUT, regenerated every shot** - not a stable place to inject.
- **Active Photo Style struct** **`0x06137c90`** (applied byte `+0x47c` = `0x0613810c`, requested `+0x4b8` =
  `0x06138148`). The style-id global `0x0613b58f` is written by `style_apply 0x0427f270` but has one reader
  (`0x042eb3e0`) that is **off the capture path** - it does not gate capture.

**What we have tried, and why each failed (so you don't repeat them):**

- **Activate Photo Style `0x0c` + redirect the slot table** -> grades the FIRST film, but a film switch does not
  hold on the file, and activating `0x0c` makes the **review develop render wrong** (noise/black). Having a custom
  style persistently active is a prime suspect for the review corruption.
- **Write our cube straight into `0x074f2544`** -> useless: it is the expander's per-capture output, regenerated
  before the encoder reads it; it also sits in a shared, zero-margin buffer (it ends exactly at `0x074f5e38`), so
  writing it corrupts the review develop.
- **Re-assert the slot/style from the key-scan loop** -> that loop runs in **every** mode including playback, so
  it re-develops the review image continuously = flicker. (Only ever re-assert at a capture-only cold site.)
- **Dead ends (disasm-refuted):** a `style_apply` same-id "coalesce" (there is no same-id guard); posting the
  dirty flag `0x03eaf514` (it has no reader in the program image).

**On-camera diagnostic.** Debug builds print a small latch over live view: `Sa`/`Sr` = the applied/requested
active-style bytes (want `0c`), `D` = 1 iff the slot still points at our descriptor, `h` = a fingerprint of the
packed cube (must change per film). On real hardware we see `Sa=0b`, `D=0` (the slot is reverted every frame),
which says both the slot and the expander output are firmware-regenerated - pointing away from "poke a table" and
toward **mirroring the live-view develop hook onto the capture/encode path** (the way the GX80 build grades both
live view and the file from one image-type-agnostic hook).

**Region note (from @JimiZhou).** The 0.1.0 release ships both `MC282.upd` and `MC282e.upd`; these may be
different region builds and the capture-path hook site may differ between them (tested cameras include a
China-market / 国行 GX9). If you work on this, note your body's region and which file you flashed - a runtime
signature check may be needed so one payload fits both.

If you make progress, please comment on the pinned help-wanted issue. Live view already grades via a firmware-side
develop hook, so the remaining work is finding the **non-hot** inject point on the **file encode** path.

### Reference: the original GX80 NOVA source

NOVAX9 is its own film-look firmware for the GX9 - inspired by the NOVA firmware mod for the Lumix GX80, and built on
public GX9 research shared by the community ([flickering-star](https://github.com/flickering-star/lumix-firmware-research),
[@Muyky](https://github.com/Muyky), [@FuchaZ](https://github.com/FuchaZ), [@xwx-maker](https://github.com/xwx-maker),
[@angelevil-code](https://github.com/angelevil-code) and others). For the NOVA side, the **GX80 source is the best
reference** for how this is meant to work - you can read it here: **[github.com/frxncyyy/nova](https://github.com/frxncyyy/nova)**.
It is a different camera (addresses do not carry over), but the *approach* does. For the saved-photo bug in
particular, GX80 grades **both live view and the saved file from one image-type-agnostic hook** on the register
image (its `feat_ip_edit` pushes the LUT into `image + 0x14e4` for every image type, and forces a fresh serial on
every film change so a switch always re-uploads). That is exactly the "mirror the live grade onto the capture
encode" shape we need on GX9 - study how GX80 does it, then find the GX9 capture-encode equivalent.

### Other starting points

- **Live-view stretch/flicker on autofocus half-press** - help-wanted issue
  [#5](https://github.com/hoangphi01/novax9/issues/5) (original report + videos: [#1](https://github.com/hoangphi01/novax9/issues/1)).
  See the dedicated section just below. **Needs an AF lens** - the maintainer only has a manual-focus lens.
- **AF frame / level gauge / histogram drawing over the on-screen menu - fixed in 0.2.2** (kept here as a record).
  The camera's own live-view overlays no longer show over the NOVAX9 menu in any DISP mode, with no write to any
  display or compositor register.
- **Live view corrupts (white bars / banding) behind the film menu** - issue
  [#7](https://github.com/hoangphi01/novax9/issues/7). Field testing tied it to switching the camera off with the film
  menu open and straight back on. **#7: fixed in 0.2.3 (kept as a record).** A menu-open
  *freeze* with some Olympus zooms ([#9](https://github.com/hoangphi01/novax9/issues/9)) is a separate open issue.

### The status bar: clock and battery (#11)

The NOVAX9 menu header shows a clock and a battery icon. All addresses are runtime addresses for **firmware 1.5**.

- **Clock - live since 0.1.x (confirmed on hardware).** A broken-down date/time struct at **`0x05ec662c`**:
  `+0x00 u16 year`, `+0x02 u8 month`, `+0x03 u8 day`, `+0x04 u8 hour` (0-23), `+0x05 u8 min`, `+0x06 u8 sec` -
  plain binary, not BCD. The menu reads `+4` / `+5` with plain loads. Found by matching the wall clock in a RAM dump;
  the same layout as the GX80's clock struct.
- **Battery - live since 0.2.3 (the leads below are kept as a record).** 0.2.3 reads the camera's live battery
  voltage - the same value xwx-maker verified on nova-gx9 with a battery swap - and maps it to the icon and the
  percentage (checked with a full battery). The two earlier leads, found by following the GX80 build first:
  1. *Remote-liveview battery state (store certain from code).* The Wi-Fi remote-liveview message handler (switch at
     `0x053cdb36`) does `ldr r4,=0x089b4dcc ; str r0,[r4,#0x5c]` at `0x053cdbd4` and then prints
     `"gWlvBattState=%d"`; the next case stores `[0x089b4dcc+0x60]` and prints `"gWlvRemain=%d"`. So
     `gWlvBattState` = u32 at **`0x089b4e28`**, `gWlvRemain` = u32 at **`0x089b4e2c`**. GX80 encoding: `1` = 3 bars,
     `2` = 2, `3` = 1, `4` = empty, `5`/`6` = shutting down. Open: is it updated with Wi-Fi off?
  2. *UI-state block (GX80 layout).* Next to the clock sits the card block: free clusters u32 at `0x05ec6968`,
     cluster size 8 bytes after it, card state at `0x05ec6952` (the program loads exactly this address at
     `0x041b25d4`). The GX80 keeps its battery byte at free-clusters minus `0x2c`; on the GX9 that byte
     (`0x05ec693c`) reads 0, so the copy has moved. Candidates that read 1 at full charge: `0x05ec6938`, `0x05ec6940`,
     `0x05ec6944`, `0x05ec6945`, `0x05ec694a`, `0x05ec6958`.
- **The tester build (superseded by 0.2.3).** [0.2.0BATT](https://github.com/hoangphi01/novax9/releases/tag/v0.2.0-batt) adds a read-only
  **BATTTEST** panel to the menu. Rows `W4E20` / `W4E30` dump `0x089b4e20..0x089b4e3f` and rows `U6900`...`U6960` dump
  `0x05ec6900..0x05ec696f`, 16 bytes per row in **memory order** (each group of 8 hex digits = 4 consecutive bytes,
  not a little-endian word). So `gWlvBattState` is the third group of row `W4E20`. The byte that steps with the
  camera's own battery bars between a full and a nearly empty battery is the answer.
- **How to help.** On 0.3.1, if the menu's battery level disagrees with the camera's own icon on a nearly empty
  battery, post a photo of both on [#11](https://github.com/hoangphi01/novax9/issues/11). Read-only: never write these
  addresses.

### The AF half-press stretch (needs an AF lens - story level)

This one is written at story level on purpose: unlike the saved-photo bug, we do **not** have real pipeline data for
it, because the maintainer develops against a simulator and a manual-focus lens and cannot reproduce it. If you have
a GX9 **and an autofocus lens**, you can move this forward in a way we currently can't.

- **Symptom.** Half-pressing the shutter to autofocus makes the live-view image stretch / flicker; the colour stays
  correct. Per @hxhc's and @kaweewattt's testing it happens with any LUT **and with no film selected**, with peaking on
  or off, with no clear AFS vs AFC difference; only the picture stretches (the camera's icons and the NOVAX9 label stay
  put); it is lens-dependent (Olympus 12-40mm f2.8), shows in bright light or with exposure compensation lowered, and
  does **not** happen with the card out or with pin-point AF. So it is how NOVAX9 reacts to the camera's AF
  live-view switch, not the film look and not a focus failure. 0.2.0 fixes the related half-press freeze; retests of
  the stretch on 0.3.1 are welcome on #5 (a tester could not reproduce it on 0.3.0). A newer report (@Ameridru, Panasonic Leica DG 12-60mm, 0.2.0)
  saw the stretch only handheld, not with the camera resting on a table - a lead worth testing.
- **Mapped since (2026-12-15):** the freeze half of this family is a live-view geometry reconfigure (864x480 <->
  1280x720) racing our display patch; the mechanism, the addresses and the fix are in
  [GX9-DISPLAY.md](GX9-DISPLAY.md) section 4. The stretch itself is still open.
- **Likely cause (hypothesis).** On half-press the camera recomposes the live view (to draw the AF frame and
  peaking), which seems to switch the live-view resolution/geometry for a moment. NOVA's colour/overlay redraw does
  not re-sync with that switch, so you see a brief re-render/stretch. The fix is almost certainly to re-run our
  draw/colour step on the camera's own display refresh/recomposition, not to touch geometry.
- **What was tried.** 0.1.1 shipped a fix that made a wrong assumption and disabled the film look entirely; it was
  reverted in 0.1.2. The real fix must be **measured on hardware** so it can't break the look again.
- **Reference.** The GX80 source ([github.com/frxncyyy/nova](https://github.com/frxncyyy/nova)) is the model: NOVA
  only touches colour data and leaves the camera's resize/geometry alone, and redraws steadily through the camera's
  recomposition.
- **How to help.** Reproduce it on an AF lens and describe exactly when it fires; if you reverse-engineer, pin where
  the live-view resolution/geometry switch happens on half-press and where our redraw needs to re-sync. Post findings
  on #5 and/or PR into `contrib/`.

**This list grows.** The full, current set of open problems lives on the **[issue tracker](https://github.com/hoangphi01/novax9/issues)** -
check it first; new reports land there. This page keeps a deep-dive "where to start" map for the bigger ones (the
saved-photo bug above is the first); as more issues come up and warrant it, we add their starting map here too. If
you pick up an issue, say so on the tracker so efforts don't collide, and link any work from your `contrib/` PR.

## Working on the site

The site is plain static files built by one script: edit a page in `site/`, run `python3 tools/build-site.py`
(Python 3 + Node), then preview `_site/` (`python3 -m http.server -d _site`). GitHub Actions builds and publishes it on
every push.

- Every page shares the header, footer, `assets/css/site.css` and `assets/js/site.js`. Text carries a `data-i` key
  and comes from the page's `window.I18N = { en:{...}, vi:{...}, ja:{...}, zh:{...}, de:{...} }`; the build renders English
  at the root and `/de/`, `/vi/`, `/ja/`, `/zh/`. Change the inline HTML and every language's entry together
  (`docs/LOCALIZATION.md`).
- Reuse the existing design-system classes (`.callout`, `.button`, `.card`, `.badge`, `.prose`, `.spec`, ...)
  rather than inventing new ones. Callouts are full-border boxes: `.callout` (info), `.callout.warn` (amber),
  `.callout.danger` (red), `.callout.ok` (green).
- House rules: no emoji; short dash " - " (never an em dash); keep everything GX9-only and honest; never claim
  Panasonic endorsement.

See [`DOCS_GUIDE.md`](../DOCS_GUIDE.md) for a map of every file, and [`CONTRIBUTING.md`](../CONTRIBUTING.md) for the
issue/PR flow.
