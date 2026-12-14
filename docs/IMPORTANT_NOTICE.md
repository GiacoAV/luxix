# IMPORTANT NOTICE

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
  After swapping `GX9LDR.BIN`, take the battery out for about 30 seconds, then switch on, so memory clears and the new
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
- **An on/off flag is not the identity of the thing.** A state flag that only says "a film is active / none" cannot
  tell film A from film B, so a "did the film change?" check that reads only that flag fires on on-to-off but never on
  an A-to-B switch. Change detection has to compare the real identity (which film), not the on/off flag - the same trap
  as the saved-file change signature above.

---

Credit: the Panasonic Lumix firmware-research community - including flickering-star, @Muyky and @FuchaZ - whose shared work made the GX9 port possible.
