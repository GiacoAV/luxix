# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
# Published from the NOVAX9 source tree (developer/tools/site/setkey.py); only its file paths were changed for this repository.
"""setkey.py - set / insert / substitute ONE key in ONE language block of a site/ page dictionary
(window.I18N) or of site/_foot.js (marker="FOOT"), keeping the rest of the file as written.
  from setkey import set_key, sub_key, get
  set_key("install.html", "ja", "in-p4c", "...", after="in-p4b")    # insert after an existing key, or overwrite
  sub_key("faq.html", "de", "a-tri", "old fragment", "new fragment") # exact, single-occurrence replace
Then run tools/check-i18n.py and tools/build-site.py."""
import json, os, re, importlib.util
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # the public repo root
SITE = REPO
spec = importlib.util.spec_from_file_location("b", SITE + "/tools/build-site.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)


def _block(s, marker, lang):
    i, j = b.find_dict(s, marker)
    m = re.compile(r"(?:\"|')?%s(?:\"|')?\s*:\s*\{" % lang).search(s, i + 1, j)
    k = b.literal_at(s, m.end() - 1)
    return k  # (start '{', end after '}')


def _str_end(s, q):
    i = q + 1
    while s[i] != s[q]:
        i += 2 if s[i] == "\\" else 1
    return i + 1


def set_key(page, lang, key, value, after=None, marker="window.I18N"):
    p = SITE + "/site/" + page
    s = open(p, encoding="utf-8").read()
    bs, be = _block(s, marker, lang)
    blk = s[bs:be]
    m = re.search(r"(?:\"%s\"|'%s'|(?<![\w-])%s)\s*:\s*" % (re.escape(key), re.escape(key), re.escape(key)), blk)
    val = json.dumps(value, ensure_ascii=False)
    if m:
        q = m.end(); e = _str_end(blk, q)
        blk = blk[:q] + val + blk[e:]
    else:
        assert after, "%s %s %s: no such key and no anchor" % (page, lang, key)
        m = re.search(r"(?:\"%s\"|'%s'|(?<![\w-])%s)\s*:\s*" % (re.escape(after), re.escape(after), re.escape(after)), blk)
        assert m, (page, lang, after)
        e = _str_end(blk, m.end())
        blk = blk[:e] + ", %s:%s" % (json.dumps(key), val) + blk[e:]
    open(p, "w", encoding="utf-8").write(s[:bs] + blk + s[be:])


def get(page, lang, key):
    s = open(SITE + "/site/" + page, encoding="utf-8").read()
    i, j = b.find_dict(s, "window.I18N")
    return b.eval_literals({"x": s[i:j]})["x"][lang][key]


def sub_key(page, lang, key, old, new):
    v = get(page, lang, key)
    assert v.count(old) == 1, (page, lang, key, old)
    set_key(page, lang, key, v.replace(old, new))
