#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
# Published from the NOVAX9 source tree (developer/tools/site/export.py); only its file paths were changed for this repository.
"""export.py - write every page dictionary of site/ to <TR>/<lang>/<page>.json for translators / agents.

  python3 tools/site/export.py            # TR = $NOVAX9_TR or i18n-work
Writes <TR>/en/*.json (the source; the changelog cut to the keys the partial languages translate), one folder per other
language with its current strings, <TR>/en/tribute-contrib.json (the Tribute wall lines) and <TR>/todo-keys.json (per
language, per file, the keys English has and that language lacks). Then: translate / fix the JSON, run validate.py
<lang> $(cd <TR>/en; ls), merge.py <lang...>, and tools/check-i18n.py + build-site.py."""
import json, os, re, subprocess, importlib.util

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # the public repo root
SITE = REPO
TR = os.environ.get("NOVAX9_TR") or os.path.join(REPO, "i18n-work")
spec = importlib.util.spec_from_file_location("b", os.path.join(SITE, "tools", "build-site.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
LANGS = [l["code"] for l in b.LANGS if l["code"] != "en"]

lits = {}
for p in b.PAGES:
    s = open(os.path.join(SITE, "site", p), encoding="utf-8").read()
    i, j = b.find_dict(s, "window.I18N"); lits[p] = s[i:j]
f = open(os.path.join(SITE, "site", "_foot.js"), encoding="utf-8").read()
i, j = b.find_dict(f, "FOOT"); lits["_foot"] = f[i:j]
ev = b.eval_literals(lits)
todo = {}
for p, d in ev.items():
    fn = "_foot.json" if p == "_foot" else p.replace("/", "__") + ".json"
    en = d["en"]
    if p in b.PARTIAL:   # the changelog: only what the partial languages translate (the newest release + the frame)
        en = {k: v for k, v in en.items() if not re.match(r"^cl-(0[0-2]\d-|v0[0-2]\d|fixed0|\d+$)", k)}
    os.makedirs(os.path.join(TR, "en"), exist_ok=True)
    json.dump(en, open(os.path.join(TR, "en", fn), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for l in LANGS:
        os.makedirs(os.path.join(TR, l), exist_ok=True)
        cur = d.get(l, {})
        json.dump(cur, open(os.path.join(TR, l, fn), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        miss = [k for k in en if k not in cur and k not in b.OPTIONAL]
        if miss:
            todo.setdefault(l, {})[fn] = miss
# the Tribute wall lines (CONTRIB / GROUPS arrays in the page script)
t = open(os.path.join(SITE, "site", "pages", "tribute.html"), encoding="utf-8").read()
grab = lambda name: t[t.index("var %s = " % name) + len("var %s = " % name):][:t[t.index("var %s = " % name) + len("var %s = " % name):].index("];") + 1]
data = b.eval_literals({"x": "{g:%s,c:%s}" % (grab("GROUPS"), grab("CONTRIB"))})["x"]
out = {}
for g in data["g"]:
    out["grp-" + g["k"]] = g["en"]
for c in data["c"]:
    out["w-" + c["u"]] = c["w"][0]; out["d-" + c["u"]] = c["d"][0]
json.dump(out, open(os.path.join(TR, "en", "tribute-contrib.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ORDER = ["en", "vi", "ja", "zh", "de", "fr", "it", "ru", "uk", "es"]           # the order of the w / d arrays in tribute.html (its LANGS)
for l in LANGS:
    k = ORDER.index(l) if l in ORDER else None
    cur = {}
    for g in data["g"]:
        if l in g: cur["grp-" + g["k"]] = g[l]
    for c in data["c"]:
        if k is not None and k < len(c["w"]): cur["w-" + c["u"]] = c["w"][k]
        if k is not None and k < len(c["d"]): cur["d-" + c["u"]] = c["d"][k]
    json.dump(cur, open(os.path.join(TR, l, "tribute-contrib.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(todo, open(os.path.join(TR, "todo-keys.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("exported to %s; missing keys: %s" % (TR, {l: sum(len(v) for v in x.values()) for l, x in todo.items()} or "none"))
