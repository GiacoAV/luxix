# WEB_STATUS - NOVAX9 public landing site

> **Name:** From 2026-12-23 the project is renamed LUXIX, with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written. The site itself says
> LUXIX since 2026-12-23; NOVAX9 stays only where it names what builds up to 0.3.1 show on the camera.

Living tracker for the public site (`github.com/hoangphi01/luxix`, served at
<https://hoangphi01.github.io/luxix/>). This is the PUBLIC repo: the landing site + the release materials.
No reverse-engineering addresses, loader/payload internals or keys live here. When in doubt, leave it out.

**Last updated:** 2026-12-23

**Current versions:** latest **0.3.1** (released 19 Dec 2026); stable **0.2.3** (the rollback). The one-time firmware
stays in the 0.1.0 release.

## LUT converter: colour match (2026-12-23)
- Each converted row shows "Colour match on NOVAX9: N% (estimated)" and a thin bar (`assets/js/meter.js`, new; two
  page-local CSS rules `.cv-row .meter`; the bar is aria-hidden, the number is in the text). The number: 4,913 test
  colours (the 17x17x17 sRGB grid) go through NOVAX9's model of how the camera applies a LUT; it is the share within
  CIEDE2000 2 of the file on a computer, a whole percent, 100 only when every colour passes. It follows the format
  buttons (.CUB / .S5L) and is worked out once per file and format (a new name keeps it). The note after the preset
  paragraph says it is an estimate, not measured on a camera.
- Presets: the same number against the converter's own model, plus "Approximate: N of M preset settings carried over."
- Black-and-white looks show no bar and no number (`BW_POLICY = "hide"` in meter.js): grey output, or since
  2026-12-23 one tint per lightness (toned looks: sepia, selenium, split toning; `TINT_C` in meter.js). The note says
  "Black-and-white looks, plain or toned (sepia, for example), show no match estimate yet." A row that fails to
  convert shows no bar either; its line says the reason once, in the page's language (the engine's English words only
  when no translated sentence fits).
- Copy: the site no longer says a .cube is converted "exactly" (converter note, FAQ, home-page footnote, README), in
  every language.
- `tools/novalut/test_convert.mjs` checks meter.js against `expect_meter` in `vectors.json.gz` (the same table bytes
  and colour count, statistics within 1e-9) and the settings count against `expect_count`.

## Christmas theme, landing page only (2026-12-20)
- The theme CSS lives in `site/assets/css/site.css` (the `CHRISTMAS THEME` block, site.css v=25). The landing page turns it
  on with its switch; `pages/christmas.html` (12 Christmas screens from the real payload, `assets/img/xmas/`) has
  `<html class="xmas">` fixed, no switch. Every other subpage stays Classic. `html.xmas` re-points the site variables to the camera theme
  (evergreen surfaces, snow ink, gold stays the accent, red for the wordmark and decoration). Garland on the header and
  footer, slow snow behind the content (static under reduced motion).
- On by default. The icon-only nav button `#theme-btn` (reuses `.nav-btn`; palette / sparkles; its translated name goes to aria-label + title) switches to Classic and back;
  the choice is kept in `localStorage` `novax9-theme`. Labels `th-classic` / `th-xmas` in all 10 languages.
- To retire after the season: on the landing page delete the pre-paint script under `theme-color`, the button, its
  script and the two dict keys; the CSS block in site.css can stay for pages/christmas.html.

## Post-release stale sweep (2026-12-20)

Pre-release wording removed now that 0.3.1 is out: the FAQ question "When is it coming out?" is now "Is it out yet?
Where do I download it?" and the FAQ meta description says where to download it, in every language; the home's 0.2.0
HOME caption no longer carries the "(in 0.3.0 every tile opens)" note; README says "experimental" (no longer
"experimental pre-release"). The tour stage images `gx9-home`, `gx9-homebar`, `gx9-custluts` now show the 0.3.1
screens (HOME page 1 with PHOTO / VIDEO "soon" and the page dots); the quick-switch screen is unchanged in 0.3.1.

## 0.3.1 sweep (2026-12-19)

Swept for 0.3.1 in every site language (en, vi, ja, zh, de, fr, it, ru, uk, es): `changelog.html` (0.3.1 Latest entry
`#v031`, 0.3.0 keeps its dated entry, "What is next - 0.3.2"), `get-started.html` ("New in 0.3.1", v0.3.1 download link,
0.2.3 stable rollback unchanged), `install.html` (update steps: About NOVAX9 now under SETTINGS; 5 new `#controls`
rows - DETAIL, FINE-TUNE, page 2 wheel + Reset all..., the dial rule, DISP. info), `pages/guide.html` (12 sections: new
DETAIL, FINE-TUNE, colour wheel and quick-switch FINE-TUNE; screens re-rendered into `assets/img/v031/`), `faq.html`
(new "Can I fine-tune a look?" Q&A, version answers to 0.3.1; JSON-LD generated from the visible Q&A), `index.html`
(the "New in 0.3.1" showcase, carousel pictures, safety stats 0.3.1 / 109 checks, JSON-LD version),
`pages/safety.html` ("How 0.3.1 protects your camera", anchor `#v030` kept; HDMI hands-off; reserve and checks
updated), `pages/limitations.html` (cut-short film descriptions fixed in 0.3.1; #5 could not be reproduced by a
tester on 0.3.0, still open; #9 and the AF-lens flash still open in 0.3.1), `documentation.html`,
`pages/contribute.html`, `README.md`, `docs/OPEN-PROBLEMS.md`, `DOCS_GUIDE.md`. `0.3.0` stays where it states
history ("since 0.3.0", the 0.3.0 changelog, the converter's format note).

## 0.3.0 sweep (published 2026-12-17)

Swept for 0.3.0 (EN + VI in step): `changelog.html` (0.3.0 Latest entry; 0.2.3 stays Stable), `install.html`
(new-in callout, update steps, 8 new control rows, the CUSTOM LUTS section `#custom-luts`), `get-started.html`
("New in 0.3.0" list, v0.3.0 download link, 0.2.3 stable rollback), `faq.html` (updated answers + 5 new Q&A incl.
"Is NOVAX9 safe for my camera?", FAQ JSON-LD in step: 24 = 24), `pages/safety.html` ("How 0.3.0 protects your
camera", `#v030`), `documentation.html`, `pages/limitations.html` (i16 / i18 "still open in 0.3.0"; nothing closed,
no new rows), `README.md` (badges, headline, What's new, Status rows), `luts/README.md` (how to load the sets),
`docs/OPEN-PROBLEMS.md`, `DOCS_GUIDE.md`.

Published 2026-12-17 (0.3.0): markers resolved, release date set, converter indexed + in the sitemap, home page
redesigned. Remaining items below are post-0.3.0.

Pre-publish checklist [historical, 0.3.0 - all done]:
- [x] GitHub release **v0.3.0** created (GX9LDR.BIN + NOVALUTS.BIN + SHA256SUMS + notes); every `publish with v0.3.0`
      marker resolved (release date, v0.3.0 links).
- [x] RECIPES shipped in 0.3.0; the recipes lines stay.
- [x] **Converter page** live at `pages/convert.html` (page-scoped CSS, owner OK), indexed and in the sitemap, linked
      from install `#custom-luts`, the FAQ custom-LUT answers and luts/README.
- [x] `index.html` swept: the 0.3.0 home page.
- [x] `docs/OPEN-PROBLEMS.md` stale lines closed: #11 battery address and #7 power-on signal marked done (0.2.3),
      #12 restart test done (0.2.1), display section lists only what is open now.
- [x] Release-time checks: html.parser over every page, FAQ JSON-LD count = visible Q&A, `tools/check-icons.py`,
      `tools/build-footer.py --check` (now `tools/build-site.py --check`), no emoji / em dash.

## Hosting

- GitHub Pages, source = **GitHub Actions** (`.github/workflows/pages.yml`, since 2026-12-18): every push to `main`
  runs the checks, builds `site/` into `_site/` (every language) and deploys it. Built pages are never committed.
- Custom domain: none. HTTPS enforced.
- `index.html` is the home; the other root pages and the subpages under `pages/` share the header, footer, CSS and
  i18n. Published pages never move (their URLs are shared).

## Pages

| Page | Purpose | Status |
|---|---|---|
| `index.html` | Home (0.3.1): safety ribbon, the scroll tour "How it works" (a real GX9 back turns flat; 5 steps ring the buttons and swap the screen; step dots are buttons, captions name the screen), "Is this your camera?" (real front + back photos), "New in 0.3.0" showcase, "And more on the camera" carousel, "How NOVAX9 protects your camera", On real hardware (Gallery button), Open & free, credits | Live |
| `get-started.html` | Onboarding (rebuilt 2026-12-23): Is this your camera?, What NOVAX9 adds (stock 1.5 vs NOVAX9 table, `#compare`), How it works, Is it safe?, What you need, The install in 6 steps, Downloads (`#downloads`), one help line | Live |
| `install.html` | Full install guide: download, back-up, Step 3 OS tabs (`gx9_setpolicy.py`), flash, card files, custom LUTs, controls, recovery | Live |
| `documentation.html` | About the project (footer "About"): the GX9, why a community mod, what NOVAX9 is/does, how it loads, why the GX9 is harder (`#harder`), compatibility, licence | Live |
| `faq.html` | 28 public-safe Q&A (every language) with `FAQPage` structured data generated from them | Live |
| `changelog.html` | Every release and what changed (0.3.1 Latest, 0.2.3 Stable) | Live |
| `pages/guide.html` | The user guide, screen by screen | Live |
| `pages/convert.html` | LUT converter (.cube to 8.3-named .CUB / .S5L, in the browser, with an estimated colour match) | Live |
| `pages/gallery.html` | Real GX9 photos, straight out of camera | Live |
| `pages/limitations.html` | Known issues, with status and fixed-in version | Live |
| `pages/safety.html` | Safety and anti-brick, incl. "How NOVAX9 protects your camera", Your way back, How we build and test | Live |
| `pages/contribute.html` | Ways to help and the public toolkits; "Other LUMIX bodies" (what carries over, try the public parts, read-only first steps, never put NOVAX9 files on another camera) | Live |
| `pages/tribute.html` | Tribute wall of everyone who helped | Live |

## What the site has

- **Design system**: one font, Be Vietnam Pro (headings and text; owner 2026-12-17), self-hosted in `assets/fonts/be-vietnam-pro/` (no Google Fonts request, so type survives where Google is blocked); CSS vars (`--bg #1c1712`, `--surface`, `--ink`, `--muted`,
  `--line`, `--brand #c98a52`, `--accent #e3a067`, `--radius 18px`); 3D "lip" buttons; radial glow; Lucide icons.
  Callouts/notes model Fotollection: full-border state boxes (red=danger, amber=warn, green=prep) + grid-aligned
  icons. In `assets/css/site.css`.
- **i18n**: English at `/`, German `/de/`, Spanish `/es/`, French `/fr/`, Italian `/it/`, Vietnamese `/vi/`, Russian `/ru/`, Ukrainian `/uk/`, Japanese `/ja/`, Simplified Chinese `/zh/`, built from `site/` by
  `tools/build-site.py` (one dictionary per page, every language; hreflang + sitemap alternates; JA / ZH use system
  CJK fonts, RU / UK the system sans - Be Vietnam Pro has no Cyrillic). The English home sends a first visit to the reader's saved or browser language; the menu choice and the
  install-guide OS tab are remembered in `localStorage`. Rules + glossary: `docs/LOCALIZATION.md`.
- **Navbar**: logo + Get Started + Install + Guide + Contribute + FAQ + Star + Sponsor + Coffee + the language menu (Gallery and
  Documentation in the footer). Collapses to a hamburger at <=860px; Coffee and the language button stay in the bar next to
  the hamburger (2026-12-19; Coffee is icon-only under 480 px), the menu panel keeps the links + Star + Sponsor.
  Coffee (and the FAQ's "Buy me a coffee", the Install / Changelog support line) opens a Stripe payment link where
  the visitor picks the amount; it replaced Ko-fi on 2026-12-20 to skip Ko-fi's fee. Key names stay `kofi` / `faq-kofi`.
  The same support box (callout, `kofi-line` + the Coffee button) also sits on the home page, after the
  "second life" story in A gift to the community (2026-12-20, after a look at how M-Film asks).
  On the home page only, `kofi-why` adds what a coffee pays for, with numbers as of 0.3.1: 12 firmware flashes on
  the maintainer's GX9, 27 test builds on the camera (numbered card swaps), nearly 200 hours in 16 days (clock hours
  with a commit, 2026-12-05..20). Sources: the private TALLY + git log; refresh the figures at each release.
  Every support box (home, Install Step 6, Changelog) ends with `kofi-pay` (site/_foot.js): the Stripe checkout
  shows the account name Fotollection, the maintainer's other project, so the box says so (owner 2026-12-20).
  The home and Changelog boxes also have a Star button (the nav's `nav-btn` + `star` key) next to Coffee (owner 2026-12-20).
  In A gift to the community the two story paragraphs and the support box share the prose column (max-width 46rem,
  736 px), so the box no longer sticks out past the text (owner 2026-12-20).
  Every other page ends with the same box (kofi-line + Coffee + Star + kofi-pay), just above the footer: it lives in
  site/assets/_footer.html between `support:start` / `support:end`; build-site.py drops it on the pages with their own
  ask (`SUPPORT_OWN` = home, Install, Changelog, FAQ) so no page asks twice (owner 2026-12-20).
- **Download count (home, 2026-12-19)**: under Get started, "N downloads" with a download icon (as Fotollection): the exact sum of every release asset download (downloads, not people - so never divided; owner 2026-12-20, it was / 3 before), written at build time, rebuilt daily.
- **SAFETY ribbon (home)**: one line on a wide screen; on a phone (<=620 px) the SAFETY badge and "Why" share row 1 with
  the close button and the notice runs full width on row 2 (2026-12-19).
- **Mobile**: responsive at <=820px (hero stacks), <=860px (nav collapses), <=480px (tighter, full-width buttons).
- **Home tour**: one sticky stage driven by a single CSS variable `--p` (scroll progress, set in a rAF loop by the
  page script); the camera tilts in 3D and turns flat, then 5 steps swap the screen image and ring the buttons. It
  runs only with JS, at >=900px and without `prefers-reduced-motion`; otherwise `.tour-static` shows the flat camera
  with numbered dots and the step list. Screen images after the first load on first scroll (`data-src`).
- **SEO / social**: per-page title/description/canonical/OG/Twitter/theme-color. `WebSite` JSON-LD on home,
  `SoftwareApplication` JSON-LD on home (0.3.0), `FAQPage` JSON-LD on the FAQ (generated from the visible Q&A, per language).
  `robots.txt` + a generated `sitemap.xml` (listed in the host root robots.txt of hoangphi01.github.io, the one crawlers read; 13 pages x 10 languages less the changelogs still mostly English, with `xhtml:link` alternates); `hreflang` on every page.
- **Analytics**: GA4 tag `G-6S9X5DN7GL` on every page. The `dataLayer` queue (page view) runs in `<head>`; the gtag library is
  fetched only after the page's `load`, when the browser is idle (2026-12-19: it was the largest file and two long tasks on a phone).
- **Performance (2026-12-19)**: the sticky header has no `backdrop-filter` (97 % opaque bar instead; 94 % let scrolling text show through); fonts the first
  screen needs are preloaded and Lucide icons are drawn at build time (`tools/build-site.py`); the tour's `.cam-shadow`
  moves by `transform`, not `bottom`; Gallery / home real-hardware photos have 720 px webp + `srcset`.
- **Structure**: media under `site/assets/img/` (`banner-luxix.png` (the README banner and the og / twitter / JSON-LD preview image since 2026-12-23), `banner.png` (old, unreferenced), favicons, `v030/` home-page screens, `v030/stage/` the tour camera, `gallery/`, `shots/`)
  and `demo/` (real GX9 photos); shared CSS/JS under `assets/css` + `assets/js` (Lucide icons self-hosted in
  `assets/js/icons.js`).
- **"Why the GX9 is harder" explainer** (About the project `documentation.html#harder`, mirrored in README): the concrete GX80-vs-GX9 difference
  at story level - GX80 one-click USB installer vs GX9's manual on-card unlock - no addresses or mechanism.
- **Install-flow diagram**: one 6-step flow in two renderings - a mermaid flowchart in the README, and an inline
  SVG on `install.html` (amber = the two irreversible steps), with an editable draw.io source at
  `docs/install-flow.drawio`. User-facing steps only.

## Honesty guardrails (keep)

- 0.3.1 is the latest release (0.2.3 stays the stable version): download + install guide are live; experimental; firmware flashing can brick
  a camera; at your own risk.
- GX9 only (MC282 / GX7 Mark III); explicitly NOT for GX80 / GX85 / GX7 Mark II.
- Not affiliated with / endorsed by Panasonic. No warranty.
- Screens show the real NOVAX9 interface; captions name the screen only.
- Licence: GPLv3. The starter code and the developer and contributor guides are public; the full source opens up in
  stages, for safety. Keep this wording consistent everywhere.
- Last official GX9 firmware fact: Version 1.5, July 2020.

## NEXT / TODO

- [ ] A tiny "watch / notify" call-to-action.
- [x] 0.3.1 sweep (film DETAIL screen + FINE-TUNE), 2026-12-19.
- [ ] 0.3.2 sweep (the camera's menus in Vietnamese, then Chinese and Japanese) when it ships.
- [x] Download/release live (0.1.0 one-time firmware; card runtime 0.3.1 latest, 0.2.3 stable).
- [x] Gallery is real GX9 photos (`pages/gallery.html`).
- [x] Get Started + Install pages + OS tabs.

## Do NOT publish here (secrecy)

Firmware RAM addresses or hook sites; the loader/payload source and mechanism (how auto-run / the mount-hook
works); the AES/content key; anything from BLUEPRINT.md / the RE "how". The user-facing install METHOD
(service-mode entry, the policy-byte unlock via `gx9_setpolicy.py`, the flash) IS public post-launch in the
install guide - that was the 0.1.0 release decision. The RE internals stay private in the GX9-nova repo.
