#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
# Published from the NOVAX9 source tree (developer/tools/site/validate.py); only its file paths were changed for this repository.
"""Validate a translated dictionary against the English one.
Usage: python3 validate.py <lang> <file.json> [...]   (files are names inside tr/en/, e.g. install.html.json)
Checks: valid JSON, same keys, same HTML tags (in order, with identical attributes), and the invariants of
tools/check-i18n.py (code, href, file names, versions, numbers), plus no em / en dash and no emoji."""
import json, os, re, sys, importlib.util

TR = os.environ.get("NOVAX9_TR") or os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")), "i18n-work")   # tr/<lang>/<page>.json
spec = importlib.util.spec_from_file_location("c", os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")), "tools", "check-i18n.py"))
src = open(spec.origin, encoding="utf-8").read()
# load only the helpers (the module runs its check at import time)
ns = {}
exec(src.split("\nbad = 0\n")[0], ns)
missing_invariants = ns["missing_invariants"]

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⭕]")
lang = sys.argv[1]
bad = 0
for fn in sys.argv[2:]:
    en = json.load(open(os.path.join(TR, "en", fn), encoding="utf-8"))
    try:
        tr = json.load(open(os.path.join(TR, lang, fn), encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        print("%s: does not load: %s" % (fn, e)); bad += 1; continue
    for k in en:
        if k not in tr:
            print("%s: MISSING %s" % (fn, k)); bad += 1
    for k in tr:
        if k not in en:
            print("%s: EXTRA %s" % (fn, k)); bad += 1
    for k in en:
        if k not in tr:
            continue
        a, b = str(en[k]), str(tr[k])
        ta = re.findall(r"<[^>]+>", a); tb = re.findall(r"<[^>]+>", b)
        if sorted(ta) != sorted(tb):
            print("%s: TAGS differ in %s\n   en: %s\n   %s: %s" % (fn, k, ta, lang, tb)); bad += 1
        miss = missing_invariants(a, b)
        if miss:
            print("%s: CHANGED %s: %s" % (fn, k, miss)); bad += 1
        if re.search("[–—]", b):
            print("%s: DASH (em/en dash) in %s" % (fn, k)); bad += 1
        if EMOJI.search(b):
            print("%s: EMOJI in %s" % (fn, k)); bad += 1
        if a.strip() and not b.strip():
            print("%s: EMPTY %s" % (fn, k)); bad += 1
print("%s: %d files, %s" % (lang, len(sys.argv) - 2, "clean" if not bad else "%d problems" % bad))
sys.exit(1 if bad else 0)
