# Contributing to NOVAX9

Thanks for helping. NOVAX9 is a community firmware mod for the Panasonic LUMIX **GX9 (model MC282) only**.
Everyone is welcome - photographers, translators, testers and developers.

Before you start, read [IMPORTANT_NOTICE.md](docs/IMPORTANT_NOTICE.md) (safety) and [DEVELOPER.md](docs/DEVELOPER.md)
(how the project fits together and what is public today).

## What we welcome right now

- **Website, docs and i18n** improvements (this repo) - copy, design, accessibility, SEO, and new translations.
- **Hardware testing and reports** - install on your own GX9, tell us what worked, and share recovery experiences.
- **Film suggestions and looks** - film stocks or looks to add to the library, as a short description in an issue or
  as `.cube` LUT sets in the [`luts/`](luts/) folder (see [luts/README.md](luts/README.md)).
- **Bug reports and FAQ additions.**
- **Other LUMIX bodies (GX8, G90, ...)** - read-only research only. NOVAX9 itself stays GX9 only, but the colour
  engine ([`code/colour`](code/colour)), the design tokens ([`code/ui`](code/ui)), the payload interface headers and the LUT
  tools are not tied to the GX9: try them on a computer today. Run `tools/gx9_updinfo.py` on your body's firmware file
  and post the result in the [Other LUMIX bodies thread (Q&A #19)](https://github.com/hoangphi01/novax9/discussions/19).
  **Never put NOVAX9 files on another camera** - they are built for the GX9's addresses and can leave it unable to start.
- **Reverse-engineering** on the open bugs. The current open work is the live-view **geometry / display** bugs -
  the autofocus half-press stretch and the menu corruption/freeze (both look like a plane geometry value latched
  once and going stale) - tracked on the [issue tracker](https://github.com/hoangphi01/novax9/issues).
  Disassembly notes, a better model of the display/capture path, or a candidate fix are all welcome. The display
  map is public: [docs/GX9-DISPLAY.md](docs/GX9-DISPLAY.md) (read its hazards section first). The
  saved-photo / capture-path bug is **fixed in 0.1.3**, but its published map (the develop/capture addresses, what
  was tried and why each attempt failed) and the buildable skeleton (empty hook, preimage guard, offline check) in
  [`code/`](code/) stay as the worked example of the method - read [`code/HOWTO.md`](code/HOWTO.md). See the
  "Where to start" map in [DEVELOPER.md](docs/DEVELOPER.md).

The project opens up in *stages*, for safety (see docs/IMPORTANT_NOTICE.md). The colour / capture-path RE and the
install/boot loader *map* (DEVELOPER.md "How NOVAX9 loads") are open now because testers are already disassembling
the shipped binaries, so sharing them helps and enables nothing dangerous on their own. The content **key**, the
firmware-signing key, and the full loader/payload source are **not** public - so RE contributions are welcome,
but we cannot take ones that depend on that key material or turnkey source. More opens up as it becomes safe.

## Reporting issues - where things go

- **Questions** about installing or using NOVAX9 (not a bug, not code): [Discussions - Q&A](https://github.com/hoangphi01/novax9/discussions/categories/q-a).
- **Ideas and feature or film requests**: [Discussions - Ideas](https://github.com/hoangphi01/novax9/discussions/categories/ideas).
  [docs/SCOPE.md](docs/SCOPE.md) says what NOVAX9 takes on and what it does not.
- **Bugs and code**: a GitHub [issue](https://github.com/hoangphi01/novax9/issues/new/choose). The bug form asks for
  what we always need: the camera (GX9 / DC-GX7MK3), the NOVAX9 version from HOME -> About, the lens, the card, the
  steps, and a photo or short video. Blank issues are off, so the form is the way in.
- **Labels** we use: `bug`, `lens-specific`, `install`, `bootloop / IBIS`, `need more info`, `translation`,
  `help wanted`, `good first issue`, `resolved` (fixed and shipped, kept open for discussion).

## Pull requests

1. Fork, then branch from `main`.
2. Keep each PR focused on one thing.
3. For site copy, edit the page in `site/`: the inline HTML and the matching `data-i` entry in **every** language
   (`en`, `de`, `es`, `fr`, `it`, `vi`, `ru`, `uk`, `ja`, `zh`), then run `tools/build-site.py` and preview `_site/` (see `docs/LOCALIZATION.md`).
   Never commit `_site/`: GitHub Actions builds and publishes it.
4. Reuse the existing CSS classes; do not invent new elements for something a class already covers.
5. Commit messages follow **Conventional Commits**: `feat:`, `fix:`, `docs:`, `style:`, `chore:`, `refactor:`.
6. Read [DOCS_GUIDE.md](DOCS_GUIDE.md) first, and update the matching doc in the same change - see
   [docs/SAFE_RULE.md](docs/SAFE_RULE.md). Docs matter as much as code.
7. No emoji; use a short dash " - " (never an em dash); keep everything GX9-only and honest.
8. Open the PR against `main` with a short description of what and why.

## Safety and secrecy boundaries

- **The colour / capture-path RE is open** - the published develop/capture addresses and pipeline are fair to
  discuss in issues and PRs on the saved-photo bug. See the "Where to start" map in DEVELOPER.md for what is public.
- **Keep the still-private internals private** - the recovered **content key**, the **firmware-signing private
  key**, and the full loader/payload source (plus the simulator code and build tools) are not public.
  Do not post them, or ask for them, in an issue or a PR; they open up in stages as they become safe to share.
- **Never post an unverified flash or recovery procedure.** A wrong one can brick someone's camera.

## Licence

By contributing, you agree your contribution is licensed under **GPLv3** - the same licence
as the project (use, study, modify and share; do not sell the software itself).

## Be kind

Be respectful and helpful. NOVAX9 is an unofficial community project, GX9 only, not affiliated with or endorsed
by Panasonic, with no warranty.
