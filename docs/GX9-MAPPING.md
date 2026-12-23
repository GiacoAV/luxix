# GX9 address map

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

The published GX9 (MC282, firmware 1.5) address map for NOVAX9, in one place: the install/loader addresses, the
memory and boot layout, and the input/dial map. Everything here is derivable from the shipped `GX9__V15.bin` /
`GX9LDR.BIN` or from a service-mode read, and the community (for example FuchaZ's `gx9-nova-lab`) has published the
same layout. Verify against your own disassembly or dump.

**Not here, and staying private:** the content key, the firmware-signing key, the EEPROM/flash write paths and the full
loader/payload source. See [SAFE_RULE.md](SAFE_RULE.md) for why. The display/compositor side (published 2026-12-15) has
its own map: [GX9-DISPLAY.md](GX9-DISPLAY.md).

Addresses are in the decrypted `program` region unless noted; file offset = address - `0x03e80000`. See
[DEVELOPER.md](DEVELOPER.md) for the narrative of how NOVAX9 loads and where to help.

## Install / loader addresses

| What | Address | Note |
|---|---|---|
| Policy halfword | `0x03f1801a` | `00` enforce signature / `01` accept unsigned; lives in `eep_fix` (and its mirror). The one-time unlock. |
| Retargeted BL | `0x0407d06a` | one stock `bl` repointed to the added loader |
| Added loader | `0x047e0000` | ~352 B in all-`0xFF` slack; the ceiling for the card payload |
| Card payload load | `0x04758000` | `a:\GX9LDR.BIN` is read here; a `GXLD` header (magic + size + entry offset), see [the header](#the-gxld-card-payload-header) |
| Preimage gate | `0x062191a8`, `0x0403f31e` | the loader reads the key-bitmap struct and checks the capture site still holds stock `0xfb37f7ff` before running (a wrong build refuses cleanly) |

The card payload installs the capture/live hook at `0x0403f31e` and the key-scan hook at `0x041b5c12` (see the input
map below), and reads `a:\NOVALUTS.BIN` (an `NLUT` pack).

### The `GXLD` card payload header

Any payload that the NOVAX9 loader runs is the file `a:\GX9LDR.BIN`. It starts with a 12-byte little-endian header:

| Offset | Size | Field | Rule the loader checks |
|---|---|---|---|
| `+0x00` | u32 | magic `0x444c5847` (`"GXLD"`) | must match |
| `+0x04` | u32 | `size` = loadable file length (no `.bss`) | `12 <= size <= bytes actually read` |
| `+0x08` | u32 | `entry_off` = entry point offset from the load base | `12 <= entry_off < size` |

**What the loader does, in order** (once per power cycle, after the card is mounted):
1. The flashed mount-task hook (`0x0407d06a`, loader at `0x047e0000`) spawns one worker thread named `NOVA`, at the
   lowest priority (`0x1f`), with an 8 KiB stack. It does this only once per power cycle (a spawn sentinel), only
   with a card present, and not at all if the colour/LUT site `0x0403f31e` no longer holds its stock `bl 0x0403e990`
   (word `0xfb37f7ff`): that is how the loader knows a payload is already running (or that the firmware is not the
   one it was built for).
2. The worker skips everything if DISP is held at switch-on (best effort; card out always gives a stock camera).
3. It reads `a:\GX9LDR.BIN` (read only, at most `0x80000` bytes) to `0x04758000` and checks the three header rules.
4. It cleans the data cache and invalidates the instruction cache, then calls `(0x04758000 + entry_off) | 1`
   (Thumb) with `r0 = 0x04758000`, from that worker thread.
5. If anything fails (no file, bad magic, a rule broken), nothing is called and the camera boots stock. This is also
   why a card that only holds a firmware update file is left alone.

**Rules for payload authors** (each one cost us a failed build or a crash at least once):
- **Link at `0x04758000` and stay below `0x047e0000`.** The file AND its `.bss` together must end at or before
  `0x047e0000` (557,056 B in total). `0x047e0000..0x047f0000` holds the loader itself, its spawn sentinel and the
  worker's stack and TCB; a `.bss` that runs into it overwrites the thread that is calling you. The 512 KiB read limit
  is never the binding one. NOVAX9 enforces this with a linker `ASSERT`.
- **`size` must equal the file length exactly.** A header that claims more bytes than the file holds is rejected
  silently (stock boot, no crash), which looks exactly like "the mod does not work". A trailing `ALIGN` outside a
  section is the usual cause: `objcopy -O binary` does not emit that padding. Check `len(file) == size` in your build.
- **Zero your own `.bss`.** The load region is the program image's `0xFF` padding, not zeroed RAM. One-time guards
  should compare against a magic value, never against 0.
- **Return from the entry.** You are called on the loader's worker thread: install your hooks (or start your own
  thread) and return. Do not busy-wait there, and keep stack use well under 8 KiB.
- **Never write to the card from the entry or a hook.** Reads are proven safe in this context; a write from this early
  worker corrupted a card's file system in our tests.
- **Patch firmware code only in RAM, behind a preimage check**, and after each patch clean the D-cache to the point of
  coherency and broadcast an I-cache / branch-predictor invalidate to all cores (the firmware's `0x043268e0` only
  covers the core it runs on; the GX9 has four).
- **Test a new build after a true cold boot** (battery out and back in with the card inside). A soft power-off keeps
  RAM, so the previous payload can stay resident and your new file seems to do nothing.
- NOVAX9's own payload puts its entry right after the header (`entry_off = 0x0C`). Anything between the header and
  `entry_off` is ignored by this loader, which is where an optional project-ID word could go later.
- **One package per card.** Other GX9 projects now build payloads for this same loader and use the same file names.
  The header does not identify a project, so keep only one package's files on the card at a time and replace the
  whole set when switching.

## Address spaces (three views of the same bytes)

The `program` component (ThreadX, the camera's main RTOS, where NOVAX9 hooks) is viewed three ways:

| View | Base | Used by |
|---|---|---|
| File offset | `0` | the decrypted `program` blob |
| Virtual | `0x03e80000` | code literals, `vaddr = file_offset + 0x03e80000` |
| Service / physical | `0x83e80000` | service-mode reads, `service = vaddr + 0x80000000` |

So file offset `0x9801a` is virtual `0x03f1801a` and service `0x83f1801a` - the policy halfword above.

## Component load map

The UPD package's components load to fixed destinations (list them yourself with
[`tools/gx9_updinfo.py`](../tools/gx9_updinfo.py)):

| Service addr | Component | Role |
|---|---|---|
| `0x80000000` | loader3 | early loader |
| `0x83e80000` | program | ThreadX RTOS - the camera core, where NOVAX9 hooks |
| `0x83f00000` | eep_fix | the self-restoring settings bank; the policy halfword `0x83f1801a` lives here |
| `0x847f0000` | postboot1 | the service-menu UI and ROM-backup labels (UTF-16) |
| `0x84c30000` | postboot2 | the EEPROM backup / restore facility |
| `0x853b0000` | postboot5 | the USB service-mode dispatcher |

There is also a Linux subsystem (zimage, rootfs, apu) that NOVAX9 does not touch. The `program` region holds runtime
copies of the EEPROM banks (UPDATE / ADJUST / FIX), reloaded from NOR flash at cold boot.

## Boot flow

Power-on runs the early loaders, which bring up two subsystems in parallel: the **ThreadX SMP RTOS** (`program`, on
the Cortex-A7 cores - the camera's UI, imaging and menus) and a **Linux subsystem** (networking and apps, which
NOVAX9 ignores). All of NOVAX9's work is on the ThreadX side.

## Walking the task list (RAM)

The runtime is standard ThreadX, so its own structures enumerate the firmware for you. The created-thread list head
is at `0x05ed1bd4` and the count at `0x05ed1bd8` (around 235 threads on 1.5). Each TCB carries a name pointer at
`+0x28` (into `program` rodata) and created-list next/prev at `+0x8c` / `+0x90`; walking the circular list names
every task and its entry function, which is the fastest way to turn addresses into meaning. These are read-only
runtime RAM addresses, not secrets.

## Input map (keys and dials)

The card payload reads the camera's buttons and both control dials at the **key-scan hook `0x041b5c12`** (scanner
`0x041b58a6`), which runs in every mode. These are the record-mode input globals, HW-confirmed on a real GX9. The
`0x0621xxxx` addresses are RAM; verify against your own dump. This is a **read** map - see the "never write" note at
the end. It documents nothing about the display/compositor layer.

### The key struct (`0x062191a8`)

| Field | Address | Notes |
|---|---|---|
| MAIN key bitmap (u32) | `0x062191a8` | the pressed-key bits - see the table below |
| SECONDARY (u32) | `0x062191ac` | ADC resistor-ladder keys + accumulator |
| Rear-dial counter (u16) | `0x062191d8` (MAIN+0x30) | absolute; one count per detent |
| Rear-dial delta (u16) | `0x062191d6` (MAIN+0x2e) | signed step this scan |
| Front-dial counter (u16) | `0x062191dc` (MAIN+0x34) | absolute; one count per detent |
| Front-dial delta (u16) | `0x062191da` (MAIN+0x32) | signed step this scan |

A rising count means one turn direction, a falling count the other; both dials share the sign, and one detent is one count.

### MAIN key bits (HW-confirmed)

| Bit | Button |
|---|---|
| `0x01` | shutter half-press |
| `0x02` | shutter full-press |
| `0x08` | UP |
| `0x10` | DOWN |
| `0x20` | RIGHT |
| `0x40` | LEFT |
| `0x80` | Q.MENU / Fn2 |
| `0x800` | DISP |
| `0x1000` | MENU / SET |
| `0x04000000` | rear-dial press |

Q.MENU (`0x80`) and DISP (`0x800`) also appear as ADC resistor-ladder keys in SECONDARY.

### The event pipeline

- Scanner `0x041b58a6` (hook site `0x041b5c12`) rebuilds the struct each scan.
- Event translator `0x041b5150` -> UI event word `0x06219228` (current) / `0x0621927c` (previous). Newly-pressed = current AND NOT previous.
- Cooked key-event global: `0x06219478`. Bit-to-button name table: `0x045563c4`.
- The dial counters come from the scanner's poll struct `0x05ecac60` (rear at `+0x08`, front at `+0x06`; a third encoder slot at `+0x0a` is unused on the GX9).

### Never write these

Writing the camera's own debounced input bytes fights the firmware's scan and is a known hazard (lockups, and the
stabiliser can twitch). NOVAX9 only ever **reads** them.

- The debounced direction/button bytes `0x062191b4..0x062191c3` (DOWN / LEFT / UP / RIGHT / SET / ...), and the maintained LVF/EVF state byte in the same block.
- To make the camera ignore a dial turned behind an open menu, zero the two u16 **deltas** (`0x062191d6` / `0x062191da`) inside your own hook - never the debounced bytes.
