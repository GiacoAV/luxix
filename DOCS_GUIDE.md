# DOCS_GUIDE - what is in this repository

A quick dictionary of every file here, so you can find the right one fast. This repo is the public NOVAX9
landing site plus the release materials (latest: 0.3.1, released 19 Dec 2026; stable: 0.2.3). GX9 only
(model MC282).

**0.3.1 sweep (2026-12-19, with v0.3.1):** every page in every site language describes 0.3.1 - changelog (`#v031`),
get-started (New in 0.3.1, download links), install (update steps, `#controls` rows for DETAIL / FINE-TUNE / page 2 /
the dial rule / DISP. info), the Guide (new DETAIL, FINE-TUNE, colour wheel and quick-switch FINE-TUNE sections,
re-rendered screens in `assets/img/v031/`), FAQ (new "fine-tune" Q&A), the home showcase "New in 0.3.1", safety
(`#v030` anchor kept; HDMI hands-off, 109 checks), limitations (cut-short descriptions fixed in 0.3.1), documentation,
contribute, README and OPEN-PROBLEMS. `0.3.0` stays only where it states history ("since 0.3.0", the 0.3.0 changelog).

**0.3.0 sweep (2026-12-17, published with v0.3.0 the same day):** changelog, install (controls + the CUSTOM LUTS section
`#custom-luts`), get-started, FAQ (+ JSON-LD), safety ("How 0.3.0 protects your camera", `#v030`), documentation,
limitations, README, luts/README and OPEN-PROBLEMS are swept for 0.3.0. The `publish with v0.3.0` markers were resolved at
publish; the home page was redesigned for 0.3.0 (sim renders + the owner's photos). Open items: `docs/WEB_STATUS.md`.

## Start here (repo root)
| File | What it is |
|---|---|
| `README.md` | Project overview, "Its own firmware, not a port" (what NOVAX9 built for the GX9; NOVA credited as the idea), the Status table, download + install links, and why the GX9 is harder than the GX80. |
| `NOTICE.md` | The files that come from NOVA (MIT + Commons Clause), with what NOVAX9 changed; everything else is NOVAX9's own (GPLv3). Keep it in step whenever a NOVA-derived file is published. |
| `CONTRIBUTING.md` | How to contribute: what we welcome, issues, PRs, the commit standard, and the boundaries. |
| `DOCS_GUIDE.md` | This index. |

## Developer docs (`docs/`)
| File | What it is |
|---|---|
| `docs/SAFE_RULE.md` | The rules that keep the repo and live site healthy (do not break Pages links); DANGEROUS hardware rules are added here in stages. |
| `docs/IMPORTANT_NOTICE.md` | Safety notice + the first shared field notes (GX9 service mode). Read before any firmware/service-mode work. |
| `docs/DEVELOPER.md` | A developer's map (narrative): how NOVAX9 is built, what is public today, the install/boot loader story, and where to help. The address tables live in `GX9-MAPPING.md`; link there rather than re-listing addresses here. |
| `docs/CAPTURE-LUT-SPEC.md` | The capture-LUT interface spec (funnel, callers, section fields, flags, signature, HOT rule) and, in section 4.1, the ONE colour convention (Cb/Cr pairing = GX80 `lut3d_pack`) with the asymmetric test. Keep its anchors stable; add, do not renumber. |
| `docs/GX9-MAPPING.md` | The one consolidated GX9 address map: install/loader addresses, address spaces, component load map, boot flow, the task-list walk, and the input/dial map. Add new published addresses here. Keep out the content key, the EEPROM/flash write paths and the display solution. |
| `docs/GX9-DISPLAY.md` | The GX9 display map (public since 2026-12-15): the CPU plane and the mirror, LCD/EVF/AF-lens geometry, the no-race slot-0 descriptor patch + spool buffers, the VD hook and transition guards, the lens freeze reconfigure fix, the screen-id + focus-frame buffer-screen rule, and the measured display hazards. A map, no source. |
| `docs/OPEN-PROBLEMS.md` | The live list of unsolved problems, grouped by no-RE tests / RE wanted / features / the display, each with status and what would move it. Links the open issues. Keep it in step as problems close. |
| `docs/WEB_STATUS.md` | Maintainer tracker for the site (not part of the site itself). |

## The website (built by GitHub Actions, served by GitHub Pages)
Edit pages ONLY in `site/` (the paths below are relative to `site/`). `python3 tools/build-site.py` renders English at
the site root and `de/`, `es/`, `fr/`, `it/`, `vi/`, `ru/`, `uk/`, `ja/`, `zh/` beside it into `_site/` (git-ignored), with the menu, hreflang, the
sitemap and per-language meta / JSON-LD, and copies `demo/`, `luts/`, `docs/`, `code/`, `contrib/` in. On every push
to `main`, `.github/workflows/pages.yml` runs the checks and the build and publishes `_site/`; the built pages are
never committed. Preview: `python3 tools/build-site.py && python3 -m http.server -d _site`.
Languages, rules and the glossary: `docs/LOCALIZATION.md`.

| File | Page / purpose |
|---|---|
| `index.html` | Home (0.3.1) - the safety ribbon, the scroll tour "How it works" (`#tour`, sticky stage, one `--p` variable; `.tour-static` fallback for no-JS, <900px and reduced motion; its strings are `ts*` / `cap-*`, the showcase keeps `s1p`..`s4p`), "Is this your camera?" (`#gx9`, real front + back photos), the "New in 0.3.1" showcase (DETAIL, FINE-TUNE, the colour wheel, FINE-TUNE from the quick switch), the "And more on the camera" carousel, "How NOVAX9 0.3.1 protects your camera", On real hardware (real GX9 photos + the Gallery button), Open & free (licence), credits. |
| `get-started.html` | Get Started - what you get, what you need, how it installs and runs, why the GX9 is harder, the flow at a glance, a **Downloads** section (one-time firmware from the `v0.1.0` release + the card runtime from the `v0.3.1` release, with `v0.2.3` as the stable rollback, + `SHA256SUMS`), a "New in 0.3.1" list, and a **Want to help?** block that leads to Contribute. Keep the Downloads release links in step when releases change. |
| `install.html` | Install - the full step-by-step install, with per-OS commands, the controls table (`#controls`, incl. the 0.3.0 quick switch, favorites, recipes, strength, settings and the 0.3.1 DETAIL, FINE-TUNE, dial rule and DISP. info) and the CUSTOM LUTS section (`#custom-luts`: folder, 8.3 names, limits, titles; shown in both the fresh and the update tab). |
| `documentation.html` | Documentation - what the GX9 is, why a community mod, what NOVAX9 is/does, how it loads, the licence. |
| `faq.html` | FAQ - common questions, in every site language; its FAQ structured data is generated from the visible questions by the build. |
| `changelog.html` | Changelog - every release and what changed, starting with 0.1.0. |

## Subpages (`pages/`)
The six pages above are published and must never move (their URLs are shared). Anything *new* goes under
`pages/` instead, so the root stays clean and nothing breaks. Published subpages below must not move either. See
`pages/README.md`.
| File | What it is |
|---|---|
| `pages/limitations.html` | Limitations & known issues - what is reported, by whom, the status, and which version fixed it. |
| `pages/safety.html` | Safety & anti-brick - "How 0.3.1 protects your camera" (`#v030`, the anchor kept stable: no writes, checked LUT files, memory budget, display and HDMI hands-off, tests and reviews), reversible by design, minimal-diff builds, the key-free verifier, recovery that is never gated, offline testing. The FAQ "Is NOVAX9 safe for my camera?" links here. |
| `pages/contribute.html` | Contribute - the ways to help and the "get-started package" of public toolkits (code/, DEVELOPER.md incl. the input/dial map, CAPTURE-LUT-SPEC, contrib/, the tracker, NOVA upstream, `tools/` open tooling, and the IMPORTANT_NOTICE field notes). Get Started's "Want to help?" block leads here. Add a card when a new public toolkit/doc ships. |
| `pages/convert.html` | LUT converter (0.3.0): drop .cube files or Lightroom presets (.xmp / .lrtemplate, converted APPROXIMATELY - the page and the home-page footnote say so; `assets/js/preset.js` = a port of `tools/novalut/lr.py`, its warnings list what a LUT cannot do), set the full title, get 8.3-named .CUB / .S5L files (single download or a store-only zip). Runs in the browser with `assets/js/convert.js` (a byte-exact JavaScript version of s5l.py: 195 golden vectors incl. 30 preset cases, 43 shared refusals); nothing is uploaded, no analytics events carry file data. Intake (audit 2026-12-17): only `.cube` / `.cub` / `.xmp` / `.lrtemplate` names, empty files, files over 16 MB, duplicates and more than 64 at once are skipped BEFORE reading (the `accept=` attribute does not cover drag and drop); engine errors are shown in the page language; more than 16 ready files shows the camera's 16-per-type limit. The engine refuses what the camera's parser refuses (DOMAIN_MAX <= DOMAIN_MIN, fewer than 2 points). Page-scoped CSS (owner OK 2026-12-17). Indexed since 0.3.0. |
| `pages/guide.html` | Guide (0.3.1, in the nav): the electronic user guide, screen by screen - open, films, film DETAIL (`#detail`), FINE-TUNE (`#finetune`), the colour wheel (`#wheel`), quick switch, FINE-TUNE from the quick switch (`#quickft`), strength, custom LUTs, recipes, settings and About, chip / EVF / HDMI - each with a render of the real interface (`assets/img/v031/`, a few `v030/` photos). Task-oriented; the full key table stays in `install.html#controls` (link, do not copy). Edit this file directly (every language; the old private generator is retired): keep the inline EN text and every dictionary in step. Update it in the same sweep as the controls table. |
| `pages/theme.html` | Themes (2026-12-22; in `PAGES` and the sitemap, every language; linked from the home hero's "Explore themes" button, `st-themes`, next to Christmas limited edition): Themes - the theme list, like a marketplace. What a theme is (its own GX9LDR.BIN of the same NOVAX9 version, only the colours change; installs the same way; the regular NOVAX9 stays free), then one card per theme: HOME thumbnail, name, description, status (`.wip`; every theme EUR 5, owner 2026-12-22), and two half-width buttons - Buy in the theme's own focus colour (each theme's own Stripe Payment Link: Christmas `...es001`, DARK NIGHT `...es002`, Strawberry Dark `...es003`, Strawberry Light `...es004`, all live 2026-12-22) and See the screens. The theme colour is data, so it comes per button as custom properties on `.button.primary`, with a page-scoped `.buy-row` (reason in the page's `<style>`). Christmas links to the published `pages/christmas.html` (never moved or copied); the others to `pages/theme/<name>.html`. The lead carries the owner's hook (2026-12-22): each theme you buy is a small contribution to the upkeep and development of NOVAX9, not about profit; buy a theme once and every new version of it (it ships with each NOVAX9 release) is yours, free - worded so it never reads as "the themes are free". No coffee / support box on any theme page (`SUPPORT_OWN` in `tools/build-site.py`). Every language (8 added 2026-12-22 through `tools/site/` export / merge, AI from the English with the glossary). |
| `pages/theme/dark_night.html`, `pages/theme/strawberry_dark.html`, `pages/theme/strawberry_light.html` | (2026-12-22, same rules as `pages/theme.html`): one page per theme, modelled on `pages/christmas.html` - the look (Colours / Decoration / What stays the same cards), the Christmas page's 12 screens and captions (`assets/img/themes/<id>/`), the lightbox. One folder deeper: paths back to the site root are `../../`, other subpages `../`. EUR 5; the Buy button wears the theme's focus colour and opens the theme's Stripe Payment Link (the download link shows right after payment, as on the Christmas page). Every language. |
| `pages/_template.html` | Copy-me skeleton for a new subpage (nav/footer/i18n wired, `noindex` until done). |
| `pages/tribute.html` | Tribute / Tri ân - the wall of everyone who helped (drifting name chips + "Who did what" cards). ONE list, `CONTRIB` in the page script, drives both: to credit someone, add one entry there (login, group, short wall line and longer credit, EN + VI). Linked from the Contribute page head ("Wall of thanks", gold primary button). Reduced motion = a static wrap. Head badges: contributors = `CONTRIB.length`; issues (GitHub search API, issues only) and commits (public repo `main`, from the commits API `Link` last page) load live on each visit; the numbers in the HTML are the fallback if the API is rate-limited (60/h per visitor) - refresh them now and then. |
| `pages/blog/_post-template.html` | Copy-me skeleton for a blog post (the build story / release write-ups, public-safe). |
| `pages/README.md` | How to add a page, path rules, and where blog vs private blueprint content goes. |

## Contributor toolkit (`code/`, `contrib/`, `luts/`)
| File | What it is |
|---|---|
| `code/README.md` + `code/HOWTO.md` | The starter kit landing + the step-by-step method (toolchain -> build -> candidate fix -> offline check -> PR). |
| `code/colour/` | **The NOVAX9 colour engine (public 2026-12-20, source part 1):** `src/` = the same C the GX9 payload links - `lutc` (from NOVA, unchanged), `plat.h` + `cube` (based on NOVA; the NOVAX9 push parser between `NOVAX9 addition` markers), `recipe`, `s5l`, `lutnative` (NOVAX9 own code); `test/run.sh` + `recipe_host.c`. Every file carries an origin header; `README.md` has the origin table. |
| `code/ui/` | **Design tokens + GX9 font bake (public 2026-12-20):** `ui_tokens.py` (one table -> `nova_style.h`, `tokens.css`, `UI_TOKENS.md`; `--check`), `mkassets_gx9.py` + `fontpack.h` (packed GX9 fonts into `out/`, git-ignored), `fonts/` (Barlow, SIL OFL). Outputs = the camera build's, comments aside. |
| `code/payload-api/` | **Payload interface headers (public 2026-12-20):** `nova_look.h`, `nova_rcp.h`, `nova_ft.h`, `nova_qs.h`, `nova_set.h`, `nova_cust.h`, `nova_packcrc.h` (+ `gen_packcrc.py` from the released NOVALUTS.BIN). Interfaces only; the runtime follows after 0.3.2. |
| `code/payload/` | The buildable ARMv7 payload skeleton: `hook_skeleton.c`, `gx9_public.h` (published addresses + safety line), `preimage.h`, `build.sh`, `payload.ld`. |
| `code/emu/sim_check.py` | Pure-Python offline invariant check (the capture-path freeze). |
| `code/verify/` | **Key-free flash-safety verifier**: `verify_flash_safety.py` + `stock_partitions.json` - checks a `GX9__V15.bin` only changes the allowed partitions and leaves every locked one byte-identical to Panasonic stock. No content key needed. |
| `contrib/README.md` | Where the community shares work back: one folder per handle (`contrib/<handle>/`), PR into `main`. |
| `luts/README.md` | Community film looks as `.cube` LUT sets: one folder per handle (`luts/<handle>/<set>/`), the index table of sets, the contribution rules, and the in-camera status (loadable since 0.3.0 through `A:\CUSTLUTS`, renamed to 8.3 `.CUB`). Add a row to its table for every merged set. First set: @zctorbuildsthing (#13). |

## Shared assets + config
| File | What it is |
|---|---|
| `assets/js/carousel.js` | The home page carousel (from Fotollection, GPL-3.0): prev / next buttons over a scroll-snap track; works without the script. |
| `assets/img/v031/` | The 0.3.1 pictures (home showcase, carousel, Guide): renders of the real interface, 720x480 png + webp, metadata stripped. |
| `assets/img/v030/` | The 0.3.0 home-page pictures: renders of the real interface (menu screens: png + webp) and the live-view chip / quick-switch bar composited over the owner's GX9 photos (jpg + webp). Re-rendered from the final build by the private `site_shots.py`. |
| `assets/fonts/be-vietnam-pro/` | The only font: Be Vietnam Pro, self-hosted woff2 (latin / latin-ext / vietnamese subsets; 400-800 + italic 600 / 800) with its SIL OFL licence (`OFL.txt`, keep it beside the files). The `@font-face` rules are at the top of `site.css`; `--serif` and `--sans` both point to it. Never add a Google Fonts `<link>` back: the site must not depend on a third-party font host. It has no Cyrillic: Russian and Ukrainian pages use the system sans (`:root:is(:lang(ru),:lang(uk))` in `site.css`, nothing downloaded). |
| `assets/css/site.css` | One stylesheet for every page (the design system). The `.wall` / `.wall-chip` block is the Tribute wall only (pages/tribute.html); `ul.who` is the credit list inside a `.card`; `.grid.two` = a two-column card grid (one column under 720 px). Bump `?v=` on the pages that use a changed rule. |
| `assets/js/site.js` | The language menu (popover; a pick is saved as `novax9-lang`; it stays invisible until it is placed with its MEASURED size - never a guessed height, the menu used to jump), mobile nav, OS tabs, back-to-top. Pages arrive already in their language; scripts that draw text read `window.I18N[NOVA_LANG]`. |
| `_foot.js` | `FOOT` - the shared footer / menu strings in every language, merged *under* each page's own `window.I18N` by the build. |
| `assets/_footer.html` | **The one footer, for every page.** Edit it here, never inline. `{{ROOT}}` is the relative path back to the site root; the build writes it into every page (sources included). Link groups (2026-12-22, balanced for phones): Explore (Home, Get Started, Install, Guide, FAQ) / Resources (LUT converter, Documentation, Gallery, Changelog) / Project (Themes, Limitations, Safety, Contribute, Tribute) / Community (GitHub, Issues, Discussions, Fotollection); 4 columns on a wide screen, 2 x 2 below 1000 px (`.footer-cols`). Keep each group at 4-5 links; strings `foot-*` / `nav-*` in `_foot.js`. |
| `tools/build-site.py` (repo root) | Renders every page in every language from `site/` into `_site/` (a new page: add it to `PAGES`; a new language: `LANGS`), moves the nav's `<!--lang-menu-->` (the language button + menu) and the nav's Coffee button (`nav-btn tip`) out of the `<nav>` into the header bar, so on a phone they sit next to the hamburger (the page source keeps both inside the nav), syncs the footer copy inside each source, writes `sitemap.xml` (changefreq / priority in `SITEMAP_META`, lastmod = the page source's last commit). It also rebuilds ONE social block per page (og:image type / size read from the image, og:image:alt from the `og-image-alt` key, the twitter card from the translated og title / description), localises every JSON-LD node (`@graph` included: URLs, names, breadcrumbs, the Tribute Person lines from `CONTRIB`), keeps a partial page that is still mostly English (the changelog in de / ja / zh) out of search (noindex, no hreflang, not in the sitemap), prints WARN for a title over 65 or a description over 160 display width (CJK = 2), adds `<link rel="preload">` for the Be Vietnam Pro files the first screen of every page needs in that language (`FONT_PRELOAD`: latin 400 / 600 / 700 / 800; vi adds latin-ext + vietnamese 400 / 600; ru / uk only latin 800 for the wordmark; the home hero's italic 800 on the home only - re-measure when the top of a page changes), and writes the release download count under Get started on the home page (`{DL}` in the `st-dl` string = the exact sum of every release asset download - it counts downloads, not people, so it is never divided; read from the GitHub API at build time, and a daily scheduled build in `pages.yml` keeps it fresh; no answer = the count is left out, `NOVAX9_NO_NET=1` skips the call), and draws every `<i data-lucide>` as its inline `<svg>` (the same markup `createIcons()` makes, so no icon pass at load and icons show without JavaScript). `--check` builds in memory and fails on a stale source footer, an HTML or JSON-LD that does not parse, an inline script that does not parse, or a relative link that goes nowhere. |
| `tools/site/` | Translation helpers (public 2026-12-20): `export.py` -> `i18n-work/<lang>/<page>.json`, `validate.py`, `merge.py`, `setkey.py`; README inside. |
| `tools/novalut/` | The custom-LUT tool behind the web converter: `s5l.py` (bake / cub / info / to9), `lr.py` (Lightroom presets -> an approximate `.cube`), `s5l_slotmap.py` (Luminol MIT data), `vectors.json.gz` (195 golden cases), `test_vectors.py` (Python) and `test_convert.mjs` (the site `convert.js` + `preset.js`) - both must print 195/195. `s5l.py`, `lr.py`, `convert.js` and `preset.js` are mirrors of the private masters: change them only together and re-run both tests. `cube2gx3.py` is NOVA code (frxncyyy): linked from the README, git-ignored here, never committed. |
| `tools/check-i18n.py` | Run from the repo root before a push: fails on a key defined twice in one language (a JS object keeps the LAST one silently, so two sections sharing a key show the wrong text), a key English has and another language lacks (the changelog may be partial) or the reverse, a `data-i` key with no string in the page or in `site/_foot.js`, and a translation that changed a `<code>`, link, file name, version or number. |
| `tools/check-lists.py` | Run from the repo root before a push: fails if any `<ol>`/`<ul>` is not styled by a CSS rule (browser-default indent and markers). `.prose ol` styles a list INSIDE `.prose`; a class on the list itself does not count unless its rule sets the indent or markers. |
| `tools/check-icons.py` | Run from the repo root before a push: fails if any page uses a `data-lucide` icon that `assets/js/icons.js` does not contain (those render as empty boxes). |
| `assets/js/icons.js` | The Lucide icons the site uses, served locally (no CDN; same `lucide.createIcons()` API). Load it in `<head>` before `site.js`. `tools/build-site.py` reads its `ICONS` and draws every `<i data-lucide>` of a page as inline SVG at build time; `createIcons()` (called by `site.js`) is left for icons a script adds later (the back-to-top arrow). A `data-lucide` name that is not in this file renders as an EMPTY box: **first pick a substitute that is already here** (no `sd-card`? use `hard-drive`; no `wrench`? `hammer`); add a new icon only when nothing here fits. Run `python3 tools/check-icons.py` before every push (it fails on a missing icon). |
| `assets/img/` | Banner, favicons, and the menu/gallery renders of the real interface. `shots/v020-*.png` are the 0.2.0 renders used in the README (the home page uses `assets/img/v030/` and `demo/`): `v020-hero.png` (hero, FILMS shelf, 1080x720), `v020-film-grid.png` (FILMS shelf, COLOUR tab, 720x480), `v020-home.png` (HOME screen), `v020-bw-shelf.png` (B&W tab), `v020-evf.png` (FILMS shelf in the viewfinder, 1280x720). The older 0.1.x renders (`sim_menu.png`, `shots/film-*.png`) stay for old links. Community photos live in `demo/` with the photographer credited in the caption and linked to their original post (e.g. `demo/gx9-jimizhou-four-films.jpg`, @JimiZhou, consent in issue #2); strip EXIF/GPS first. `v030/stage/` holds the tour: `gx9-<screen>.webp` (the owner's GX9 back photo, cut out with a gold outline, with a real NOVAX9 screen composited on the rear LCD; 1200x698) and `real-front.webp` / `real-back.webp` (the owner's photos, cut out, EXIF stripped). These are webp-only (every current browser; the tour is a progressive extra and the static fallback uses the same files). Any other image on the home page has a `.webp` sibling served through `<picture>` (renders lossless, photos q82); keep the PNG/JPG as the fallback and give every `<img>` its `width`/`height`. `gallery/` photos (1400x933 JPG) have a full-size `.webp` and a 720 px `-720.webp` (q82, no metadata), served with `srcset` + `sizes` for the 3-column `.shots` grid; the lightbox opens the JPG. The first picture of the Gallery and the Guide is `loading="eager" fetchpriority="high"` (the page's largest paint); the others stay lazy. |
| `assets/img/xmas/` | The Christmas theme screens for `pages/christmas.html`: 10 menu screens (720x480 PNG, EVF 1280x720) and 2 live-view composites over the owner's own photos (`chip.jpg`, `qs.jpg`, 1440x960), each with a `.webp`. Rendered from the Christmas build (`NOVA_THEME_XMAS`) by the private site_shots tool. |
| `assets/img/themes/<id>/` | (2026-12-22): the screens of the theme pages, one folder per theme (`darknight`, `sbdark`, `sblight`), with the same file names as `xmas/`: 10 menu screens (720x480 PNG, EVF 1280x720) and the `chip.jpg` / `qs.jpg` live-view composites over the owner's own photos (1440x960), each with a `.webp`, metadata stripped. Rendered from the final theme builds (2026-12-22) the way the private site_shots tool made `xmas/`; re-render whenever a theme build changes. |
| `demo/` | Real-hardware photos of NOVAX9 running on a GX9 (shown on the home page and in the README; EXIF stripped). 0.2.0: `gx9-v020-film-grid.jpg` (FILMS shelf) and `gx9-v020-home.jpg` (HOME screen); `gx9-film-menu.jpg` is the previous 0.1.x menu, kept for the home page before/after toggle; `gx9-liveview-portra800.jpg` is a film in live view. These four also have a 720 px `-720.webp` (q82, no metadata) that the home page's `srcset` serves where a card is about 345 px wide. |
| `robots.txt` (in `site/`) / `sitemap.xml` (generated) | SEO: the crawler rules and the page list in every language. |
| `.github/ISSUE_TEMPLATE/` | `bug_report.yml` (the GX9 bug form: camera, NOVAX9 version, area, lens, card, steps, media, cold-boot + one-project checks) and `config.yml` (blank issues off; questions -> Discussions Q&A, ideas -> Discussions Ideas). Keep the form's camera list and areas in step with the site. Labels: `bug`, `lens-specific`, `install`, `bootloop / IBIS`, `need more info`, `translation`, `help wanted`, `good first issue`, `resolved`. |
| `docs/SCOPE.md` | What NOVAX9 takes on and what it does not (GX9 only, read-only for now, safety first; other bodies -> NOVA or their own project). Linked from the issue chooser, CONTRIBUTING and README. |
| `.github/FUNDING.yml` | The repo's Sponsor button (GitHub Sponsors + the Stripe coffee link). The site's support line `kofi-line` (site/_foot.js, every language) sits at the end of every page from the footer template (assets/_footer.html `support:start`..`end`, left out where a page has its own, and on the theme pages: `SUPPORT_OWN` in build-site.py), on the home page (after the "second life" story in A gift to the community), at the end of Install Step 6 and the top of the Changelog; the nav's Coffee button and the FAQ button go to the same Stripe link (it replaced Ko-fi 2026-12-20, to skip Ko-fi's fee); the README has a coffee badge (second in the badge row) and a Support section. |
| `.github/workflows/pages.yml` | The publish pipeline: check-i18n, build, check-icons, check-lists, the converter's golden vectors, then deploy to GitHub Pages. A failing check stops the deploy; the live site stays on the last good build. |
| `LICENSE` | GPLv3 (use, study, modify, share; forks stay open). NOVAX9's own code; free and never sold; inspired by NOVA by frxncyyy. |

## Where things live elsewhere
- **Downloads** (firmware, runtime, film pack, unlock tool, checksums): the GitHub **Releases** page.
- **Reverse-engineering**: the **colour / capture-path** RE for the saved-photo bug (fixed in 0.1.3) is **public** (mapped
  develop/capture addresses, pipeline, what was tried) - see `docs/DEVELOPER.md` "Where to start". The **dangerous**
  internals - the content key, the install/flash/boot internals (hook site, loader mechanism), the full
  loader/payload source - stay **private** for now, for safety; more opens up with each release. See
  `docs/SAFE_RULE.md` §2 for the authoritative line and `docs/IMPORTANT_NOTICE.md` for what is shared so far.

## Keeping docs consistent: the status-change sweep (do this EVERY time a fact changes)

One fact = one truth. When a user-facing **fact or status** changes - a bug is fixed, a version ships, an address is
published, an install step changes - update **every** surface in the **same** change, then grep to prove nothing
stale remains. Do not fix surfaces one at a time as people spot them.

**Sweep checklist (tick what applies):**
0. Every new or changed string in **every site language** (en, de, es, fr, it, vi, ru, uk, ja, zh) (rules + glossary: `docs/LOCALIZATION.md`); `tools/check-i18n.py` must be clean. Strings a page script draws (the Tribute `GROUPS` / `CONTRIB` arrays) need every language too.
1. The page that owns the fact, in `site/`: the **inline HTML** AND its `data-i` entry in **every** language (`en`, `de`, `es`, `fr`, `it`, `vi`, `ru`, `uk`, `ja`, `zh`), then `tools/build-site.py`.
2. **changelog.html** - a new entry (every language; older releases may stay English in ja / zh) when it ships in a version.
3. **faq.html** - the Q + answer (every language); the FAQ structured data follows by itself.
4. **index.html** - the ribbon / tour steps / "What's new" daily log.
5. **README.md** - headline note, "What's new" (only the TWO latest days; when a new day is added, drop the oldest - the
   changelog keeps the history), and the **Status** table badge.
6. **pages/limitations.html** - the issue row: status badge + "Fixed in" column + notes (every language).
7. **install.html** - any badge or step that mentions it (every language); a control or screen change also updates **pages/guide.html** (every language).
8. RE/disclosure facts: **docs/DEVELOPER.md**, **CONTRIBUTING.md**, **DOCS_GUIDE.md**, **docs/SAFE_RULE.md**,
   **docs/IMPORTANT_NOTICE.md** (do not delete a reference map - mark it "Fixed in x.y.z (kept as reference)").
9. A release: the **GitHub Release** (assets + SHA256SUMS + notes) and the download links that point at a tag.
10. A **new contributor** (a merged PR, a test result, a hardware report, an RE finding, a look): add one entry to
    `CONTRIB` in **pages/tribute.html** (one line per language, in the order of the page's LANGS: en, vi, ja, zh, de, fr, it, ru, uk, es), in the same change that credits them anywhere else - and the same
    person in that page's two SEO copies: the JSON-LD `ItemList` in `<head>` (bump `numberOfItems`) and the
    `<noscript>` list. Every page footer links Tribute (`nav-tribute`, EN "Tribute" / VI "Tri ân").
11. Then **`grep -rniE`** the old wording across the repo and confirm only intended (historical / reference)
    mentions remain.

If you cannot update them all in one pass, the change is not done. A half-updated site is worse than an unchanged one.
