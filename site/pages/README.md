# pages/ - subpages

Subpages live here, so the repo root stays clean and the already-published pages never move. A subpage that is
published here (guide, convert, gallery, limitations, safety, contribute, tribute) must not move either.

## Why this folder exists

The six main pages (`index.html`, `get-started.html`, `install.html`, `documentation.html`, `faq.html`,
`changelog.html`) are already public and linked from release notes and search engines. **Moving or renaming any
of them breaks those links**, so they stay at the repo root forever. Anything *new* goes here under `pages/`
instead, where it has no published URL yet and nothing breaks.

## How to add a page

1. Copy `site/pages/_template.html` to `site/pages/<your-page>.html` (or a blog post: `site/pages/blog/_post-template.html`
   to `site/pages/blog/<slug>.html`), and add it to `PAGES` (and `SITEMAP_META`) in `tools/build-site.py`.
2. Fill in the title, description, canonical URL, and the content. Reuse the existing CSS classes - do not invent
   new ones (see `../docs/SAFE_RULE.md`).
3. Keep **every language** in step: the inline HTML and the matching `data-i` entry in each dictionary (`en`, `vi`,
   `ja`, `zh`, `de`, `fr`, `it`, `ru`, `uk`, `es`), then run `tools/build-site.py` (rules: `../docs/LOCALIZATION.md`).
4. **Paths:** a page in `pages/` reaches assets and the main pages with `../`; a blog post in `pages/blog/` uses
   `../../`. The templates are already wired this way. A theme page in `pages/theme/` is one level deeper too: `../../`
   to the site root and the assets, `../` to the other subpages (`../guide.html`, `../theme.html`).
5. **Nav:** give the header link of the page you are on `class="nav-link active"` (gold). A page that is not in the
   nav marks its parent instead (Tribute marks Contribute). Keep the nav labels the same as the root pages in both
   dictionaries (VI: Bắt đầu / Cài đặt / Hướng dẫn / Đóng góp / Hỏi đáp).
6. While it is a draft it stays `noindex` and out of `PAGES`. When it is finished and linked, flip robots to
   `index, follow`, add it to `PAGES` (the build writes it into the sitemap in every language), and link it from
   the nav or a parent page.

The served URL is the path: `pages/<name>.html` -> `https://hoangphi01.github.io/novax9/pages/<name>.html`.

## Where different kinds of content go

| Content | Where it lives |
|---|---|
| A new public page (guide, about, press, etc.) | `pages/<name>.html` |
| A blog post (the build story, release write-ups, lessons at a safe level) | `pages/blog/<slug>.html` |
| The **dangerous** blueprint - the content key, the install/flash/boot internals (firmware hook site, loader mechanism), the full loader/payload source | **NOT here.** It stays in the private `GX9-nova` repo (`BLUEPRINT.md`). It opens up in stages; when a piece is safe to share it becomes a blog post at story level, never raw internals. |
| **Colour / capture-path** RE for the saved-photo bug - **fixed in 0.1.3**, kept as a reference map (mapped develop/capture addresses, pipeline, what was tried, and the solution) | **Public** - the owner-approved, scoped exception (testers already disassemble `GX9LDR.BIN`). It lives in `docs/DEVELOPER.md` and `docs/CAPTURE-LUT-SPEC.md`, not the private repo. See `../docs/SAFE_RULE.md` §2. |

This keeps the safety line clear: **the public site tells the story; the private repo holds the mechanism.**
See `../docs/SAFE_RULE.md` and `../docs/IMPORTANT_NOTICE.md`.
