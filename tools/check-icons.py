#!/usr/bin/env python3
"""Fail if any page uses a data-lucide icon that assets/js/icons.js does not contain.

The site serves Lucide locally (no CDN), so an icon that is not in icons.js silently renders as an empty box.
Rule (DOCS_GUIDE): pick a substitute that IS in icons.js (no "sd-card"? use "hard-drive"); only add a new icon to
icons.js when no existing one fits. Run from the repo root (after tools/build-site.py): python3 tools/check-icons.py
"""
import glob, re, sys

icons = open("site/assets/js/icons.js").read()
have = set(re.findall(r'"([a-z0-9-]+)"\s*:', icons)) | set(re.findall(r"'([a-z0-9-]+)'\s*:", icons))
bad = 0
pages = sorted(glob.glob("site/**/*.html", recursive=True) + ["site/assets/_footer.html"]  # sources
               + glob.glob("_site/**/*.html", recursive=True))  # the built site, every language (build first)
for f in pages:
    for n in re.findall(r'data-lucide="([a-z0-9-]+)"', open(f, encoding="utf-8").read()):
        if n not in have:
            print("MISSING icon %-16s in %s" % (n, f)); bad += 1
print("icons: %d pages checked, %s" % (len(pages), "all present" if not bad else "%d missing" % bad))
sys.exit(1 if bad else 0)
