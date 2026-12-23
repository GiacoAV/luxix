# GX9 display map - how NOVAX9 draws on the GX9 screen

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

Panasonic LUMIX DC-GX9 (MC282), firmware 1.5. Published 2026-12-15. This is the reverse-engineering behind the NOVAX9
menu: where the picture comes from, how a full-screen menu gets onto it without fighting the camera, why it froze
with some lenses and how that was fixed, how LCD and viewfinder differ, and how the camera's own focus frame and
overlays are kept off the menu. It is a map, not code: the payload source, the simulator and the keys stay private
(see [DEVELOPER.md](DEVELOPER.md) "What is public today"). Section 6 (HDMI / TV output) added 2026-12-19.

> **Read [the hazards](#7-hazards-never-write-these) before you touch anything here.** On this camera a wrong write
> in the display path does not just glitch the screen: it can restart-loop the camera and audibly drive the in-body
> stabiliser (IBIS). Every address below was found by static reverse-engineering and then measured on a real GX9, but
> treat them as a map to verify, not as a recipe. Read before you write; test in a simulator first.

Address spaces: the program image loads at `0x03e80000`, postboot1 ("pb1") at `0x047f0000`. Addresses in
`0x05ec....`, `0x05f8....`, `0x07f9....` are live RAM, not in the static image.

---

## 1. The picture: one CPU plane, GPU everything else

- The camera's own interface (menus, icons, the focus frame) is drawn by a GPU stack (OpenVG / GLES / EGL). Its draw
  calls are not something a small hook can call into.
- In record mode the overlay NOVAX9 draws on is a **CPU-writable plane**: SetGfx mirror **slot 0** (selcode 6), a
  single buffer the display scans out every frame. Write ARGB pixels there and they appear.
- **SetGfx `0x0405f850`** maps a selcode to a slot and copies a 0x44-byte entry into the mirror at
  `0x05f8d7d0 + 0xc0 + slot*0x44` (slot 0 = `0x05f8d890`): `+0x10` base (bus-tagged), `+0x14` stride/64, `+0x18`
  width, `+0x1c` height, `+0x20` / `+0x24` display-area origin.
- **The mirror is an OUTPUT, not the source.** The firmware rebuilds slot 0 every frame from its own descriptor
  (section 3) and re-issues SetGfx itself. Editing the mirror base, or calling SetGfx every frame, is a race the
  firmware always wins: the menu "flashes and is gone".
- Slots 1 / 2 / 3 (codes 0x12 / 0x13 / 0x14) are the camera's native OSD sub-layers, composited **above** slot 0.
  The focus (AF) frame, the level gauge and the histogram live there. See section 5 for how NOVAX9 keeps them off its
  menu without touching them.

Other GX9 projects draw from the EGL present path instead (a hook inside `eglSwapBuffers` at `0x047f9e0c` writing the
incoming OSD layers). Both routes work; NOVAX9 uses the per-frame display chain below.

## 2. Geometry: LCD, viewfinder and the AF-lens switch

| Output | Plane (mirror) | Stride | Origin (posx, posy) | Glass |
|---|---|---|---|---|
| Rear LCD, menu and live view | 864 x 480 (the descriptor scans **493** rows) | 5120 B | (32, 1) | 3:2, pixels 0.856 / 0.833 as wide as tall |
| Viewfinder (EVF) | 1280 x 720 | 5120 B | (32, 13) | 16:9, square pixels |
| Rear LCD after an AF-lens reconfigure | 1280 x 720 | 5120 B | (32, 1) | 3:2 |

- The origin comes from the ROM output table at **`0x03f1b640`** = {864, 480, 32, 1} {1280, 720, 32, 13} ...
- **LCD or EVF?** Two independent discriminators agree on hardware: the plane's origin y (`posy == 13` means EVF) and
  the pb1 slot-0 plane mode **`[0x07df53f4]`** (0 = LCD, 1 = EVF; written by the output selector `0x0492085e`).
- Because the LCD's pixels are not square, NOVAX9 draws on a 740 x 493 canvas in square "glass" pixels and resamples
  it onto each plane by that plane's display aspect (LCD 740 -> 864 horizontally; EVF 740 x 493 -> 1080 x 720,
  centred). The 13 rows the descriptor scans past the 480 active rows must be filled too, or they show whatever the
  buffer held before.

## 3. Getting a menu onto the screen without a race: the descriptor patch

The firmware's per-frame source of truth for slot 0 is a **fixed global descriptor at `0x07f98198`** (the pointer at
`0x07f98274` always holds that value):

| Offset | Address | Meaning |
|---|---|---|
| `+0x00` / `+0x04` | | driver surface handles (the native GUI renders through these, not through the bases) |
| `+0x0e` | | u16 ping-pong index |
| `+0x10` | `0x07f981a8` | scan buffer A base (CPU form) |
| `+0x14` | `0x07f981ac` | scan buffer B base (CPU form) |

- Every frame the firmware only **reads** `+0x10` / `+0x14` (selector `0x047f40e0`) and installs slot 0 through SetGfx
  (installer `0x047f1fca`, call at `0x047f2032`). It **writes** them only on a reconfigure (`0x047f2396 -> 0x04809f30`).
- **The patch:** write your own buffer's base (CPU form, with the firmware's top nibble kept) into **both** words.
  The firmware then scans your buffer every frame with its own geometry: no race, no flicker. Save the originals first.
- **Where the buffer comes from:** a 4 MB display-spool segment from the firmware's own allocator
  `avs_avp_mem_alloc_spool_n` **`0x0486f628`** (segments land in `[0x1bc00000, 0x1cc00000)`). Called directly, its
  segments are never referenced or freed by the firmware's own tables. Two segments give a double buffer: render
  off-screen into the one not being scanned, then swap the descriptor.
- **Release rules learned the hard way:** restore a scan word only while it still holds the value you wrote (after a
  reconfigure the firmware's fresh bases must never be overwritten); every release must also make the presenter
  re-render and re-pin once things settle (otherwise the menu stays "open" but invisible); and a watchdog closes an open
  menu that has not been on screen for ~1.5 s of live view.
- **Never fall back to painting the firmware's own slot-0 buffer on a screen that is not live view.** In live view the
  firmware repaints it every frame, so a fallback paint is erased; on the control panel it repaints only when a value
  changes, so painted bands stay forever (the "garbled screen after using the menu from the control panel" bug).

## 4. The per-frame hook and the transitions it must respect

- **Where to hook:** the AVIO display (VD) chain: VD event `0x03f6f5d2` -> LCD/EVF VD sequencer `0x041d82ae` -> LCD
  display handler `0x040613e2`. NOVAX9 hooks the sequencer's **final tail at `0x041d8348`** (`b.w 0x04061408`, stock
  bytes `89 f6 5e b8`), runs the original step, then does its own work, so its overlay is the last write of the frame.
  One hook covers LCD and EVF; HDMI has its own sequencer (`0x041d834c`).
- **This chain also runs in playback and in menus,** so gate the overlay to live view (NOVAX9 uses a counter fed by the
  imaging pipeline, plus the screen-id below).
- **Back off during a display sequence.** The VD transition flags at **`0x05ecb188`** (+0..+7) go nonzero during
  power-down, standby and mode changes; holding the plane then stalls power-off (~3 s, the firmware busy-waits in
  `0x041d2110`). Release the descriptor and draw nothing until they clear. `0x05ec3a70` (0 = visible) is a coarser guard.
- **The lens freeze / stretch (issues #9, #5, #1, #7 family): a geometry reconfigure.** Some lenses (seen with the
  Olympus 12-40 f2.8 and 14-150) and every LCD <-> EVF switch make the firmware reconfigure live view
  **864 x 480 <-> 1280 x 720 at the same 5120-byte stride**, rewriting the same descriptor words. Pinning, or even
  blitting, during that window races the firmware every frame: the display sequence never settles and the camera
  freezes (input and the colour path run on other tasks, so it looks half alive). **Fix:** watch the active geometry;
  while it changes, release the descriptor and draw nothing until it holds steady for a few frames, then capture the
  new geometry and re-pin. The 0x05ecb188 guard does not cover this case.
- **Keep the per-frame work short.** The hook runs on the display's clock. A whole-menu redraw in one frame (~26M
  instructions on the LCD path) makes the key scanner miss taps (it does not run while the hook works) and, with
  Monitor Luminance on AUTO in strong light, makes the rear-LCD backlight dip on every move (EVF and the stock menu
  are unaffected). Splitting the redraw across frames (a few bands per frame, swap when complete) reduces the dip but
  does not remove it yet (open problem).

## 5. The camera's focus frame and overlays: the buffer-screen rule

- **Screen-id `0x05ec0b4c` (u16, READ ONLY)** is `0x1001` only in plain record live view; the camera's MENU is
  `0x7xxx`, playback `0x3xxx`. The firmware's own record-OSD widgets gate on it (getter `0x041b2eba`). Compare against
  the class you mean (`== 0x1001`), never the raw value: sub-states flip inside a screen. **Never write it**: the
  setter `0x041b2ede` has 382 callers and a transition side effect.
- **The rule (found on hardware):** whenever the camera is on a screen that is not live view (its MENU, the Photo Style
  screen, the control panel), the firmware itself tears down the live-view overlay layer: AF frame, level gauge,
  histogram, all together. A menu opened on top of such a screen has none of them.
- **The trick:** opened from live view, NOVAX9 first puts the camera's own MENU up by **pressing MENU/SET for the
  user**: it ORs the SET bit (`0x1000`) into the key word **`0x062191a8`** (MAIN) for a few scans from its key-scan
  hook (`0x041b5c12` -> scanner `0x041b58a6`; the event translator runs after the hook), exactly as it already replays
  a short DISP press. It waits until the screen-id leaves `0x1001`, lets the screen settle, then opens its own menu on
  top. On close it presses a shutter **half-press** (`0x01`) to go back to live view, with Q.MENU/return (`0x80`) as a
  fallback, pressed only while the camera is still on the screen class NOVAX9 itself put up (`0x80` is also the DELETE
  button in playback). Opened from a screen that is already not live view, it opens in place and presses nothing.
- **Why this is safe:** zero display-register writes, no screen-id write, every injection stops the very scan the
  screen-id reports live view, never the full shutter press (`0x02`), and if the camera never leaves live view the
  menu simply opens the old way after a timeout. It works on every open, on the LCD and in the viewfinder. In 0.2.2 the
  cost was that the camera's menu showed for a moment as NOVAX9 opened and closed; 0.2.3 prepares the menu during the
  DISP hold and shows it on the first frame of the camera's menu, so nothing shows in between (except with an
  autofocus lens on the LCD, where the screen size differs and the old path is used).

## 6. HDMI / TV output: know which output you are on, and decline the rest

An overlay or menu built for the LCD and viewfinder has to know when the camera is feeding an HDMI monitor instead.
Everything below is read-only.

- **Which output - one read:** the video-format config block at **`0x05ec4650`** (12 words; `AVIO_ChangeVFmt_by_AVJ`
  `0x041b455e`, getter `0x041b45ec`; same layout as GX80's `0x01d766c4`): `+0` LCD / EVF, `+4` size, `+8` NTSC / PAL,
  **`+0xc` ext**. The HDMI sequencer branches on ext == 3 (`0x041d8382`), so **`[0x05ec465c] == 3` means HDMI**. It
  reads 0 on the LCD and in the viewfinder (measured on a real GX9). Read it, never write it.
- **Your per-frame hook keeps running on HDMI.** The VD event `0x03f6f5d2` calls the HDMI sequencer `0x041d834c` when
  its event flag is set, then the LCD / EVF sequencer `0x041d82ae` every time, which reaches the tail hook of section 4
  (`0x041d8348`). Nothing upstream stops your drawing code: it has to check the output itself.
- **The TV screen goes through slot 0.** TV screen entry `0x07f98280` (screen 1 of the array at `0x07f98248`, the
  GX80 TV-screen twin); its installer `0x047f1fca` calls SetGfx with code 6 = slot 0. TV sizes in the ROM table
  `0x03f1b640`: 720 x 480, 720 x 576, 1920 x 1080, 1280 x 720. The origin reader `0x0406e60a` knows only the LCD and
  EVF origins, so any other output reads as "LCD". Not yet proven on hardware: that plugging HDMI rewrites the slot-0
  descriptor with a TV geometry - write your code as if it does.
- **The trap: a refused geometry must not leave the last good one behind.** If your geometry check rejects a
  1920 x 1080 / 7680-byte plane (too big for your buffer) but keeps the LCD stride, width and height it captured
  before, the next frame passes a "stride != 0" guard on stale values and pins your buffer under a plane that scans
  ~8.3 MB: the display reads past your buffer, the same freeze class as the lens reconfigure in section 4. Rules:
  clear the captured geometry BEFORE you validate; when a geometry is refused, decline - never substitute a default
  (such as height = 480); release the descriptor at once and close the menu.
- **What NOVAX9 does (from 0.3.1):** ext == 3 -> no live-view chip, no menu open (hold DISP. does nothing, no key
  injection), and a menu that is open closes; any refused geometry releases the descriptor at once and closes the
  menu about 30 frames later. Measured on a real GX9 (2026-12-18): HDMI monitor plugged at power-on -> the camera's
  own clean HDMI picture, no NOVAX9 chip, no freeze; hold DISP. while plugged -> nothing opens; unplug -> the chip comes
  back and hold DISP. opens the menu. Drawing NOVAX9 on the HDMI picture is not done yet (section 8).
- **GX80 for comparison:** NOVA's HUD is off on HDMI too ("different raster, not handled"); the GX80's ext == 3 means
  HDMI the same way, and a 1080p monitor gives a 1920 x 1080 / 7680 surface there as well.

## 7. Hazards: never write these

Measured on hardware, each of these restart-looped the camera, drove the IBIS, or both:

| Address | What it is | Why not |
|---|---|---|
| `0x05f8d8e4`, `0x05f8d928`, `0x05f8d96c` | native OSD sub-layer bases (mirror slots 1/2/3, `+0x10`) | zeroing them to hide the focus frame re-entered the IBIS apply family `0x040804da`: restart loop + audible IBIS, every time the menu appeared |
| `0x05ec4150` (GFX enable), `0x05ec4154` (MONL/OSD enable) | plane-state enables (base `0x05ec414c`) | same IBIS family; also `0x05ec4150` is not a simple flag (it is reached through a double dereference), so do not even use it as a guard |
| `0x05ec0b4c` | screen-id | read it, never write it (see section 5) |
| `0x062191b6` / `b7` / `b8` (key struct `+0x0e`..`+0x10`) | maintained power / mode / EVF state inside the key debounce bytes `0x062191b4..c3` | zeroing them asserts a power/mode branch every scan: shutdown / restart loop. To swallow keys, clear MAIN `0x062191a8` and SECONDARY `0x062191ac` only |

If a test ever makes the camera click and restart over and over: take the battery **and** the card out together, wait
~20 s, put the battery back alone. Card out = stock.

## 8. Open problems

- **LCD backlight dip on menu moves** in strong light with Monitor Luminance AUTO (section 4). Next steps: redraw only
  the bands that changed (the GX80 band-hash approach), or render outside the display hook entirely.
- **AF half-press stretch with some lenses** (#5): partly the reconfigure above; a new report shows it only handheld.
- **Drawing on HDMI** (section 6): which descriptor the TV scans, whether SetGfx `0x0405f850` routes code 6 from
  screen 1 into mirror slot 0, and the hot-plug side (`CEC_hdmihotplug 0x041f4e6c`, `avio_hdmi_callback 0x041b339c`,
  `AVIO_MOVR_HDMI_Notice 0x041b4870`, VD event flag 224). Whether the film look reaches the HDMI feed is not measured.
- See [OPEN-PROBLEMS.md](OPEN-PROBLEMS.md) for the live list.

## Credits

The display work was measured on hardware by the maintainer and by testers @kaweewattt, @Ameridru, @zctorbuildsthing,
@hxhc and @plasmasd. Cache-coherency and barrier findings that made the colour side safe came from @Muyky, @FuchaZ and
@angelevil-code. NOVA itself is by frxncyyy (GX80); GX80 NOVA's "draw band by band, outside the display path" is
the model NOVAX9 is moving back toward.
