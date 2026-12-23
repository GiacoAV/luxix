# IMPORTANT NOTICE

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

**Read this before using anything here.** NOVAX9 is an unofficial, community firmware mod for the Panasonic
LUMIX **GX9 (model MC282) only**. It is experimental. Modifying camera firmware and entering service mode carry
real risk - including a permanently bricked camera. Everything here is provided as-is, with **no warranty**; you
use it **entirely at your own risk**, and it is **not affiliated with or endorsed by Panasonic**. Never install
it on a GX80 / GX85 / GX7 Mark II.

NOVAX9 opens up in stages, because the GX9 is far riskier to modify than the GX80. Below are the first of our
field notes - the low-risk, hands-on findings that help owners and other researchers - shared as the project
goes. Deeper reverse-engineering internals stay private for now, for safety. More follows with each release.

> Install steps are in the [install guide](https://hoangphi01.github.io/novax9/install.html). Full battery; never
> interrupt a firmware flash.

> [!CAUTION]
> **`GX9__V15.bin` is NOT Panasonic's stock firmware** - it is the modified NOVAX9 build. You must **set the
> policy first** (the one-time unlock, Step 3 of the install guide) before flashing it; flashing it on a camera
> that has not been unlocked can fail or throw an error. Always do the steps in order - unlock, then flash. The
> filename has two underscores (`GX9__V15.bin`) - Panasonic's exact format, type it exactly.

> [!CAUTION]
> **Boot loop with a clicking or clunking sound - stop at once.** If the camera is stuck restarting and you hear
> a repeated click from inside, power is cycling the **IBIS** (sensor-stabiliser) actuator over and over, which
> can damage the hardware for good. Take the **battery and the SD card out together immediately**, wait about
> **20 seconds**, then put **only the battery** back (no card). Do not let it keep looping.

## GX9 service mode: entry, and how to tell it apart

- **Entry (global GX9):** hold **Right (the WB button) + Playback + AF** *before* switching power ON, with the
  mode dial on **P**; then, once it is on, press **AF + SET + Left**. From there you reach the service menu
  (ROM BACKUP, etc.). On the GX9 the right 4-way button doubles as WB, so "Right" and "WB" are the same button.
- **Service vs normal boot:** service mode shows a **black screen** and enumerates over USB as PID **`2370`**
  (vendor class `ff/a0/b0`). If you instead see live view or a "USB Mode" menu, you are in a normal boot
  (PID `2374` PTP / `2372` MSC) - the combo did not catch; power off and redo the timing.
- **The first service screen is not the menu.** Service mode opens on a page of counters (shutter count, power-on
  count and similar). Press **MENU/SET** to open the service menu; **ROM BACKUP** is on the wrench (setup) tab, last
  page, next to entries such as Level Gauge Adjust, Screen Capture and Version Info Disp. (Found and shared by
  EGuitarStar on Reddit.)
- **ROM BACKUP (DSC -> SD) writes three files** to the card root: `GX9F.TXT`, `GX9A.TXT` and `GX9U.TXT` (on a GX7
  Mark III the names start with `GX7M3`, for example `GX7M3F.TXT`; reported by a GX7 Mark III owner). Keep all three
  safe on a computer. NOVAX9 only needs the `F` file: the policy tool edits one byte of it, and the restore reads that
  exact name back - in capitals, `.TXT` included; a lowercase `.txt` can give a read error (one user got one, another
  did not), and on a Mac a rename that only changes the case may not stick (rename to another name first).
- **The restore entry is `SDALL -> DSC (ID CHECK)`**, in the same ROM BACKUP menu. We set the policy that way on our
  own GX9 and checked it with a second back-up: only the policy byte had changed. A user has since done the same.
  `SDALL -> DSC (FORCE)` also worked for one user, but it skips the ID check, so it is not needed.
- **No USB needed for the back-up.** The dump goes straight to the card, so the install never needs the service USB
  link; the USB notes below are for researchers only.
- **A yellow triangle at switch-off after service mode is a harmless service flag**, not damage. It is cleared from a
  separate service menu; the FAQ has the exact steps, and leaving it is fine.
- **Plug straight into the computer, not a hub** - over a hub the service device often does not enumerate
  reliably.
- **macOS:** no Zadig needed (that is a Windows tool); `pip install --user pyusb libusb-package` is enough.

## Field notes from the build (published in parts as the project opens up)

Hard-won findings from building NOVAX9, shared a few at a time. These are safe, hands-on lessons - they help owners
and other researchers without exposing the dangerous internals. More are added as the project opens up.

- **The camera's review is not the saved file.** The on-camera review (playback right after a shot) and the saved
  JPEG go through separate paths. To check whether a film look is really in the photo, open the saved file on a
  computer - the review screen can look different from what was written.
- **Never hook a per-frame function.** Wrapping a function that runs every frame, or on the image-processing commit
  path - even with a transparent, count-only wrapper - makes the camera miss its real-time deadline and silently
  garbles saved photos, while live view stays clean. Read state from a slow display hook instead, or patch only cold,
  config-time sites that run once per capture setup; never the per-frame hot path.
- **Guard every patch with a preimage check, and mind the region.** The 0.1.0 release ships both `MC282.upd` and
  `MC282e.upd`, which can be different region builds, so the same address may hold different bytes on another body.
  Record the exact bytes you expect and refuse to patch on a mismatch - that way a wrong body is a safe no-op instead
  of corrupting an unrelated function.
- **The saved-file colour is gated by a change signature.** The firmware re-applies a look to captures only when a
  small change-detection signature differs from the last one. If that signature stays constant, saved photos keep the
  first film of the session even as live view updates - the fix has to make the signature change on every film switch.
- **Card-out reverts everything.** A mistake on the capture path can garble photos, but it is not a brick: take the
  SD card out and the camera is stock again. Keep a spare card so you can test and recover quickly, and judge each
  change on the real saved files.
- **A card-only update needs a real cold boot.** The GX9's power switch is a soft power-off that keeps memory, so if an
  older NOVAX9 build is still in RAM the loader skips reloading the new card file and you may see no change at all.
  After swapping `GX9LDR.BIN`, take the battery out for 30 seconds to 1 minute, then switch on, so memory clears and the new
  build loads fresh.
- **Prove the binary changed before blaming the code.** When something "stopped working," first rebuild the last-good
  version and confirm its checksum reproduces, then compare. A deterministic build turns "did my change break it?" into
  a yes or no: here a build that looked dead was byte-for-byte identical to a working one, so the cause was the
  soft-power-off keeping RAM, not a code regression.
- **On a multi-core camera, a code patch has to reach every core.** The GX9 has several CPU cores, each with its own
  instruction cache. Flushing only the core you patched on is not enough: another core can keep running the old
  instruction, so a fix appears to "work sometimes." A code patch must be made visible to every core before you rely
  on it.
- **A crash can be a hardware hazard, not just a software one.** If modified code crashes inside a task the camera
  restarts automatically, the camera can fall into a restart loop that repeatedly powers the in-body stabiliser
  (IBIS), which you hear as a clicking or clunking. If that happens, stop at once: take the battery and the SD card out
  together, wait, then put only the battery back. Treat display and compositor code with extra care for this reason.
- **The display is composited across several processors.** What you see is assembled by more than one engine, so
  suppressing or redrawing a native overlay (the AF frame, focus peaking, or the live-view layer behind a menu) safely
  takes care and timing. This is why some display fixes are deliberately slow: a careless change there risks the
  restart and IBIS hazard above.
- **When the measuring tool fails, move the probe onto the card.** A value we needed (the battery level) required a
  service-mode read at two charge levels, and service mode stopped entering reliably on the developer's camera. The same
  reads work from the card build itself: a tester build that only *shows* the candidate values on screen needs no
  service mode, no USB and no special tool, and anyone with two batteries can settle it with two photos.
- **Learn a sibling camera's layout as a shape, not as addresses.** The GX9 shares a lot with the GX80, but its
  addresses moved. What carried over was the *shape* of the data - which fields sit next to which (the clock, then the
  card's free space, its cluster size, its state). Searching a memory dump for that pattern found the GX9 block at once;
  copying the GX80 offsets would have pointed at zeros.
- **One photo of on-screen values settles what reading the firmware only predicts.** Static reverse-engineering can
  narrow a question to a few candidates but cannot always pick between them. Putting the candidates on screen in a
  read-only tester build and asking for a photo decides it on real hardware in minutes, without writing anything.
- **Run every check at release, not just the usual ones.** A test harness that nobody runs breaks silently. At one
  release, an old check that was not in the habitual list turned out to have been broken for a long time; another caught a
  problem the usual checks missed. Every release now runs the full set.
- **A new memory read has to be modelled everywhere the code is tested.** When the build starts reading a new memory
  region, every offline model that runs that code has to know about it - one model passed while another crashed on the
  same read. And "this build only reads" should be a check that fails on any write, not a promise.
- **A second entry can wipe your "already running" flag.** On the GX9 a card-mount callback can run a mod's entry
  point a second time; if the entry clears its zero-initialised memory first, an "already running" latch kept there is
  lost and a duplicate task spawns on the same stack - this is what broke Wi-Fi transfer in a parallel mod. Keep the
  run-once marker in *initialised* data, re-check the site you patched, and have the card payload create no task of its
  own. Reading the other GX9 projects' bug reports against your own code the same day turns their bugs into your tests.
- **"It compiles and links" is not "the feature is on."** A converter can sit fully built inside the payload yet never
  be called by the model-specific entry file, so the linker may even strip it and the feature simply is not there on
  that camera. Grep for real callers in the target's own entry before assuming a feature exists; a host round-trip test
  proves the code is correct, not that it is wired in.
- **"Not ready yet" is not "failed" - a fallback that writes must wait for a definite failure.** Right after power-on,
  parts of the display are still being set up. A fallback that treats "not ready yet" the same as "permanently failed"
  and writes to the screen on the very first frame can paint while the camera is still drawing, giving a banded,
  see-through or split frame. A transient not-ready state should draw nothing; only a definite failure should trigger a
  fallback that writes; and bound every wait below the watchdog that would otherwise close the menu. (This is the
  early-open glitch fixed in 0.2.1.)
- **Swallow an exit key until it is released, not on the press.** Closing a menu the instant a button goes down is not
  enough: a still-held shutter reaches the camera on the next scan and can fire autofocus or a capture you did not want.
  Hold the key suppressed on every scan until the keypad is idle, and confirm the next fresh press passes through. (This
  is behind the half-press-to-exit in 0.2.1.)
- **A file with the right name is not necessarily your file.** Other GX9 mods use the same card file names, so a
  reader that trusts the name or a 4-byte magic can feed a foreign or damaged table straight into the camera's colour
  hardware. Check the header against what you shipped and every record against a checksum of the released one; on a
  mismatch, write nothing, keep the previous look and say so on screen.
- **Identify a record by its index, never by its content.** A film pack can hold the same table twice. A test that
  damaged "the record with this table" hit a duplicate and proved nothing; map the slot to its record through the
  code's own mapping, or damage every copy.
- **macOS leaves "._" twins on FAT cards.** Every file the Finder or `cp` copies to a FAT32 card gets a hidden 4 KB
  `._name` companion. A file list on the camera sees them as ordinary entries, so they can crowd out a capped list:
  skip any name that starts with `._`.
- **A scratch buffer shared by two features must be sized for the largest one.** A display strip grew by a few rows
  and ran past its shared buffer into the next variables; the result was full-screen striped noise in live view after
  an unrelated action. Size shared buffers for their largest user, and assert it at build time.
- **A key press belongs to the screen where it started.** When one screen acts on the press and the next on the
  release, a single press can act twice (open a screen, then apply and close it). Record where a press began and
  ignore its release anywhere else.
- **Every way into a screen must use the same opening path.** A shortcut that copied only half of the main opening
  sequence let the camera's own menu flash for a moment; the fix was one shared open function for every entry.
- **On a payload with a fixed memory ceiling, measure the free space after every feature.** Memory decides what can be
  added, so it is a design input like colour or layout: read the build's free-space line after each change and decide
  what a new feature pays with before drawing it.
- **A colour test must be asymmetric.** Swapping the two chroma channels leaves grey, mono, "invert both" and "swap
  both" looks unchanged, so those tests cannot catch it; only a warm or a teal-orange look shows the mirror. (Our
  0.2.x builds shipped with the channels swapped for exactly this reason; the convention is in CAPTURE-LUT-SPEC 4.1.)
- **Prove a code path runs before fixing it.** A fix applied to a path that had been disabled weeks earlier changed
  nothing on the camera; find the installer of a hook and confirm it is called before calling a bug fixed.
- **A file picker's accepted types are only a hint.** Drag and drop ignores them, so a converter must check the name,
  size and content itself before reading a file, and refuse what the camera's own parser would refuse.
- **An on/off flag is not the identity of the thing.** A state flag that only says "a film is active / none" cannot
  tell film A from film B, so a "did the film change?" check that reads only that flag fires on on-to-off but never on
  an A-to-B switch. Change detection has to compare the real identity (which film), not the on/off flag - the same trap
  as the saved-file change signature above.
- **A model check must list every regional name of the same camera.** The GX9 is sold in Japan as the GX7 Mark III:
  the same board and the same firmware file, but the camera reports its model as "DC-GX7MK3", not "DC-GX9". A gate
  that tests only "DC-GX9" (or just its first characters) refuses a real GX7 Mark III and lets any "DC-GX9-something"
  through. Match whole names from an exact list of every regional variant, and trust a report from real hardware over
  what the firmware image seems to say. (Thanks to @starcapeJio for the GX7 Mark III report.)
- **Custom content is added to the built-ins, never a replacement for them.** One mod read the built-in film pack only
  when no custom file was found, so a single stray custom LUT on the card hid every built-in film. Always load the
  built-ins, and keep custom lists separate with their own counts.
- **"Present" is not "valid" - list every file that opens, and show the bad ones.** Counting only valid files made a
  folder of damaged LUTs look empty, so the user would have seen "no LUTs" instead of "this file is damaged". Check
  each header when the list is read, not only when a look is applied, and show a damaged file greyed out with the
  reason.
- **Remember a file by its name, not by its place in a list.** The camera lists custom LUTs sorted A-Z, so adding a
  file on a computer moves everything after it. A favourite or a cached label saved as "slot 5" then quietly points at
  another LUT. Keep the file name as the identity, find the slot again by name, and show "missing" when the file is
  gone. We broke this rule a second time one day later with a cache: before keying any table, ask what the key means
  after the card changes.
- **What live view shows after a power-on must come from state that survives the power-on.** A soft power-off kept the
  applied colour table in memory but cleared the file names until the menu read them again, so the on-screen label
  fell back to a code ("C11") while the look itself was right. Keep the label with the thing it describes.
- **Clear per-press state wherever a screen ends.** Button state kept inside one screen's code is never reset when
  that screen is closed from somewhere else (a half-press exit, another key). A press that started on one screen and
  was released while the menu was closed came back as a phantom press on the next open. Clear it on every path that
  closes the screen, and test closing from every closer in the middle of a press.
- **Two requests on one mailbox must not cancel each other.** A background job (reading file names) and a user action
  (applying a LUT) shared one request slot, and each new request replaced the running one, so neither ever finished:
  hundreds of card reads, nothing applied. Give the slot a priority - background work never replaces anything, a user
  action waits for a running background job. Only a test that ran the real keys, task and loader together showed it.
- **When a default flips or shared code is refactored, build every variant.** Flipping a build default silently turned
  the tests of the old mechanism into tests of the new one; a refactor put a declaration inside one feature's `#if`
  block, so the build with that feature off stopped compiling. Pin the flags each test depends on, prove the new
  default is byte-identical to the explicit variant, and build every flag combination before the test run.
- **Search the neighbours before reverse-engineering or a hardware read.** Two of our agents spent half an hour finding
  an address that another GX9 project had published a week earlier, together with a real camera's memory dump that
  already answered one of the hardware reads we were about to ask for. Before any RE task, search your own notes, then
  fresh copies of the other GX9 and GX80 projects, for the address, the function and the subsystem word (in Chinese
  too). Only what is still unknown goes to RE; only what RE cannot settle goes to hardware.
- **A test must take its colours from the build under test.** A colour check had the default theme's colour written
  into it, so a second colour theme failed 4 of 62 screens that were drawn correctly. Detecting the theme from a
  string in the binary did not work either: the compiler turns a short string into plain instructions. Pass the build
  flags to the tests and read colours from the same token table the build uses - never a colour literal in a check.

---

Credit: the Panasonic Lumix firmware-research community - including flickering-star, @Muyky and @FuchaZ - whose shared work made NOVAX9 possible.
