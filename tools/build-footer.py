#!/usr/bin/env python3
"""Sync the shared site footer into every page.

Single source of truth: assets/_footer.html (contains {{ROOT}} - the relative
path back to the site root). This script computes {{ROOT}} per page depth and
replaces the region between the footer:start / footer:end markers (or the whole
<footer>...</footer> element on first run) in each page.

Run from the novax9-site root:  python3 tools/build-footer.py [--check]
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "assets", "_footer.html")

# Every page that carries the shared footer.
PAGES = [
    "index.html",
    "changelog.html",
    "documentation.html",
    "faq.html",
    "get-started.html",
    "install.html",
    "pages/_template.html",
    "pages/gallery.html",
    "pages/contribute.html",
    "pages/limitations.html",
    "pages/safety.html",
    "pages/tribute.html",
    "pages/convert.html",
    "pages/guide.html",
    "pages/blog/_post-template.html",
]

START = "<!-- footer:start"
END = "<!-- footer:end -->"
# Matches an existing marked block, or a bare <footer>...</footer> on first run.
MARKED = re.compile(r"<!-- footer:start.*?<!-- footer:end -->", re.DOTALL)
BARE = re.compile(r"[ \t]*<footer[ >].*?</footer>", re.DOTALL)


def rel_root(page):
    """'' at root, '../' one level down, etc."""
    depth = page.count("/")
    return "../" * depth


def build(page, template):
    block = template.replace("{{ROOT}}", rel_root(page)).rstrip("\n")
    return block


def main():
    check = "--check" in sys.argv
    with open(TEMPLATE, encoding="utf-8") as f:
        template = f.read()

    changed, missing = [], []
    for page in PAGES:
        path = os.path.join(ROOT, page)
        if not os.path.exists(path):
            missing.append(page)
            continue
        with open(path, encoding="utf-8") as f:
            html = f.read()
        block = build(page, template)

        if MARKED.search(html):
            new = MARKED.sub(lambda _: block, html, count=1)
        elif BARE.search(html):
            new = BARE.sub(lambda _: block, html, count=1)
        else:
            missing.append(page + " (no <footer> found)")
            continue

        if new != html:
            changed.append(page)
            if not check:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)

    if missing:
        print("MISSING:", ", ".join(missing))
    if check:
        print("WOULD CHANGE:" if changed else "up to date:", ", ".join(changed) or "(none)")
        sys.exit(1 if (changed or missing) else 0)
    print("updated:", ", ".join(changed) or "(none)")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
