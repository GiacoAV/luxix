#!/usr/bin/env python3
"""Fail on i18n mistakes the browser hides: duplicate keys, EN / VI drift, and data-i keys with no string.

Each page defines window.I18N = { en:{...}, vi:{...} }; assets/js/site.js adds the shared FOOT strings. A JS object
literal silently keeps the LAST of two equal keys, so two sections reusing one key (the home tour and the showcase
both used s1p..s4p) show the wrong text with no error anywhere. This check fails on:
  - a key defined twice in one language block;
  - a key in EN but not VI, or the other way round;
  - a data-i="key" in the markup that neither the page nor FOOT defines (in either language).
Run from the site root: python3 tools/check-i18n.py
"""
import glob, re, sys


def keys_of(src):
    """Top-level keys of one object literal body, in order (a tiny tokenizer: strings, comments, nesting)."""
    out, i, depth, n = [], 0, 0, len(src)
    while i < n:
        c = src[i]
        if c in "\"'`":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            tok = src[i + 1:j]; i = j + 1
            k = i
            while k < n and src[k] in " \t\r\n":
                k += 1
            if depth == 0 and k < n and src[k] == ":":
                out.append(tok)
            continue
        if src.startswith("//", i):
            i = src.find("\n", i); i = n if i < 0 else i; continue
        if src.startswith("/*", i):
            i = src.find("*/", i) + 2; continue
        if c in "{[(":
            depth += 1
        elif c in "}])":
            depth -= 1
        elif depth == 0 and re.match(r"[A-Za-z_$][\w$-]*\s*:", src[i:i + 64]) and (i == 0 or src[i - 1] in ",{ \t\r\n"):
            m = re.match(r"([A-Za-z_$][\w$-]*)\s*:", src[i:]); out.append(m.group(1)); i += m.end(); continue
        i += 1
    return out


def lang_blocks(text, start):
    """From the '{' at start, return {lang: body} for the en:{...} / vi:{...} members."""
    res, i, n = {}, start + 1, len(text)
    while i < n:
        m = re.compile(r"\s*,?\s*(?:\"|')?(en|vi)(?:\"|')?\s*:\s*\{").match(text, i)
        if not m:
            break
        j, depth, k = m.end(), 1, m.end()
        while depth and k < n:
            c = text[k]
            if c in "\"'`":
                q = c; k += 1
                while k < n and text[k] != q:
                    k += 2 if text[k] == "\\" else 1
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            k += 1
        res[m.group(1)] = text[j:k - 1]; i = k
    return res


def dicts(text, marker):
    at = text.find(marker)
    if at < 0:
        return {}
    return lang_blocks(text, text.index("{", at))


site = open("assets/js/site.js", encoding="utf-8").read()
foot = {l: set(keys_of(b)) for l, b in dicts(site, "FOOT").items()}
bad = 0
pages = sorted(glob.glob("*.html") + glob.glob("pages/**/*.html", recursive=True))
for f in pages:
    text = open(f, encoding="utf-8").read()
    d = dicts(text, "window.I18N")
    if not d:
        continue
    sets = {}
    for lang in ("en", "vi"):
        ks = keys_of(d.get(lang, ""))
        dup = sorted({k for k in ks if ks.count(k) > 1})
        for k in dup:
            print("DUPLICATE %s key %-14s in %s (the later one silently wins)" % (lang, k, f)); bad += 1
        sets[lang] = set(ks)
    for k in sorted(sets["en"] - sets["vi"]):
        print("EN only   key %-14s in %s" % (k, f)); bad += 1
    for k in sorted(sets["vi"] - sets["en"]):
        print("VI only   key %-14s in %s" % (k, f)); bad += 1
    used = set(re.findall(r'data-i="([^"]+)"', re.sub(r"<script\b.*?</script>", "", text, flags=re.S)))
    for lang in ("en", "vi"):
        for k in sorted(used - sets[lang] - foot.get(lang, set())):
            print("NO STRING %s key %-14s in %s" % (lang, k, f)); bad += 1
print("i18n: %d pages checked, %s" % (len(pages), "clean" if not bad else "%d problems" % bad))
sys.exit(1 if bad else 0)
