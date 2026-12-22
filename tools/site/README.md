# tools/site - translation helpers for the NOVAX9 site

NOVAX9 own code (GPLv3 or later). The site keeps every language in one `window.I18N` dictionary per page
(see [docs/LOCALIZATION.md](../../docs/LOCALIZATION.md)). These scripts move that text out and back in for
translators:

| Script | What it does |
|---|---|
| `export.py` | Writes every page dictionary to `i18n-work/<lang>/<page>.json` (or `$NOVAX9_TR`). |
| `validate.py <lang> <file.json>...` | Checks a translated file against English: same keys, same HTML tags, the invariants of `tools/check-i18n.py`, no em / en dash, no emoji. |
| `merge.py <lang>...` | Writes validated translations back into the pages. It rewrites the dictionaries of EVERY page (one key per line), so after a merge for new pages, `git checkout` the pages you did not translate and keep only the new ones. |
| `setkey.py` | Sets or inserts one key in one language block of one page. |

Then run `python3 tools/check-i18n.py` and `python3 tools/build-site.py`. `i18n-work/` is git-ignored.
