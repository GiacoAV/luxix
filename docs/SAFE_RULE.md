# Safe rules

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written.

The rules that keep this repository and its live site healthy. Follow them for every change. GX9 only
(model MC282). For firmware and service-mode risk, read [IMPORTANT_NOTICE.md](IMPORTANT_NOTICE.md) first.

This file starts with the rules that stop the public site from breaking. The hardware-side DANGEROUS rules -
the operations that can brick a camera - are added here in stages, as the project opens up, so there is one
place to look before any risky change.

## 0. Read `DOCS_GUIDE.md` first, and keep docs current

- **Start every task by reading [DOCS_GUIDE.md](../DOCS_GUIDE.md)** - the dictionary of every file here - so you
  touch the right files and know where each kind of change is recorded. This applies to the private firmware
  repo too: read its `DOCS_GUIDE.md` first.
- **When a task changes something, update the matching doc in the same change.** Docs are as important as code,
  not an afterthought - a change that is not written down did not happen. A fix updates the lessons log, a
  feature updates the changelog/diary, moved files update `DOCS_GUIDE.md` and the structure listings, and so on.

## 1. Do not break the live site

The site is built from `site/` by GitHub Actions and served by GitHub Pages. The published URLs (for example
`install.html`, `/ja/install.html`, linked from the release notes) must keep working.

- **Never move or rename a page or a published path under `site/`** (a `.html` page, `assets/`, `robots.txt`) or
  one of the copied folders (`demo/`, `luts/`, `docs/`, `code/`, `contrib/`). Moving any of them changes a public URL
  and breaks every link already shared. (The 2026-12-18 move of the sources into `site/` kept every URL.)
- **Keep the GitHub-standard files at the root:** `README.md`, `LICENSE`, `CONTRIBUTING.md`. GitHub shows them
  in its own tabs only from the root.
- **Developer docs live in `docs/`.** This file, `IMPORTANT_NOTICE.md`, `DEVELOPER.md` and `WEB_STATUS.md` are
  reference, not pages, so they go under `docs/` and never need a stable URL.
- **When you do move a `.md`, fix every link in the same change.** Update the cross-references, then run a
  broken-link check before you commit:

  ```
  # fails loudly if any relative .md link points at a missing file
  python3 - <<'PY'
  import re, os, glob
  bad = []
  for f in glob.glob("*.md") + glob.glob("docs/*.md"):
      base = os.path.dirname(f)
      for m in re.finditer(r'\]\((?!https?://)([^)#]+\.md)(?:#[^)]*)?\)', open(f, encoding="utf-8").read()):
          p = os.path.normpath(os.path.join(base, m.group(1)))
          if not os.path.exists(p): bad.append((f, m.group(1)))
  print("BROKEN:", bad or "none")
  PY
  ```

- **New pages go in `pages/`,** never at the root - the root is only the already-published pages, which never
  move. Copy `site/pages/_template.html` (or `site/pages/blog/_post-template.html`). A new page starts `noindex` and out
  of the sitemap; when it is finished and linked, flip robots to `index, follow`, add it to `PAGES` in `tools/build-site.py` (the sitemap follows) and the
  footer nav, and list it in `DOCS_GUIDE.md`. See `pages/README.md`.
- **The dangerous blueprint never goes on the site** - the content **key**, the **install/flash/boot** internals
  (the firmware hook site, the loader mechanism), and the **full loader/payload source** stay in the private repo
  (`BLUEPRINT.md`). The **colour / capture-path** RE for the saved-photo bug (fixed in 0.1.3) is the owner-approved, scoped
  exception that may be shared (see §2 below and `DEVELOPER.md`). When unsure, it stays private.

## 2. Writing and docs

- **English** for all docs, commits and code. (User-facing site copy is in English, German, Spanish, French, Italian, Vietnamese, Russian, Ukrainian, Japanese
  and Simplified Chinese through the site's own build, `docs/LOCALIZATION.md`; these repo docs are English.)
- **No emoji.** Use GitHub alerts or the site's Lucide icons instead.
- **Short dash** ` - `, never an em dash.
- **Mind the disclosure line (it is nuanced, not "all private").** The **colour / develop / capture-path**
  reverse-engineering for an open bug may be shared (addresses, pipeline, what was tried), and so may the
  **install/boot loader MAP** (the policy byte, the `0x0407d06a` loader shim, the card-load flow + `GXLD`/entry
  ABI) - both are owner-approved and are already derivable from the shipped binaries (testers have published
  them). Since 2026-12-15 the **display map** ([GX9-DISPLAY.md](GX9-DISPLAY.md)) is public too, and since 2026-12-17 the
  **host-side LUT tool** (`tools/novalut/`: `s5l.py`, the approximate Lightroom preset model `lr.py`, golden vectors) and the **colour convention**
  ([CAPTURE-LUT-SPEC.md](CAPTURE-LUT-SPEC.md) section 4.1). Never copy NOVA code (frxncyyy) into this repo - link it
  (`cube2gx3.py` is git-ignored in `tools/novalut/`). But **never publish**
  the recovered content **key**, the **firmware-signing private key**, or the
  **full loader/payload source** (nor the simulator code / build tools). Those are key material or turnkey brick
  risk. When unsure, it stays private. See [DEVELOPER.md](DEVELOPER.md) "How NOVAX9 loads" for what is public and
  `RESPONSIBLE_RELEASE_CONTEXT.md` (private) for the authoritative line.
- **Strip EXIF/GPS from every photo before committing it.** Phone photos carry GPS location and device details -
  re-encode them clean (the home-page `demo/` shots were stripped this way) so publishing never leaks where or on
  what they were taken.

## 3. Commits

- **Conventional Commits:** `feat:`, `fix:`, `docs:`, `style:`, `chore:`, `refactor:`.
- **No attribution or "generated with" lines** in commits, PRs or the README.

## 4. DANGEROUS rules (hardware)

These are the operations that can brick a camera or damage hardware. They are added here in stages, from the
private firmware project, as each becomes safe to share.

- Never flash without a full battery and owner approval - a half-flash can brick the camera.
- `card out = stock GX9` is the safety net: the runtime lives on the SD card, never only in flash. Keep it
  that way so a bad card is always recoverable by removing it.
- **Boot loop + clicking/clunking sound = IBIS actuation. Stop immediately.** A repeated click during a boot
  loop means power is cycling the IBIS (sensor-stabiliser) actuator over and over and can damage the hardware
  for good. Pull the battery and the SD card out together at once, wait ~20 seconds, then reinsert only the
  battery. Never knowingly ship a card build that can trip this.

_More DANGEROUS rules are added with each release._

## 5. For contributors and testers (keep your camera - and others' - safe)

If you are testing patches or experimenting toward a fix (e.g. the saved-photo / capture-path bug), these keep
you and everyone who tries your work safe. Read [IMPORTANT_NOTICE.md](IMPORTANT_NOTICE.md) first.

- **Prefer card-side experiments; keep `card out = stock`.** The runtime lives on the SD card. Do your work in the
  card-side payload wherever possible so pulling the card always recovers a stock GX9. Never make a change that
  only lives in flash with no card-out escape.
- **Preimage-guard every patch.** Before a patch writes to a firmware site, verify the exact stock bytes it
  expects there; if they do not match, **no-op** (do nothing) instead of writing. This is what makes a wrong
  camera, firmware version or region build a safe no-op rather than a mis-patch - essential because the
  capture-path hook site may differ between `MC282.upd` and `MC282e.upd`. State the expected bytes in your PR.
- **Never hook a hot (per-frame) function.** Wrapping a per-frame path (e.g. the stills builder `0x041c7e80`)
  corrupts saved JPEGs through timing and can destabilise capture. Hook once-per-shutter / once-per-event cold
  sites only.
- **Never write display-compositor / OSD plane-enable or IBIS-related registers.** These can trigger a boot/
  restart loop and actuate the IBIS unit - see the IBIS boot-loop rule above and the measured list in
  [GX9-DISPLAY.md](GX9-DISPLAY.md) section 7. If a boot loop clicks/clunks, pull
  battery + card together, wait ~20s, reinsert battery only.
- **Say what you tested on.** In your PR/report, give the camera model region (CN `国行` vs other), the firmware
  file you flashed (`MC282.upd` / `MC282e.upd`), and how you verified (pixel-check the saved file, not just camera
  playback). Behaviour differs by region/unit, so this context is what makes a report usable.
- **Do not reconstruct or post dangerous material.** The content key and the install/flash/boot internals are
  private for safety - please do not try to reverse, publish or request them. Share colour/develop-path findings,
  not key material or the flash path.
- **Test incrementally and keep a recovery path.** Change one thing at a time; keep the last known-good
  `GX9LDR.BIN`; know the reboot-loop recovery before you flash anything.
