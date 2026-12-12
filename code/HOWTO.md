# HOWTO: build and verify a capture-path patch

A beginner's path from zero to a tested candidate fix. GX9 / MC282 only. You do not need a camera to start - and
you should not use one until a fix passes the offline check.

> **Note:** this HOWTO was written for the saved-photo bug, which is **fixed in 0.1.3**. It stays as the worked
> walk-through of the method - toolchain, target, candidate fix, offline check, PR - because that method is the
> same for any patch. For what is open now (the live-view geometry / display bugs), see the
> [issue tracker](https://github.com/hoangphi01/novax9/issues).

## 0. Read the safety line first

- [`../docs/IMPORTANT_NOTICE.md`](../docs/IMPORTANT_NOTICE.md) - what can go wrong and how to recover.
- [`../docs/SAFE_RULE.md`](../docs/SAFE_RULE.md) section 2 - what is public (the colour/capture-path RE) and what
  stays private (the key, the flash/boot internals, the full source). Never ask for or post the private parts.
- The hard "never do this" list is at the bottom of [`payload/gx9_public.h`](payload/gx9_public.h). It is written from our own
  failed builds. Breaking one corrupts JPEGs, floods re-develops, or risks the camera.

## 1. Get a toolchain

You need an ARM bare-metal compiler. On most systems:

- Debian/Ubuntu: `sudo apt install gcc-arm-none-eabi`
- macOS (Homebrew): `brew install --cask gcc-arm-embedded` (or use an LLVM cross-build)
- Python 3 for the offline check (standard library only - no packages to install).

## 2. Build the empty skeleton

```
cd code
./payload/build.sh
```

This should produce `payload/out/skeleton.elf` and `payload/out/skeleton.bin`. It builds the *empty* skeleton on purpose - if
this compiles, your toolchain is good. It is not a working NOVAX9 payload (the film engine and the loader are
not here, by design).

## 3. Understand the target

Read [`../docs/DEVELOPER.md`](../docs/DEVELOPER.md) "Where to start". The short version:

- Live view is graded by a firmware develop hook; the **stills/encode path is never routed through the colour
  engine**, so saved JPEGs are ungraded.
- The committer re-uploads a unit's LUT **only when a change-detection signature at `request+0xb70` differs**
  from the stored one. The stills unit is `request+0x00 == 1`; live view is `0`.
- So a fix has two parts: (a) get the film LUT onto the capture/encode path, and (b) make the `+0xb70`
  signature **change on a film switch** so the committer actually re-uploads it. A *constant* signature is the
  freeze - the exact symptom (switch film: live view updates, saved photos keep the first film).

The GX80 build upstream grades both live view and the file: its develop hook re-copies the LUT every change and
bumps a monotonic serial into that signature. Studying that is the best lead for the GX9 equivalent.

## 4. Write a candidate fix

- Put your logic in `cap_hook()` in [`payload/hook_skeleton.c`](payload/hook_skeleton.c). Keep it short and non-blocking -
  capture-path code can run per frame.
- Mirror the same logic in `candidate_signature()` in [`emu/sim_check.py`](emu/sim_check.py) so you can test it offline.
- Choose a **cold call site** to trampoline (never a hot per-frame body, never the flash hook). Record the exact
  bytes there from *your own* disassembly and put them in `PREIMAGE`/`PATCH`/`PATCH_SITE`. The install refuses
  unless the bytes match - that is the point.

## 5. Verify offline (do this before any camera)

```
python3 emu/sim_check.py
```

Unedited, it **fails** on purpose (the default signature is constant - the bug). Make `candidate_signature()`
depend on the selected film and it should pass: a switch changes the signature, the same film is stable, and the
layout keeps the `'L'` / `0x4c33` markers the committer looks for. A green offline check is the bar before HW.

## 6. Share it

- Open or comment on the pinned **`help-wanted`** issue with your approach, your offline result, and (if you
  tested on hardware) what the saved JPEG did - judged on a computer, not the camera's own review screen (that is
  a separate display path).
- If you send a PR, state the **expected preimage bytes** for the site you patched, and note which build you
  tested (`MC282.upd` vs `MC282e.upd`) - region builds differ.
- Follow [`../CONTRIBUTING.md`](../CONTRIBUTING.md): Conventional Commits, no emoji, GX9-only, honest.

Thank you. One good capture-path lead moves this further than anything else right now.
