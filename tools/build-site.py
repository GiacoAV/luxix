#!/usr/bin/env python3
"""Build the published site from site/: English at the root, every other language in its own folder.

Single source: each page in site/ carries its text in an inline window.I18N = { en:{...}, vi:{...}, ja:{...},
zh:{...} } next to the markup (one fact in every language, edited in one place). This script renders each page once
per language, the Fotollection way (one template, one folder per language):

  /            English       (html lang en)
  /de/         Deutsch       (html lang de)
  /vi/         Tieng Viet    (html lang vi)
  /ja/         Japanese      (html lang ja)
  /zh/         Simplified Chinese (html lang zh-Hans)

What a render does:
  - fills every data-i element with its string (a value holding "<" goes in as HTML, anything else as text - the
    same rule the browser switcher used), and every data-i-ATTR="key" attribute (alt, aria-label, title, content...);
  - <title>, the meta description and the og / twitter title + description come from meta-title / meta-desc
    (og-title / og-desc when a page has a shorter social text);
  - <html lang>, canonical, og:url, og:locale (+ alternates), hreflang for every language + x-default;
  - JSON-LD: inLanguage + url per language, the WebSite block only on the English home, the FAQPage rebuilt from the
    rendered questions so it always matches the page;
  - the language menu (<!--lang-menu--> marker) linking this page in every language;
  - the shared footer (site/assets/_footer.html, {{ROOT}} = the path back to the site root) and its strings (site/_foot.js);
  - in a language folder, relative links to assets and other non-page files get one more "../"; links between
    pages stay as written, so a reader stays in their language;
  - the page keeps only its own language's dictionary (+ English as the fallback) for the strings scripts draw.
Then sitemap.xml with xhtml:link alternates.

A language is built when every built page has its dictionary. The changelog may be partial (older entries stay in
English, marked lang="en"); every other page must define every key.

Run from the repo root:  python3 tools/build-site.py [--check]
Sources live in site/; the result goes to _site/ (git-ignored; GitHub Actions builds and publishes it on every push).
--check builds in memory and writes nothing: it fails when a page parses badly, a JSON-LD block or an inline script
does not parse, a relative link points nowhere, or the footer copy inside a source is stale.
Preview: python3 tools/build-site.py && python3 -m http.server -d _site
"""
import html as htmlmod
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "site")                  # the sources: pages, assets/, robots.txt, _foot.js
OUT = os.path.join(ROOT, "_site")                 # the published site (never committed; GitHub Actions builds it)
# repo folders the pages link to, copied into the output as they are
COPY_DIRS = ["demo", "luts", "docs", "code", "contrib"]
TODAY = __import__("datetime").date.today().isoformat()
SITEMAP_META = {"index.html": ("weekly", "1.0"), "get-started.html": ("weekly", "0.9"), "install.html": ("weekly", "0.9"),
                "faq.html": ("weekly", "0.8"), "documentation.html": ("weekly", "0.8"), "changelog.html": ("weekly", "0.6"),
                "pages/guide.html": ("monthly", "0.8"), "pages/convert.html": ("monthly", "0.7"),
                "pages/gallery.html": ("monthly", "0.7"), "pages/safety.html": ("monthly", "0.7"),
                "pages/limitations.html": ("weekly", "0.6"), "pages/contribute.html": ("monthly", "0.7"),
                "pages/tribute.html": ("monthly", "0.6")}
SITE_URL = "https://hoangphi01.github.io/novax9/"

LANGS = [  # order = the menu order (English first, then by the language's own name as Fotollection does)
    {"code": "en", "tag": "en", "dir": "", "og": "en_US", "name": "English"},
    {"code": "de", "tag": "de", "dir": "de/", "og": "de_DE", "name": "Deutsch"},
    {"code": "vi", "tag": "vi", "dir": "vi/", "og": "vi_VN", "name": "Tiếng Việt"},
    {"code": "ja", "tag": "ja", "dir": "ja/", "og": "ja_JP", "name": "日本語"},
    {"code": "zh", "tag": "zh-Hans", "dir": "zh/", "og": "zh_CN", "name": "简体中文"},
]
PAGES = [
    "index.html", "get-started.html", "install.html", "faq.html", "documentation.html", "changelog.html",
    "pages/guide.html", "pages/convert.html", "pages/gallery.html", "pages/safety.html", "pages/limitations.html",
    "pages/contribute.html", "pages/tribute.html",
]
TEMPLATES = ["pages/_template.html", "pages/blog/_post-template.html"]  # footer-synced in site/, never published
# (the old tools/build-footer.py is folded in here: the footer is assets/_footer.html, {{ROOT}} = path to the site root)
PARTIAL = {"changelog.html"}  # may fall back to English per key
OPTIONAL = {"og-title", "og-desc"}  # a language may leave these out (falls back to meta-title / meta-desc)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


# ---------------------------------------------------------------- dictionaries
def literal_at(text, start):
    """Return (i, j) of the JS object literal whose '{' is at start (string, template and comment aware)."""
    i, depth, n = start, 0, len(text)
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
                return start, i + 1
        i += 1
    raise ValueError("unterminated object literal")


def find_dict(text, marker):
    at = text.find(marker)
    if at < 0:
        return None
    return literal_at(text, text.index("{", at))


def eval_literals(lits):
    """Evaluate JS object literals with node (no code runs but the literal itself)."""
    js = ("const vm=require('vm');let s='';process.stdin.on('data',d=>s+=d);process.stdin.on('end',()=>{"
          "const a=JSON.parse(s),o={};for(const k in a)o[k]=vm.runInNewContext('('+a[k]+')',{});"
          "process.stdout.write(JSON.stringify(o));});")
    r = subprocess.run(["node", "-e", js], input=json.dumps(lits), capture_output=True, text=True)
    if r.returncode:
        sys.exit("node failed to read a dictionary:\n" + r.stderr)
    return json.loads(r.stdout)


# ---------------------------------------------------------------- html scanning
class Scan(HTMLParser):
    """Collect elements with their source offsets: (tag, attrs, start, start_end, inner_end or None)."""

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.lines = [0]
        for m in re.finditer("\n", text):
            self.lines.append(m.end())
        self.stack, self.els = [], []
        self.feed(text); self.close()

    def off(self):
        l, c = self.getpos()
        return self.lines[l - 1] + c

    def handle_starttag(self, tag, attrs):
        s = self.off(); raw = self.get_starttag_text()
        el = {"tag": tag, "attrs": dict(attrs), "start": s, "send": s + len(raw), "iend": None, "end": None}
        self.els.append(el)
        if tag not in VOID and not raw.endswith("/>"):
            self.stack.append(el)

    def handle_startendtag(self, tag, attrs):
        s = self.off(); raw = self.get_starttag_text()
        self.els.append({"tag": tag, "attrs": dict(attrs), "start": s, "send": s + len(raw), "iend": None, "end": None})

    def handle_endtag(self, tag):
        s = self.off()
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k]["tag"] == tag:
                el = self.stack[k]
                el["iend"] = s
                el["end"] = self.text.index(">", s) + 1
                del self.stack[k:]
                return


def esc_text(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def esc_attr(s):
    return esc_text(s).replace('"', "&quot;")


def set_attr(tagtext, name, value):
    """Set one attribute in a start-tag's source text (added before the closing > if absent)."""
    v = esc_attr(value)
    pat = re.compile(r'(\s%s\s*=\s*)("[^"]*"|\'[^\']*\'|[^\s>]+)' % re.escape(name))
    if pat.search(tagtext):
        return pat.sub(lambda m: m.group(1) + '"' + v + '"', tagtext, count=1)
    end = len(tagtext) - (2 if tagtext.endswith("/>") else 1)
    return tagtext[:end].rstrip() + ' %s="%s"' % (name, v) + tagtext[end:]


# ---------------------------------------------------------------- links
def is_page(target):
    return target.split("#")[0].split("?")[0] in PAGES or target.split("#")[0] in ("", "./")


def relink(path, page_dir, depth_extra):
    """A relative URL written in page_dir, as seen from one folder deeper (language folder)."""
    if not path or path.startswith(("#", "/", "data:", "mailto:", "javascript:", "{")) or re.match(r"^[a-z][a-z0-9+.-]*:", path, re.I):
        return path
    target = posixpath.normpath(posixpath.join(page_dir, path.split("#")[0].split("?")[0])) if path.split("#")[0].split("?")[0] else ""
    if target.startswith(".."):
        return path
    if is_page(target) or target in ("", "."):
        # the same page tree exists in the language folder - except folder links like "./" which mean the home
        return path
    return "../" * depth_extra + path


ATTR_URL = re.compile(r'''((?:href|src|poster|data-src|data-full|data-img|data-href)\s*=\s*\\?(["']))(.*?)(\\?\2)''', re.I)
SRCSET = re.compile(r'''(srcset\s*=\s*\\?(["']))(.*?)(\\?\2)''', re.I)
CSSURL = re.compile(r'''(url\(\s*["']?)([^"')]+)''')
JSPATH = re.compile(r'''(["'])((?:\.\./)*(?:assets|demo|luts|docs|code|contrib)/[^"'\s]*)\1''')


def relink_all(text, page_dir, depth_extra):
    if not depth_extra:
        return text
    text = ATTR_URL.sub(lambda m: m.group(1) + relink(m.group(3), page_dir, depth_extra) + m.group(4), text)
    text = SRCSET.sub(lambda m: m.group(1) + ", ".join(
        " ".join([relink(p.strip().split(" ")[0], page_dir, depth_extra)] + p.strip().split(" ")[1:])
        for p in m.group(3).split(",")) + m.group(4), text)
    text = CSSURL.sub(lambda m: m.group(1) + relink(m.group(2), page_dir, depth_extra), text)

    def js(m):
        return m.group(1) + relink(m.group(2), page_dir, depth_extra) + m.group(1)
    # paths written as JS strings (inside <script>), already handled when they sit in an attribute
    out, last = [], 0
    for sm in re.finditer(r"(<script\b[^>]*>)(.*?)(</script>)", text, re.S):
        out.append(text[last:sm.start(2)])
        out.append(JSPATH.sub(js, sm.group(2)) if "ld+json" not in sm.group(1) else sm.group(2))
        last = sm.end(2)
    out.append(text[last:])
    return "".join(out)


# ---------------------------------------------------------------- one page, one language
def url_of(lang, page):
    p = "" if page == "index.html" else page
    return SITE_URL + lang["dir"] + p


def lang_menu(page, lang, foot, built):
    depth = page.count("/") + (1 if lang["dir"] else 0)
    up = "../" * depth
    items = []
    for l in built:
        href = up + l["dir"] + ("" if page == "index.html" else page)
        if not href:
            href = "./"
        cur = ' aria-current="true"' if l is lang else ""
        items.append('<li><a href="%s" hreflang="%s" lang="%s" data-lang="%s"%s>%s</a></li>'
                     % (href, l["tag"], l["tag"], l["code"], cur, l["name"]))
    label = esc_attr(foot.get("lang-menu", "Language"))
    return ('<button class="lang" type="button" popovertarget="lang-menu" aria-label="%s"><i data-lucide="languages"></i>'
            '<span class="lang-code">%s</span></button>\n'
            '        <nav class="card lang-menu" id="lang-menu" popover aria-label="%s"><ul>%s</ul></nav>'
            % (label, lang["code"].upper(), label, "".join(items)))


REDIRECT = """<script>
/* First visit (Fotollection's rule): the English home sends a reader to the home in the language they picked in the
   menu, or else the first of their browser's languages the site has. Never a crawler (it reads every version through
   hreflang + the sitemap). No cookie, no IP. */
(function(){var homes=%s;if(navigator.webdriver||/bot|crawl|spider|slurp|preview/i.test(navigator.userAgent))return;
var saved=null;try{saved=localStorage.getItem('novax9-lang');}catch(e){}var pick=saved&&homes[saved]!==undefined?saved:null;
if(!pick){var w=navigator.languages||[navigator.language||''];for(var i=0;i<w.length&&!pick;i++){var c=String(w[i]).toLowerCase().split('-')[0];if(homes[c]!==undefined)pick=c;}}
if(pick&&pick!=='en')location.replace(homes[pick]+location.search+location.hash);})();
</script>
"""


def render(page, src, lang, dicts, foot, footer_tpl, built_langs, problems):
    code = lang["code"]
    en = dicts["en"]
    mine = dicts.get(code, {})
    d = dict(foot.get("en", {})); d.update(en)
    if code != "en":
        own = dict(foot.get(code, {})); own.update(mine)
        missing = [k for k in d if k not in own and k not in OPTIONAL]
        if missing and page not in PARTIAL:
            problems.append("%s [%s]: no string for %s" % (page, code, ", ".join(sorted(missing)[:8])))
        fallback = set(missing)
        d = own
    else:
        fallback = set()
    menu_foot = dict(foot.get("en", {})); menu_foot.update(foot.get(code, {}))

    text = src.replace("<!--lang-menu-->", lang_menu(page, lang, menu_foot, built_langs))
    # footer
    depth = page.count("/")
    text = re.sub(r"<!-- footer:start.*?<!-- footer:end -->", lambda _: footer_tpl.replace("{{ROOT}}", "../" * depth).rstrip("\n"),
                  text, count=1, flags=re.S)

    scan = Scan(text)
    head_end = text.find("</head>")
    edits = []  # (start, end, replacement)
    taken = []

    def inside_taken(a, b):
        return any(s <= a and b <= e for s, e in taken)

    for el in scan.els:
        a = el["attrs"]
        tagtext = text[el["start"]:el["send"]]
        newtag = tagtext
        for name, key in a.items():
            if name.startswith("data-i-") and key in d:
                newtag = set_attr(newtag, name[7:], d[key])
            elif name.startswith("data-i-") and key not in d and key not in fallback:
                problems.append("%s [%s]: attribute key %s has no string" % (page, code, key))
        k = a.get("data-i")
        meta = None
        if el["tag"] == "title" and el["start"] < head_end:  # the page title, not an SVG <title>
            k = k or "meta-title"
        if el["tag"] == "meta":
            prop = a.get("property") or a.get("name") or ""
            meta = {"description": "meta-desc", "og:title": "og-title", "twitter:title": "og-title",
                    "og:description": "og-desc", "twitter:description": "og-desc"}.get(prop)
        if meta:
            key = meta if meta in d else {"og-title": "meta-title", "og-desc": "meta-desc"}.get(meta, meta)
            if key in d:
                newtag = set_attr(newtag, "content", d[key])
        if k and el["iend"] is not None and k in d and not inside_taken(el["send"], el["iend"]):
            v = d[k]
            inner = v if isinstance(v, str) and "<" in v else esc_text(str(v))
            edits.append((el["start"], el["send"], newtag))
            edits.append((el["send"], el["iend"], inner))
            taken.append((el["send"], el["iend"]))
            continue
        if k and el["iend"] is not None and k in fallback and code != "en":
            newtag = set_attr(newtag, "lang", "en")
        if newtag != tagtext:
            edits.append((el["start"], el["send"], newtag))
    # drop edits that sit inside a replaced inner range (the browser never saw those elements either)
    final = [e for e in edits if not any(s <= e[0] and e[1] <= t and (e[0], e[1]) != (s, t) for s, t in taken)]
    final.sort(key=lambda e: e[0])
    out, last = [], 0
    for s, e, r in final:
        if s < last:
            continue
        out.append(text[last:s]); out.append(r); last = e
    out.append(text[last:])
    text = "".join(out)

    # <html lang>
    text = re.sub(r"<html\b[^>]*>", lambda m: set_attr(set_attr(m.group(0), "lang", lang["tag"]), "data-lang", code), text, count=1)
    # canonical, og:url, locales, hreflang
    url = url_of(lang, page)
    text = re.sub(r'<link rel="canonical" href="[^"]*" />', '<link rel="canonical" href="%s" />' % url, text, count=1)
    alts = "".join('\n<link rel="alternate" hreflang="%s" href="%s" />' % (l["tag"], url_of(l, page)) for l in built_langs)
    alts += '\n<link rel="alternate" hreflang="x-default" href="%s" />' % url_of(LANGS[0], page)
    text = re.sub(r'(<link rel="canonical" href="[^"]*" />)', lambda m: m.group(1) + alts, text, count=1)
    text = re.sub(r'<meta property="og:url" content="[^"]*" />', '<meta property="og:url" content="%s" />' % url, text, count=1)
    text = re.sub(r'(<meta property="og:locale:alternate" content="[^"]*" />\n?)+', "", text)
    others = "".join('<meta property="og:locale:alternate" content="%s" />\n' % l["og"] for l in built_langs if l is not lang)
    text = re.sub(r'<meta property="og:locale" content="[^"]*" />\n?',
                  lambda m: '<meta property="og:locale" content="%s" />\n%s' % (lang["og"], others), text, count=1)
    if page == "index.html" and code == "en":
        homes = {l["code"]: url_of(l, "index.html").replace(SITE_URL, "./") for l in built_langs}
        text = text.replace("<title", REDIRECT % json.dumps(homes) + "<title", 1)

    # JSON-LD
    def ld(m):
        body = m.group(2)
        try:
            data = json.loads(body)
        except ValueError as e:
            problems.append("%s [%s]: JSON-LD does not parse (%s)" % (page, code, e)); return m.group(0)
        t = data.get("@type")
        if t == "WebSite" and code != "en":
            return ""
        if t == "FAQPage":
            data["mainEntity"] = faq_entities(text)
            data["inLanguage"] = lang["tag"]
        else:
            if "inLanguage" in data:
                data["inLanguage"] = lang["tag"] if t != "WebSite" else [l["tag"] for l in built_langs]
            if data.get("url") == url_of(LANGS[0], page):
                data["url"] = url
            if t == "SoftwareApplication" and "ld-desc" in d:
                data["description"] = d["ld-desc"]
        return m.group(1) + "\n" + json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/") + "\n" + m.group(3)
    text = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, text, flags=re.S)
    text = re.sub(r"\n<script type=\"application/ld\+json\"></script>", "", text)

    # the page keeps its own dictionary (+ English for fallback), with the footer strings merged in
    span = find_dict(text, "window.I18N")
    if span:
        keep = {"en": dict(foot.get("en", {}), **en)}
        if code != "en":
            keep[code] = dict(foot.get(code, {}), **mine)
        lit = json.dumps(keep, ensure_ascii=False, indent=1).replace("</", "<\\/")
        text = text[:span[0]] + lit + text[span[1]:]

    return relink_all(text, posixpath.dirname(page), 1 if lang["dir"] else 0)


def strip_tags(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", htmlmod.unescape(s)).strip()


def faq_entities(text):
    out = []
    for m in re.finditer(r'<details class="qa"[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', text, re.S):
        q = strip_tags(re.sub(r'<span class="chev">.*?</span>', "", m.group(1), flags=re.S))
        a = strip_tags(m.group(2))
        out.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    return out


# ---------------------------------------------------------------- checks on the output
class Strict(HTMLParser):
    def __init__(self):
        super().__init__(); self.ok = True


def check_scripts(outputs, problems):
    """Every inline script must parse: one stray quote in a dictionary stops the whole block (the tribute wall
    was blank because of NOVAX9's inside a '...' string, 2026-12-17)."""
    jobs = {}
    for rel, text in outputs.items():
        if not rel.endswith(".html") or rel.startswith("site/"):
            continue
        for n, m in enumerate(re.finditer(r"<script(?![^>]*\bsrc=)(?![^>]*ld\+json)([^>]*)>(.*?)</script>", text, re.S)):
            jobs["%s#%d" % (rel, n + 1)] = ["module" in m.group(1), m.group(2)]
    js = ("const vm=require('vm');let s='';process.stdin.on('data',d=>s+=d);process.stdin.on('end',()=>{"
          "const a=JSON.parse(s),bad=[];for(const k in a){try{if(a[k][0])new vm.SourceTextModule(a[k][1],{identifier:k});"
          "else new vm.Script(a[k][1],{filename:k});}catch(e){bad.push(k+': '+e.message);}}"
          "process.stdout.write(JSON.stringify(bad));});")
    r = subprocess.run(["node", "--experimental-vm-modules", "--no-warnings", "-e", js], input=json.dumps(jobs),
                       capture_output=True, text=True)
    for b in json.loads(r.stdout or "[]"):
        problems.append("script does not parse: " + b)


def check_output(rel, text, problems):
    try:
        p = Strict(); p.feed(text); p.close()
    except Exception as e:  # noqa: BLE001
        problems.append("%s: HTML parse error %s" % (rel, e))
    base = posixpath.dirname(rel)
    for m in re.finditer(r'''(?:href|src)="([^"#?]+)[^"]*"''', re.sub(r"<script\b.*?</script>", "", text, flags=re.S)):
        u = m.group(1)
        if re.match(r"^[a-z][a-z0-9+.-]*:", u, re.I) or u.startswith(("/", "{")):
            continue
        t = posixpath.normpath(posixpath.join(base, u))
        if t not in OUT_PATHS and not any(t == d or t.startswith(d + "/") for d in OUT_DIRS) and not os.path.exists(os.path.join(SRC, t)):
            problems.append("%s: link to %s goes nowhere" % (rel, u))


OUT_PATHS = set()
OUT_DIRS = set()


def main():
    check = "--check" in sys.argv
    footer_tpl = open(os.path.join(SRC, "assets", "_footer.html"), encoding="utf-8").read()
    foot_src = open(os.path.join(SRC, "_foot.js"), encoding="utf-8").read()
    srcs, lits = {}, {"__foot": foot_src[slice(*find_dict(foot_src, "FOOT"))]}
    for page in PAGES:
        s = open(os.path.join(SRC, page), encoding="utf-8").read()
        srcs[page] = s
        span = find_dict(s, "window.I18N")
        if not span:
            sys.exit("%s has no window.I18N" % page)
        lits[page] = s[span[0]:span[1]]
    ev = eval_literals(lits)
    foot = ev.pop("__foot")
    built = [l for l in LANGS if all(l["code"] in ev[p] for p in PAGES)]
    problems = []
    outputs = {}
    OUT_DIRS.update(COPY_DIRS)
    for l in built:
        OUT_PATHS.add(l["dir"].rstrip("/") or ".")
        for page in PAGES:
            OUT_PATHS.add(l["dir"] + page)
            OUT_PATHS.add(posixpath.dirname(l["dir"] + page) or ".")
    for l in built:
        for page in PAGES:
            outputs[l["dir"] + page] = render(page, srcs[page], l, ev[page], foot, footer_tpl, built, problems)
    # templates: footer only, in place
    tpl_out = {}
    for t in TEMPLATES + PAGES:  # keep the footer copy inside each source in step too (one look at site/ = the truth)
        p = os.path.join(SRC, t)
        s = open(p, encoding="utf-8").read()
        tpl_out["site/" + t] = re.sub(r"<!-- footer:start.*?<!-- footer:end -->",
                                      lambda _: footer_tpl.replace("{{ROOT}}", "../" * t.count("/")).rstrip("\n"), s, count=1, flags=re.S)
    outputs.update(tpl_out)
    outputs["sitemap.xml"] = sitemap(built)
    for rel, text in outputs.items():
        if rel.endswith(".html") and not rel.startswith("site/"):
            check_output(rel, text, problems)
            for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
                try:
                    json.loads(m.group(1))
                except ValueError as e:
                    problems.append("%s: JSON-LD does not parse (%s)" % (rel, e))
    check_scripts(outputs, problems)
    for p in problems:
        print("PROBLEM", p)
    langs = ", ".join(l["code"] for l in built)
    # the footer copy inside the sources must be current (a stale one means someone skipped the build)
    stale = [rel for rel, text in outputs.items() if rel.startswith("site/")
             and open(os.path.join(ROOT, rel), encoding="utf-8").read() != text]
    if check:
        print(("STALE footer in: " + ", ".join(stale)) if stale else "site builds clean (%s)" % langs)
        sys.exit(1 if stale or problems else 0)
    for rel in stale:
        with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
            f.write(outputs[rel])
    # write the published tree fresh: static files from site/, the repo folders the pages link to, then the pages
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT, ignore=lambda d, names: [n for n in names if n.startswith("_") or n.endswith(".html") or n == "README.md"
                                                       or (os.path.relpath(d, SRC) == "." and n in ("pages",))])
    shutil.copytree(os.path.join(SRC, "pages"), os.path.join(OUT, "pages"),
                    ignore=lambda d, names: [n for n in names if n.endswith((".html", ".md")) or n.startswith("_")], dirs_exist_ok=True)
    for d in COPY_DIRS:
        shutil.copytree(os.path.join(ROOT, d), os.path.join(OUT, d), dirs_exist_ok=True)
    n = 0
    for rel, text in outputs.items():
        if rel.startswith("site/"):
            continue
        path = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        n += 1
    print("built %d pages in %s -> _site/%s" % (n, langs, ("; footer synced in: " + ", ".join(stale)) if stale else ""))
    sys.exit(1 if problems else 0)


def sitemap(built):
    """Every page in every language, each listing all its versions (changefreq / priority: SITEMAP_META)."""
    meta = {p: "\n    <lastmod>%s</lastmod>\n    <changefreq>%s</changefreq>\n    <priority>%s</priority>" % (TODAY, cf, pr)
            for p, (cf, pr) in SITEMAP_META.items()}
    rows = []
    for page in PAGES:
        for l in built:
            alts = "".join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (a["tag"], url_of(a, page)) for a in built)
            alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % url_of(LANGS[0], page)
            rows.append("  <url>\n    <loc>%s</loc>%s%s\n  </url>" % (url_of(l, page), meta.get(page, ""), alts))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


if __name__ == "__main__":
    main()
