# GX9 capture-LUT interface spec

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

A standalone spec of the hardware 3D-LUT interface on the Panasonic LUMIX **GX9 (model MC282), firmware 1.5
(`0x0151`)** - the contract an independent payload uses to grade live view and saved JPEGs. It is deliberately a
*spec*, not source: it contains no content key, no firmware-signing key, no loader/boot internals, and no engine
code. All addresses are in the decrypted `program` region (load base `0x03e80000`; file offset = address -
`0x03e80000`). Verify against your own disassembly before use.

This consolidates what the GX9 reverse-engineering community (NOVAX9, [@Muyky](https://github.com/Muyky),
[@FuchaZ](https://github.com/FuchaZ)) has independently converged on, so an independent project has one place to read
it. If it disagrees with your own hardware measurement, trust the hardware.

## 1. One funnel for both live view and the saved JPEG

There is a single hardware 3D-LUT MMIO funnel for **both** live view and the still JPEG:

```
HW 3D-LUT MMIO  <-  0x04040d18 / 0x04046828
  <-  0x0403e87e  (LUT3D_WRITER / committer)
  <-  0x0403e990  (LUT3D_PUSH)
  <-  callers (below)
```

Grade at the push and you grade both the preview and the file - no separate encode path.

## 2. Apply callers

`0x0403e990` (`LUT3D_PUSH`) is reached from two sites:

| Site | Instruction | Reached for | On entry |
|---|---|---|---|
| `0x0403f31e` | `bl 0x0403e990` (orig word `0xfb37f7ff`) | **live view + still capture** (the dispatcher path) | `r0` = the section pointer `sec` |
| `0x0403f7b6` | `b.w 0x0403e990` (tail, `LR = 0x0403e07a`) | **playback / auto-review** (a display develop that re-runs on every mode re-entry) | `r0` = `sec` |

To grade captures and live view, intercept the **`0x0403f31e`** caller. The **`0x0403f7b6`** path is playback: if you
grade there too, un-graded photos get re-graded on review. Because the funnel bakes the LUT into the saved JPEG, the
file is already graded, so leaving playback alone makes the review screen match the saved file 1:1. (If, on some
body, review re-enters the capture caller, gate on the UI-mode register `*(u16*)0x05ec0b4c`: `0x1001` = live view,
`0x3001` = playback.)

## 3. The section (`sec = image + 0x14e4`)

On entry `r0` is `sec`, the LUT section inside the image struct. Fields:

| Offset | Size | Meaning |
|---|---|---|
| `sec + 0x00` | u32 | **unit** (`0` = live view, `1` = stills). **Leave it alone** - the firmware populated it. |
| `sec + 0x04` | u32 | **flags** (see below). |
| `sec + 0x06` | u16 | `0`. |
| `sec + 0x08` | u32 | **mode** = `7` (custom 9x9x9 LUT). |
| `sec + 0x0c` | 2916 B | **729 nodes**, `u32` each: `node = y | (cr << 16) | (cb << 22)` (Venus 8-sublattice packing). |
| `sec + 0xb70` | 8 B | **change-detection signature** (see section 5). |

### Flags (`sec + 0x04`)

`0x0403e990` reads the flag word as independent bits `0`, `1`, `3` (**bit 2 is ignored**). The only bit that differs
between the two values the community has tried is **bit 1 = luma (Y) through the LUT**:

- `0x05` (bits 0,2) - chroma only; the **luma Y channel is dropped**. A chroma-only look still "works" and hides this.
- `0x07` (bits 0,1,2) - **full Y + Cb + Cr**. Use this for a complete grade.

A decisive on-hardware A/B is a **pure-luma** LUT (Y inverted, Cb/Cr identity): it shows nothing at `0x05` and a
photographic negative at `0x07`.

## 4. Writing the nodes

Copy your 729-node packed table into `sec + 0x0c` and set `mode = 7` and `flags = 0x07`. Re-copying every call is
fine - the hardware upload is still skipped when the signature is unchanged (section 5), and `0x0403e990` is called
at a low cadence. Do **not** touch `sec + 0x00`.

### 4.1 Which channel is which - and the mirrored-colours trap

Published 2026-12-17 (NOVAX9 0.3.0, hardware-verified). This is the one colour convention NOVAX9 uses for every table
it makes or reads; it is **the same as the GX80's NOVA `lut3d_pack`**, labels included.

- **Node word:** low `u16` = **Y** (6 bit), high `u16` = **Cr | Cb << 6**. In one `u32`: `y | (cr << 16) | (cb << 22)`
  (the table in section 3). The low six bits of the high half are **Cr**, the high six are **Cb**.
- **Node order (729 nodes):** outer axis **Y**, middle **Cb**, inner **Cr**: node `(iy*9 + icb)*9 + icr`.
- **Lattice:** node `n` of every axis sits at code `min(255, 32n)` (0, 32, .., 224, 255); chroma neutral = node 4
  (code 128). A node value `v` (6 bit) reads as code `4v` up to 56, then `224 + (v - 56)*31/7` (63 -> 255).
- **Colour space:** BT.601 full range (JPEG), Kr 0.299, Kb 0.114: `R = Y + 1.402 Cr`, `B = Y + 1.772 Cb`.

**The trap.** Swap the two chroma labels and every look is **mirrored** (warm saves cool, a teal look turns
orange-ish), but nothing looks *broken*: the live view and the saved JPEG are wrong in the same way, and every
*symmetric* test passes - mono, a full chroma invert, a Cb/Cr swap, a luma invert. NOVAX9 shipped with the labels
swapped up to 0.2.3; it was caught only when an owner shot "Warmth max" on a GX9 and the JPEG came out cool. Fixed in
0.3.0.

**A test that catches it** (do this before trusting any new packer, converter or file reader):

1. Build three **asymmetric** looks: *+red only* (raise Cr), *+blue only* (raise Cb), and *warm* (Cr up, Cb down).
2. Apply each on the camera and save a JPEG. Judge on a computer, not on the camera's review screen.
3. *+red* must come out red, *+blue* blue, *warm* warm - in the live view **and** in the file. If red and blue trade
   places, your labels are swapped.

Credit: the convention is the GX80 NOVA pack by frxncyyy; the GX9 node layout was mapped together with the community
(see Credits).

## 5. The change-detection signature (`sec + 0xb70`)

The committer only re-uploads a unit's table to the hardware when the 8-byte signature at `sec + 0xb70` differs from
that unit's stored copy. A **constant** signature freezes the saved file on the first film of a session (live view
updates, but captures keep the first look). Use a **monotonic serial** that changes on every look change:

```
byte 0..2   = serial[23:0]          (compared)
byte 3      = 'L'                    (NOT compared - free to use)
byte 4..5   = u16 = 0x5800 | serial[31:24]   (compared)
byte 6..7   = u16 = 0x4c33           (compared - a magic that never collides with a firmware signature)
```

The comparator is **`0x0423c628`**: it compares bytes `0,1,2` and the two `u16` at `+0x04`/`+0x06`, **ignores byte
3**, and checks against the per-unit cache **`0x06359738[unit]`**. A different signature returns "changed" and
triggers the hardware upload for that unit. Keep your counter bits out of byte 3.

**Verifying on hardware** that "signature changed -> table re-uploaded" without judging by eye: make one look's
table a distinctive, unmistakable transform (e.g. the pure-luma negative above), switch to it, and confirm the
saved JPEG - read on a computer - carries it; then switch away and back and confirm it re-applies each time. If the
file follows the look across switches, the re-upload path is live.

## 6. What counts as "HOT" (do not hook)

Hardware-proven off-limits, because wrapping them corrupts saved photos via timing:

- `0x04230a02` - the ISP-commit driver (~1236 calls/s).
- `0x041c7e80` - the stills section builder (per-frame, on the capture develop path).

Rule: never trampoline a function that fires more than a few times per second, **or any function on the
capture/ISP commit path** - measure the fire-rate first. The apply caller `0x0403f31e` is safe because it is a
call-site patch on a low-cadence dispatcher, not a hot per-frame body. A key-path function at ~20-30 Hz is
borderline: tolerable only if it is a transparent wrapper that is **not** on the develop path.

## 7. Safety

- **Preimage-guard every patch.** Confirm the original bytes (e.g. `*(u32*)0x0403f31e == 0xfb37f7ff`) and the
  identity (model `"DC-GX9"` @ `0x03f1c020`, version `0x0151` @ `0x03f60002`) before writing; refuse cleanly on a
  mismatch, so a different regional/version package is a safe no-op.
- **This spec carries no key material and no loader/boot internals.** It enables a grade, not an install.

## Credits

Converged independently by NOVAX9, [@Muyky](https://github.com/Muyky) (hardware-verified the single-funnel grade and
the signature), and [@FuchaZ](https://github.com/FuchaZ) (the playback LR-split and the comparator detail), building
on the original GX80 [NOVA](https://github.com/frxncyyy/nova).
