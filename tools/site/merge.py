#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
# Published from the NOVAX9 source tree (developer/tools/site/merge.py); only its file paths were changed for this repository.
"""Merge translated JSON (tr/<lang>/<page>.json) into the _src dictionaries as ja:{...} / zh:{...} blocks.
Re-runnable: an existing block for that language is replaced."""
import json, os, re, sys

SITE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # the public repo root
TR = os.environ.get("NOVAX9_TR") or os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")), "i18n-work")   # tr/<lang>/<page>.json
import importlib.util
spec = importlib.util.spec_from_file_location("b", os.path.join(SITE, "tools/build-site.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)

LANGS = sys.argv[1:] or ["ja", "zh"]


def block_span(lit, lang):
    """(start, end) of `lang: {...}` (with a leading comma) inside the literal, or None."""
    m = re.compile(r",\s*(?:\"|')?%s(?:\"|')?\s*:\s*\{" % lang).search(lit)
    if not m:
        return None
    i = m.end() - 1
    j = b.literal_at(lit, i)[1]
    return m.start(), j


def fmt(lang, d, indent):
    pad = " " * indent
    rows = ",\n".join('%s  %s:%s' % (pad, json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in d.items())
    return ",\n%s%s: {\n%s\n%s}" % (pad, lang, rows, pad)


def merge(path, marker, data):
    s = open(path, encoding="utf-8").read()
    i, j = b.find_dict(s, marker)
    lit = s[i:j]
    indent = 4
    for lang, d in data.items():
        span = block_span(lit, lang)
        if span:
            lit = lit[:span[0]] + lit[span[1]:]
        # append before the final }
        k = lit.rstrip().rfind("}")
        body = lit[:k].rstrip()
        lit = body + fmt(lang, d, indent) + "\n  " + lit[k:]
    s = s[:i] + lit + s[j:]
    open(path, "w", encoding="utf-8").write(s)


def js_str(v):
    return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"


def merge_tribute(path, per_lang):
    s = open(path, encoding="utf-8").read()
    order = ["en", "vi", "ja", "zh", "de", "fr", "it", "ru", "uk", "es"]
    for lang in LANGS:
        d = per_lang[lang]
        idx = order.index(lang)
        # GROUPS: add or replace  lang:'...'
        def grp(m):
            """set lang:'...' on one GROUPS entry: drop an old value for this language, then append before the '}'.
            (The first version inserted after vi:'...' and, when merging vi itself, deleted vi and lost it - 2026-12-18.)"""
            k = m.group(1); line = m.group(0)
            v = d.get("grp-" + k)
            if v is None:
                return line
            line = re.sub(r",\s*%s:'(?:\\.|[^'])*'" % lang, "", line)
            return line[:-1] + ", %s:%s}" % (lang, js_str(v))
        s = re.sub(r"\{k:'([\w-]+)'[^\n]*\}", grp, s)
        # CONTRIB arrays w:[...] d:[...]
        for u in re.findall(r"\{u:'([^']+)'", s):
            for f in ("w", "d"):
                v = d.get("%s-%s" % (f, u))
                if v is None:
                    continue
                at = s.index("{u:'%s'" % u)
                m = re.compile(r"\b%s:\[" % f).search(s, at)
                # parse the array of single-quoted strings
                k = m.end(); items = []
                while True:
                    while s[k] in " \t\r\n,":
                        k += 1
                    if s[k] == "]":
                        break
                    q = k; k += 1
                    while s[k] != "'":
                        k += 2 if s[k] == "\\" else 1
                    items.append(s[q:k + 1]); k += 1
                while len(items) < idx:
                    items.append(items[0])
                items = items[:idx] + [js_str(v)] + items[idx + 1:]
                sep = ",\n          "
                s = s[:m.end()] + sep.lstrip(",\n ").join([]) + (",\n          ".join(items)) + s[k:]
    open(path, "w", encoding="utf-8").write(s)


pages = {p: p.replace("/", "__") + ".json" for p in b.PAGES}
for p, fn in pages.items():
    data = {}
    for lang in LANGS:
        f = os.path.join(TR, lang, fn)
        if os.path.exists(f):
            data[lang] = json.load(open(f, encoding="utf-8"))
    if data:
        merge(os.path.join(SITE, "site", p), "window.I18N", data)
        print("merged", p, list(data))
foot = {lang: json.load(open(os.path.join(TR, lang, "_foot.json"))) for lang in LANGS if os.path.exists(os.path.join(TR, lang, "_foot.json"))}
if foot:
    merge(os.path.join(SITE, "site/_foot.js"), "FOOT", foot); print("merged _foot", list(foot))
tc = {lang: json.load(open(os.path.join(TR, lang, "tribute-contrib.json"))) for lang in LANGS if os.path.exists(os.path.join(TR, lang, "tribute-contrib.json"))}
if tc:
    LANGS = list(tc)
    merge_tribute(os.path.join(SITE, "site/pages/tribute.html"), tc); print("merged tribute contrib", list(tc))
