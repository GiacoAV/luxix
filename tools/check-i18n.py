#!/usr/bin/env python3
"""Fail on i18n mistakes the build would hide: duplicate keys, a language drifting from English, a data-i key with no
string, and a translation that changed something it must keep (a command, a file name, a link, a number).

Sources: each page in site/ defines window.I18N = { en:{...}, vi:{...}, ja:{...}, zh:{...} }; site/_foot.js holds
the shared footer / menu strings. tools/build-site.py renders one copy per language. This check fails on:
  - a key defined twice in one language block (a JS object silently keeps the last one);
  - a key in English but missing in another language (the changelog may be partial: older entries stay English),
    or a key in another language that English does not have;
  - a data-i / data-i-ATTR key in the markup that neither the page nor _foot.js defines;
  - INVARIANTS: every <code>...</code>, every href, every file name (NAME.EXT), every version (0.3.0) and every number
    in an English string must also appear in its translation. Translators reword prose; they never change the steps.
Run from the site root: python3 tools/check-i18n.py
"""
import glob, json, re, subprocess, sys

LANGS = ("en", "vi", "ja", "zh", "de", "fr", "it", "ru", "uk", "es")
PARTIAL = {"site/changelog.html"}
OPTIONAL = {"og-title", "og-desc"}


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


def literal(text, marker):
    at = text.find(marker)
    if at < 0:
        return None
    i = start = text.index("{", at); depth = 0; n = len(text)
    while i < n:
        c = text[i]
        if c in "\"'`":
            q = c; i += 1
            while i < n and text[i] != q:
                i += 2 if text[i] == "\\" else 1
        elif text.startswith("//", i):
            i = text.find("\n", i)
        elif text.startswith("/*", i):
            i = text.find("*/", i) + 1
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1
    return None


def lang_blocks(lit):
    """{lang: body} for the en:{...} / vi:{...} / ja:{...} / zh:{...} members of the literal."""
    res, i, n = {}, 1, len(lit)
    pat = re.compile(r"\s*,?\s*(?:\"|')?(%s)(?:\"|')?\s*:\s*\{" % "|".join(LANGS))
    while i < n:
        m = pat.match(lit, i)
        if not m:
            break
        j, depth, k = m.end(), 1, m.end()
        while depth and k < n:
            c = lit[k]
            if c in "\"'`":
                q = c; k += 1
                while k < n and lit[k] != q:
                    k += 2 if lit[k] == "\\" else 1
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            k += 1
        res[m.group(1)] = lit[j:k - 1]; i = k
    return res


def evaluate(lits):
    js = ("const vm=require('vm');let s='';process.stdin.on('data',d=>s+=d);process.stdin.on('end',()=>{"
          "const a=JSON.parse(s),o={};for(const k in a)o[k]=vm.runInNewContext('('+a[k]+')',{});"
          "process.stdout.write(JSON.stringify(o));});")
    r = subprocess.run(["node", "-e", js], input=json.dumps(lits), capture_output=True, text=True)
    if r.returncode:
        sys.exit("node could not read a dictionary:\n" + r.stderr)
    return json.loads(r.stdout)


FILE = re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:BIN|bin|CUB|cub|cube|S5L|py|md|zip|html|TXT|txt|json|sh|exe|dmg|upd|drawio|png|jpg)\b")
# ASCII boundaries only: in Japanese / Chinese a version or number sits right next to kana / hanzi (0.2.3で, 30秒)
VER = re.compile(r"(?<![0-9A-Za-z.])\d+\.\d+(?:\.\d+)?(?![0-9A-Za-z])")
NUM = re.compile(r"(?<![0-9A-Za-z.#-])\d+(?![0-9A-Za-z.])")


def invariants(v):
    """What a translation must keep, as a multiset of tokens."""
    out = []
    out += ["code:" + c for c in re.findall(r"<code>(.*?)</code>", v, re.S)]
    out += ["href:" + h for h in re.findall(r"href=[\"']([^\"']+)[\"']", v)]
    plain = re.sub(r"<[^>]+>", " ", v)
    out += ["file:" + f for f in FILE.findall(plain)]
    out += ["ver:" + x for x in VER.findall(plain)]
    out += ["num:" + x for x in NUM.findall(VER.sub(" ", plain))]
    return out


def missing_invariants(en, tr):
    have = invariants(tr)
    miss = []
    for t in invariants(en):
        if t in have:
            have.remove(t)
        elif t.startswith("num:") and t[4:] in tr:
            continue  # a number may be written inside a word in CJK (5个, 30秒)
        elif t.startswith("file:") and t[5:] in tr:
            continue
        elif t.startswith("ver:") and re.search(r"(?<![0-9])%s(?![0-9])" % re.escape(t[4:]), tr):
            continue  # Panasonic writes Ver.1.5
        elif t.startswith("ver:") and t.count(".") == 1 and t[4:].replace(".", ",") in tr:
            continue  # a decimal (0.6 s) written with a decimal comma (0,6 giây)
        else:
            miss.append(t)
    return miss


bad = 0
foot_lit = literal(open("site/_foot.js", encoding="utf-8").read(), "FOOT")
pages = sorted(glob.glob("site/*.html") + glob.glob("site/pages/**/*.html", recursive=True))
lits = {"__foot": foot_lit}
texts = {}
for f in pages:
    text = open(f, encoding="utf-8").read()
    lit = literal(text, "window.I18N")
    if lit:
        texts[f] = (text, lit); lits[f] = lit
values = evaluate(lits)
foot_keys = {l: set(keys_of(b)) for l, b in lang_blocks(foot_lit).items()}
for l in LANGS[1:]:
    if l in foot_keys:
        for k in sorted(foot_keys["en"] - foot_keys[l]):
            print("NO STRING %s key %-14s in site/_foot.js" % (l, k)); bad += 1

for f, (text, lit) in texts.items():
    blocks = lang_blocks(lit)
    sets = {}
    for lang, body in blocks.items():
        ks = keys_of(body)
        for k in sorted({k for k in ks if ks.count(k) > 1}):
            print("DUPLICATE %s key %-14s in %s (the later one silently wins)" % (lang, k, f)); bad += 1
        sets[lang] = set(ks)
    en = sets.get("en", set())
    for lang in sets:
        if lang == "en":
            continue
        if f not in PARTIAL:
            for k in sorted(en - sets[lang] - OPTIONAL):
                print("MISSING   %s key %-14s in %s" % (lang, k, f)); bad += 1
        for k in sorted(sets[lang] - en):
            print("EXTRA     %s key %-14s in %s (English has no such key)" % (lang, k, f)); bad += 1
        ev = values[f]
        for k in sorted(sets[lang] & en):
            a, b = ev["en"].get(k), ev[lang].get(k)
            if isinstance(a, str) and isinstance(b, str):
                miss = missing_invariants(a, b)
                if miss:
                    print("CHANGED   %s key %-14s in %s: %s" % (lang, k, f, ", ".join(miss[:5]))); bad += 1
    markup = re.sub(r"<script\b.*?</script>", "", text, flags=re.S)
    used = set(re.findall(r'data-i(?:-[\w-]+)?="([^"]+)"', markup))
    for lang in sets:
        for k in sorted(used - sets[lang] - foot_keys.get(lang, set()) - foot_keys["en"]):
            if lang != "en" and f in PARTIAL:
                continue
            print("NO STRING %s key %-14s in %s" % (lang, k, f)); bad += 1
print("i18n: %d pages checked (%s), %s" % (len(texts), "/".join(LANGS), "clean" if not bad else "%d problems" % bad))
sys.exit(1 if bad else 0)
