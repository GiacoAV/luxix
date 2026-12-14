# WEB_STATUS - NOVAX9 public landing site

Living tracker for the public site (`github.com/hoangphi01/novax9`, served at
<https://hoangphi01.github.io/novax9/>). This is the PUBLIC repo: the landing site + the 0.1.0 release binaries.
No reverse-engineering addresses, loader/payload internals or keys live here. When in doubt, leave it out.

**Last updated:** 2026-12-10

## Hosting

- GitHub Pages, source = branch `main`, folder `/` (legacy build, not Actions).
- Custom domain: none. HTTPS enforced.
- `index.html` is the home; `get-started.html`, `install.html`, `documentation.html` and `faq.html` are
  standalone pages sharing the header, footer, CSS and i18n.

## Pages

| Page | Purpose | Status |
|---|---|---|
| `index.html` | Home: hero (Download 0.1.0), "what it does", NOVAX9 sim gallery, roadmap, open/free, disclaimer, credits, Fotollection promo | Live |
| `get-started.html` | Onboarding: what you need, how it installs/runs, the flow at a glance | Live |
| `install.html` | Full install guide: download, back-up, Step 3 OS tabs (`gx9_setpolicy.py`), flash, card files, controls, recovery | Live |
| `documentation.html` | Public-safe docs: the GX9, why a community mod, what NOVAX9 is/does, how it loads, compatibility, licence | Live |
| `faq.html` | 13 public-safe Q&A (EN/VI) with `FAQPage` structured data | Live |

## What the site has

- **Design system**: fonts Bitter + Be Vietnam Pro; CSS vars (`--bg #1c1712`, `--surface`, `--ink`, `--muted`,
  `--line`, `--brand #c98a52`, `--accent #e3a067`, `--radius 18px`); 3D "lip" buttons; radial glow; Lucide icons.
  Callouts/notes model Fotollection: full-border state boxes (red=danger, amber=warn, green=prep) + grid-aligned
  icons. In `assets/css/site.css`.
- **i18n**: EN + VI for every string via `data-i` + `I18N` dict + `setLang()` in `assets/js/site.js`. Language and
  the install-guide OS tab are remembered in `localStorage` and auto-picked (browser lang / OS) on first visit.
- **Navbar**: logo + Get Started + Install + Documentation + FAQ + Sponsor + Ko-fi + EN/VI. Collapses to a
  hamburger at <=860px.
- **Mobile**: responsive at <=820px (hero stacks), <=860px (nav collapses), <=480px (tighter, full-width buttons).
- **SEO / social**: per-page title/description/canonical/OG/Twitter/theme-color. `WebSite` JSON-LD on home,
  `FAQPage` JSON-LD on the FAQ (matches the 13 visible Q&A). `robots.txt` + `sitemap.xml` (all five pages).
- **Analytics**: GA4 tag `G-6S9X5DN7GL` on all five pages.
- **Structure**: media under `assets/img/` (`banner.png`, favicons, `sim_menu.png`, `shots/`); shared CSS/JS
  under `assets/css` + `assets/js`.
- **"Why the GX9 is harder" explainer** (get-started, mirrored in README): the concrete GX80-vs-GX9 difference
  at story level - GX80 one-click USB installer vs GX9's manual on-card unlock - no addresses or mechanism.
- **Install-flow diagram**: one 6-step flow in two renderings - a mermaid flowchart in the README, and an inline
  SVG on `install.html` (amber = the two irreversible steps), with an editable draw.io source at
  `docs/install-flow.drawio`. User-facing steps only.

## Honesty guardrails (keep)

- 0.1.0 is released (pre-release): download + install guide are live; experimental; firmware flashing can brick
  a camera; at your own risk.
- GX9 only (MC282 / GX7 Mark III); explicitly NOT for GX80 / GX85 / GX7 Mark II.
- Not affiliated with / endorsed by Panasonic. No warranty.
- The gallery + menu preview are NOVAX9 simulator renders (the project's own overlay code), not on-camera GX9
  captures; stated on the pages that show them.
- Licence: GPLv3. Full SOURCE is not public yet - it opens up as the project matures (the 0.1.0
  release ships the firmware + the unlock tool, not the source). Keep this wording consistent everywhere.
- Last official GX9 firmware fact: Version 1.5, July 2020.

## NEXT / TODO

- [ ] Replace the simulator menu/gallery renders with **real GX9 captures** once convenient.
- [ ] Changelog / release-notes page as versions accumulate (0.1.1, ...).
- [ ] Self-host the Lucide script and pin a version (currently `lucide@latest` via unpkg) for resilience.
- [ ] A tiny "watch / notify" call-to-action.
- [x] Download/release live (GitHub Releases v0.1.0, linked from hero + install).
- [x] Gallery switched to NOVAX9 sim renders (GX80 photos dropped).
- [x] Get Started + Install pages + OS tabs.

## Do NOT publish here (secrecy)

Firmware RAM addresses or hook sites; the loader/payload source and mechanism (how auto-run / the mount-hook
works); the AES/content key; anything from BLUEPRINT.md / the RE "how". The user-facing install METHOD
(service-mode entry, the policy-byte unlock via `gx9_setpolicy.py`, the flash) IS public post-launch in the
install guide - that was the 0.1.0 release decision. The RE internals stay private in the GX9-nova repo.
