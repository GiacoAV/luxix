# NOVAX9 capture-path workspace (`code/`)

A small, buildable starting point for working on the NOVAX9 colour / capture path. GX9 / GX7 Mark III
(**model MC282**) only.

> **Status:** the saved-photo bug this skeleton was first built around - saved JPEGs not carrying the film look -
> is **fixed in 0.1.3**. The skeleton stays here as the worked reference for *how* to build and verify a
> capture-path patch (toolchain, preimage guard, offline check); the method is the same for any patch. The
> **current** open work is the live-view **geometry / display** bugs (the autofocus half-press stretch and the
> menu corruption/freeze) - see the [issue tracker](https://github.com/hoangphi01/novax9/issues).

This is **not** the full NOVAX9 firmware. It is an empty skeleton - the *shape* of a capture-path patch - so a
new contributor can get a toolchain working, understand the target, try a candidate fix, and verify it offline
the way the maintainer does. The project opens up in stages; this is the public capture-path slice.

## What is here

Laid out like the real workspace: `payload/` holds the source you build, `emu/` holds the offline invariant check,
and `verify/` holds a key-free flash-safety check anyone can run on a firmware image.

```
code/
  HOWTO.md              Start here. Toolchain -> build -> target -> fix -> offline check -> PR.
  colour/               (2026-12-20) The NOVAX9 colour engine - the same C the camera build links, with host tests.
                        Each file says whether it is NOVAX9's own or from NOVA (see colour/README.md, ../NOTICE.md).
  ui/                   (2026-12-20) The design tokens (ui_tokens.py -> nova_style.h, tokens.css, UI_TOKENS.md) and the
                        GX9 font bake (mkassets_gx9.py, fontpack.h, Barlow under the SIL OFL).
  payload-api/          (2026-12-20) The payload interface headers (looks, FINE-TUNE, recipes, quick switch, settings,
                        custom-LUT loader) and the film-pack identity (gen_packcrc.py -> nova_packcrc.h).
  payload/              The ARMv7 payload you compile.
    hook_skeleton.c       Freestanding stub: an empty cap_hook body + a preimage-guarded install. Fill in the TODO.
    gx9_public.h          Published capture/develop-path addresses + the hard safety line (copy of the docs/DEVELOPER.md map, which is authoritative).
    preimage.h            The one safety habit: verify the bytes before you patch them. Refuse on mismatch.
    build.sh, payload.ld  Build the empty skeleton into a .bin with an ARM bare-metal toolchain, to confirm your setup.
  emu/
    sim_check.py          Pure-Python offline check of the freeze invariant (a film switch must change the signature). No dependencies.
  verify/
    verify_flash_safety.py  Key-free: checks a GX9__V15.bin changes ONLY the allowed partitions and every locked one (bootloaders, EEPROM calibration, storage) is byte-identical to Panasonic stock.
    stock_partitions.json   SHA-256 of each stock partition's ENCRYPTED bytes (no content key used or needed).
```

## What is NOT here (and must not be added)

The **install / flash / boot** internals (the firmware hook site, the loader install mechanism) and the **rest of the
loader/payload source** (the runtime behind `payload-api/`: hooks, display, interface, card loader - next, after 0.3.2). Those stay private for safety - a wrong flash can brick a camera.

The **content key is not something we hand out, and you should not want ours.** Cameras differ, so the safe path
is to **recover your own key material from your own GX9** and work with that - a key lifted from someone else's
unit is the wrong one to trust on yours. We do not publish the extraction method here (it is part of the private
service/boot internals); that opens up in stages. Never post a key, or ask for one, in an issue or a PR.

See [`../docs/SAFE_RULE.md`](../docs/SAFE_RULE.md) section 2 for the authoritative line. Do not add any of the
above to this folder.

## Before you touch a camera

Read [`../docs/IMPORTANT_NOTICE.md`](../docs/IMPORTANT_NOTICE.md). Develop and verify **offline first**
(`emu/sim_check.py`); the maintainer does, because the symptom is hard to reproduce by hand. NOVAX9 is an unofficial,
GX9-only community project, not affiliated with Panasonic, with no warranty.

## The capture-path bug, in one line (solved in 0.1.3 - kept as the worked example)

Live view is graded; the stills/encode path was never routed through the colour engine, and the committer only
re-uploads the LUT when a change-detection signature at `request+0xb70` differs. The fix mirrors the live grade
onto the capture path **and** makes that signature change on a film switch. The full map and everything that was
tried (and why each attempt failed) is in [`../docs/DEVELOPER.md`](../docs/DEVELOPER.md) "Where to start" - a good
model for attacking the next bug the same way.
