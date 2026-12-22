#!/usr/bin/env python3
"""Build the published site from site/: English at the root, every other language in its own folder.

Single source: each page in site/ carries its text in an inline window.I18N = { en:{...}, vi:{...}, ja:{...},
zh:{...} } next to the markup (one fact in every language, edited in one place). This script renders each page once
per language, the Fotollection way (one template, one folder per language):

  /            English       (html lang en)
  /de/         Deutsch       (html lang de)
  /es/         Espanol       (html lang es)
  /fr/         Francais      (html lang fr)
  /it/         Italiano      (html lang it)
  /vi/         Tieng Viet    (html lang vi)
  /ru/         Russian       (html lang ru)
  /uk/         Ukrainian     (html lang uk)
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
                "pages/tribute.html": ("monthly", "0.6"), "pages/christmas.html": ("monthly", "0.5"),
                "pages/theme.html": ("monthly", "0.6"), "pages/theme/dark_night.html": ("monthly", "0.5"),
                "pages/theme/strawberry_dark.html": ("monthly", "0.5"), "pages/theme/strawberry_light.html": ("monthly", "0.5")}
SITE_URL = "https://hoangphi01.github.io/novax9/"

LANGS = [  # order = the menu order (English first, then by the language's own name as Fotollection does)
    {"code": "en", "tag": "en", "dir": "", "og": "en_US", "name": "English"},
    {"code": "de", "tag": "de", "dir": "de/", "og": "de_DE", "name": "Deutsch"},
    {"code": "es", "tag": "es", "dir": "es/", "og": "es_ES", "name": "Español"},
    {"code": "fr", "tag": "fr", "dir": "fr/", "og": "fr_FR", "name": "Français"},
    {"code": "it", "tag": "it", "dir": "it/", "og": "it_IT", "name": "Italiano"},
    {"code": "vi", "tag": "vi", "dir": "vi/", "og": "vi_VN", "name": "Tiếng Việt"},
    {"code": "ru", "tag": "ru", "dir": "ru/", "og": "ru_RU", "name": "Русский"},
    {"code": "uk", "tag": "uk", "dir": "uk/", "og": "uk_UA", "name": "Українська"},
    {"code": "ja", "tag": "ja", "dir": "ja/", "og": "ja_JP", "name": "日本語"},
    {"code": "zh", "tag": "zh-Hans", "dir": "zh/", "og": "zh_CN", "name": "简体中文"},
]
PAGES = [
    "index.html", "get-started.html", "install.html", "faq.html", "documentation.html", "changelog.html",
    "pages/guide.html", "pages/convert.html", "pages/gallery.html", "pages/safety.html", "pages/limitations.html",
    "pages/contribute.html", "pages/tribute.html", "pages/christmas.html",
    "pages/theme.html", "pages/theme/dark_night.html", "pages/theme/strawberry_dark.html", "pages/theme/strawberry_light.html",
]
TEMPLATES = ["pages/_template.html", "pages/blog/_post-template.html"]  # footer-synced in site/, never published
# The end-of-page support box (owner 2026-12-20: "box coffee nen o cuoi moi subpage") lives in the footer template between
# <!-- support:start --> and <!-- support:end -->. Pages that already carry their own box (home: in A gift to the community;
# Install: Step 6; Changelog: at the top; FAQ: Sponsor + Buy me a coffee at the end) drop it here, so no page asks twice.
# The theme pages carry none (owner 2026-12-22: a theme you buy is already the contribution, so no coffee box there).
SUPPORT_OWN = {"index.html", "install.html", "changelog.html", "faq.html",
               "pages/theme.html", "pages/christmas.html", "pages/theme/dark_night.html",
               "pages/theme/strawberry_dark.html", "pages/theme/strawberry_light.html"}


def footer_for(tpl, page):
    if page in SUPPORT_OWN:
        tpl = re.sub(r"  <!-- support:start.*?<!-- support:end -->\n", "", tpl, count=1, flags=re.S)
    return tpl.replace("{{ROOT}}", "../" * page.count("/")).rstrip("\n")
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


ENTITY_AMP = re.compile(r"&(?!(?:#\d+|#x[0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);)")


def esc_text(s):
    """escape for HTML text / attributes, but keep a real entity (&rarr; &#x27;) as it is: a string written with an
    entity and no tag (an FAQ answer with "Setup &rarr; Version Disp.") must render the arrow, not the word"""
    return ENTITY_AMP.sub("&amp;", s).replace("<", "&lt;").replace(">", "&gt;")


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
EXCL = set()      # (page, lang code) built but kept out of search: noindex, no hreflang, not in the sitemap
CONTRIB = {}      # tribute: GitHub user -> [line per language in tribute LANGS order] (for its JSON-LD)
TRIBUTE_LANGS = ["en", "vi", "ja", "zh", "de", "fr", "it", "ru", "uk", "es"]


def image_info(rel):
    """(width, height, mime) of a PNG / JPEG in the published tree, or None"""
    for base in (SRC, ROOT):
        p = os.path.join(base, rel)
        if os.path.exists(p):
            break
    else:
        return None
    with open(p, "rb") as f:
        h = f.read(1 << 17)
    if h[:8] == b"\x89PNG\r\n\x1a\n":
        w, hh = __import__("struct").unpack(">II", h[16:24]); return w, hh, "image/png"
    if h[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(h):
            if h[i] != 0xFF:
                i += 1; continue
            mk = h[i + 1]; ln = int.from_bytes(h[i + 2:i + 4], "big")
            if 0xC0 <= mk <= 0xCF and mk not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(h[i + 7:i + 9], "big"), int.from_bytes(h[i + 5:i + 7], "big"), "image/jpeg"
            i += 2 + ln
    return None


def social(text, d, problems, where):
    """One social block per page, rebuilt from og:image + the (translated) og:title / og:description: og:image type,
    size and alt, and the twitter card. Old og:image:* / twitter:* lines are dropped first, so no page has half a set."""
    m = re.search(r'<meta property="og:image" content="([^"]*)" />', text)
    if not m:
        return text
    img = m.group(1)
    text = re.sub(r'\n?<meta (?:property="og:image:(?:secure_url|type|width|height|alt)"|name="twitter:[\w:]+") content="[^"]*" />', "", text)
    m = re.search(r'<meta property="og:image" content="([^"]*)" />', text)
    og = lambda prop: (re.search(r'<meta property="%s" content="([^"]*)" />' % prop, text) or [None, ""])[1]
    info = image_info(img.replace(SITE_URL, ""))
    if not info:
        problems.append("%s: og:image %s not found or not PNG / JPEG" % (where, img))
    alt = esc_attr(d.get("og-image-alt", ""))
    lines = []
    if info:
        lines += ['<meta property="og:image:type" content="%s" />' % info[2],
                  '<meta property="og:image:width" content="%d" />' % info[0], '<meta property="og:image:height" content="%d" />' % info[1]]
    lines += ['<meta property="og:image:alt" content="%s" />' % alt, '<meta name="twitter:card" content="summary_large_image" />',
              '<meta name="twitter:title" content="%s" />' % og("og:title"), '<meta name="twitter:description" content="%s" />' % og("og:description"),
              '<meta name="twitter:image" content="%s" />' % img, '<meta name="twitter:image:alt" content="%s" />' % alt]
    return text[:m.end()] + "\n" + "\n".join(lines) + text[m.end():]


def width(s):
    """display width: East Asian wide / full-width characters count 2 (what a search snippet fits)"""
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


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


# Be Vietnam Pro files the FIRST screen of every page needs, per language, preloaded so the text does not reflow when the
# web font arrives (FAQ CLS 0.106 -> 0.036 when measured 2026-12-19). Measured on every page at 1440 and 390 px: the text
# in the first viewport, by weight and by the unicode-range subset each character falls in. ru / uk set their text in
# the system sans (only the NOVAX9 wordmark is Be Vietnam Pro, 800); ja / zh set Latin letters and figures in it.
# vi also needs latin-ext + vietnamese (700 / 800 of those are not on every page's first screen, so they are not listed).
# 500 and the italics are on no first screen except the home hero's <em> (italic 800). Re-measure when a page's top changes.
FONT_DIR = "assets/fonts/be-vietnam-pro/bvp-%s.woff2"
FONT_PRELOAD = {"ru": ["latin-800"], "uk": ["latin-800"],
                "vi": ["latin-400", "latin-600", "latin-700", "latin-800", "latin-ext-400", "latin-ext-600", "vietnamese-400",
                       "vietnamese-600"]}
FONT_PRELOAD_DEFAULT = ["latin-400", "latin-600", "latin-700", "latin-800"]   # en de es fr it ja zh
FONT_PRELOAD_PAGE = {("index.html", c): ["latin-800i"] for c in ("en", "de", "es", "fr", "it")}
FONT_PRELOAD_PAGE[("index.html", "vi")] = ["latin-800i", "vietnamese-800i"]


def font_preloads(page, code):
    files = FONT_PRELOAD.get(code, FONT_PRELOAD_DEFAULT) + FONT_PRELOAD_PAGE.get((page, code), [])
    return "".join('\n<link rel="preload" href="%s%s" as="font" type="font/woff2" crossorigin />' % ("../" * page.count("/"), FONT_DIR % f)
                   for f in files)


# Lucide icons drawn at build time: the same <svg> lucide.createIcons() (assets/js/icons.js) makes in the browser, so a
# page no longer spends its first main-thread task swapping every <i data-lucide> (87 ms on a phone, measured 2026-12-19)
# and icons show without JavaScript. createIcons() stays for icons a script adds later (the back-to-top arrow).
ICON_BASE = [("xmlns", "http://www.w3.org/2000/svg"), ("width", "24"), ("height", "24"), ("viewBox", "0 0 24 24"), ("fill", "none"),
             ("stroke", "currentColor"), ("stroke-width", "2"), ("stroke-linecap", "round"), ("stroke-linejoin", "round"),
             ("aria-hidden", "true")]
ICON_TAG = re.compile(r"<i\b([^<>]*\bdata-lucide=\"([a-z0-9-]+)\"[^<>]*)></i>")
ICON_ATTR = re.compile(r'([^\s=/>]+)(?:="([^"]*)")?')
ICONS = {}


def inline_icons(text):
    def svg(m):
        body = ICONS.get(m.group(2))
        if body is None:            # not in icons.js: left as it is (tools/check-icons.py fails on it)
            return m.group(0)
        attrs = dict(ICON_BASE)     # createIcons(): base attributes, then the <i>'s own (class last, prefixed)
        cls = ""
        for a in ICON_ATTR.finditer(m.group(1)):
            if a.group(1) == "class":
                cls = a.group(2) or ""
            else:
                attrs[a.group(1)] = a.group(2) or ""
        attrs["class"] = ("lucide lucide-%s %s" % (m.group(2), cls)).strip()
        return "<svg %s>%s</svg>" % (" ".join('%s="%s"' % kv for kv in attrs.items()), body)
    parts = re.split(r"(<script\b.*?</script>)", text, flags=re.S)   # never inside a script (strings scripts insert later)
    return "".join(p if i % 2 else ICON_TAG.sub(svg, p) for i, p in enumerate(parts))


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

    # The language button lives in the BAR, right after the nav (owner 2026-12-19: on a phone it sits next to the
    # hamburger, visible without opening the menu). The source keeps its <!--lang-menu--> marker inside the nav; the
    # build moves it past that nav's </nav>. On a wide screen the bar reads logo .. nav, language - as before.
    # The nav's coffee (support) button moves out with it (owner 2026-12-19: on a phone it sits next to the hamburger too),
    # placed before the language button, so a wide screen still reads .. Sponsor, Coffee, language.
    i = src.find("<!--lang-menu-->")
    if i >= 0:
        j = src.find("</nav>", i)
        lm = lang_menu(page, lang, menu_foot, built_langs)
        k = src.rfind('<a class="nav-btn tip"', src.rfind('<nav class="nav-right"', 0, i), i)
        tip = ""
        if k >= 0:
            e = src.find("</a>", k) + len("</a>")
            tip = src[k:e].replace('<a class="nav-btn tip"', '<a class="nav-btn tip" aria-label="Buy me a coffee"', 1) + "\n      "
            src = src[:k].rstrip(" ") + src[e:].lstrip("\n")
            i = src.find("<!--lang-menu-->"); j = src.find("</nav>", i)
        text = src[:i].rstrip(" ") + src[i + len("<!--lang-menu-->"):j].lstrip("\n") + "</nav>\n      " + tip + lm + src[j + len("</nav>"):]
    else:
        text = src
    # footer
    depth = page.count("/")
    text = re.sub(r"<!-- footer:start.*?<!-- footer:end -->", lambda _: footer_for(footer_tpl, page), text, count=1, flags=re.S)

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
    cluster = [l for l in built_langs if (page, l["code"]) not in EXCL]
    alts = "".join('\n<link rel="alternate" hreflang="%s" href="%s" />' % (l["tag"], url_of(l, page)) for l in cluster)
    alts += '\n<link rel="alternate" hreflang="x-default" href="%s" />' % url_of(LANGS[0], page)
    if (page, code) in EXCL:      # mostly English fallback: keep it for readers, out of search (no duplicate of /en)
        alts = ""
        text = re.sub(r'<meta name="robots" content="[^"]*" />', '<meta name="robots" content="noindex, follow" />', text, count=1)
    text = re.sub(r'(<link rel="canonical" href="[^"]*" />)', lambda m: m.group(1) + alts, text, count=1)
    text = re.sub(r'<meta property="og:url" content="[^"]*" />', '<meta property="og:url" content="%s" />' % url, text, count=1)
    text = re.sub(r'(<meta property="og:locale:alternate" content="[^"]*" />\n?)+', "", text)
    others = "".join('<meta property="og:locale:alternate" content="%s" />\n' % l["og"] for l in cluster if l is not lang)
    text = re.sub(r'<meta property="og:locale" content="[^"]*" />\n?',
                  lambda m: '<meta property="og:locale" content="%s" />\n%s' % (lang["og"], others), text, count=1)
    if page == "index.html" and code == "en":
        homes = {l["code"]: url_of(l, "index.html").replace(SITE_URL, "./") for l in built_langs}
        text = text.replace("<title", REDIRECT % json.dumps(homes) + "<title", 1)

    # JSON-LD
    def en_page(u):
        """the page path of an English site URL, or None"""
        if not isinstance(u, str) or not u.startswith(SITE_URL):
            return None
        rest = u[len(SITE_URL):]
        return "index.html" if rest == "" else rest if rest in PAGES else None

    def node(n):
        t = n.get("@type")
        if "inLanguage" in n and t != "WebSite":
            n["inLanguage"] = lang["tag"]
        for f in ("url", "@id"):
            pg = en_page(n.get(f))
            if pg:
                n[f] = url_of(lang, pg)
        if t in ("CollectionPage", "WebPage"):
            n["name"] = d.get("meta-title", n.get("name"))
            n["description"] = d.get("meta-desc", n.get("description"))
        if t == "SoftwareApplication":
            if "ld-desc" in d:
                n["description"] = d["ld-desc"]
            elif code != "en":
                n["description"] = d.get("meta-desc", n.get("description"))
        if t == "BreadcrumbList":
            names = {"index.html": "nav-home", "pages/contribute.html": "nav-contribute", "pages/tribute.html": "nav-tribute"}
            for it in n.get("itemListElement", []):
                pg = en_page(it.get("item"))
                if pg:
                    it["item"] = url_of(lang, pg)
                    if names.get(pg) in d:
                        it["name"] = d[names[pg]]
        if t == "Person" and n.get("alternateName") in CONTRIB:
            lines = CONTRIB[n["alternateName"]]
            i = TRIBUTE_LANGS.index(code) if code in TRIBUTE_LANGS else 0
            n["description"] = lines[i] if i < len(lines) and lines[i] else lines[0]
        for v in n.values():
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, dict):
                    node(x)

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
            if t == "WebSite" and "inLanguage" in data:
                data["inLanguage"] = [l["tag"] for l in built_langs]
            node(data)
        return m.group(1) + "\n" + json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/") + "\n" + m.group(3)
    text = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, text, flags=re.S)
    text = re.sub(r"\n<script type=\"application/ld\+json\"></script>", "", text)
    text = social(text, d, problems, "%s [%s]" % (page, code))

    # the page keeps its own dictionary (+ English for fallback), with the footer strings merged in
    span = find_dict(text, "window.I18N")
    if span:
        keep = {"en": dict(foot.get("en", {}), **en)}
        if code != "en":
            keep[code] = dict(foot.get(code, {}), **mine)
        lit = json.dumps(keep, ensure_ascii=False, indent=1).replace("</", "<\\/")
        text = text[:span[0]] + lit + text[span[1]:]

    text = re.sub(r'(<link rel="stylesheet" href="[^"]*assets/css/site\.css[^"]*" />)', lambda m: m.group(1) + font_preloads(page, code),
                  text, count=1)
    text = inline_icons(text)
    text = put_downloads(text, code)
    return relink_all(text, posixpath.dirname(page), 1 if lang["dir"] else 0)


# Release downloads on the home page (owner 2026-12-19; exact count since 2026-12-20): the sum of GitHub's
# download_count over every asset of every release, as is. It counts DOWNLOADS, not people (one install takes several
# files), so it is shown exact, never divided or estimated (owner 2026-12-20; it was total / 3 on 2026-12-19). Read once
# per build (GITHUB_TOKEN in Actions; anonymous works too). Shown under Get started as "N downloads", nothing else
# (owner). No answer -> the count is left out, the build does not fail. Since 2026-12-21 this baked number is only the
# fallback: an inline script on the home page re-reads the same sum in the visitor's browser and swaps it in (owner).
DL_REPO = "hoangphi01/novax9"
DL_SEP = {"en": ",", "de": ".", "es": ".", "fr": "\u202f", "it": ".", "vi": ".", "ru": "\u202f", "uk": "\u202f", "ja": ",", "zh": ","}
_dl = []


def downloads():
    if _dl:
        return _dl[0]
    n = None
    if os.environ.get("NOVAX9_NO_NET") != "1":
        import urllib.request
        try:
            total, page = 0, 1
            while True:
                req = urllib.request.Request("https://api.github.com/repos/%s/releases?per_page=100&page=%d" % (DL_REPO, page),
                                             headers={"Accept": "application/vnd.github+json", "User-Agent": "novax9-site-build"})
                tok = os.environ.get("GITHUB_TOKEN")
                if tok:
                    req.add_header("Authorization", "Bearer " + tok)
                rel = json.load(urllib.request.urlopen(req, timeout=10))
                total += sum(a.get("download_count", 0) for r in rel for a in r.get("assets", []))
                if len(rel) < 100:
                    break
                page += 1
            n = total
        except Exception as e:
            print("WARN: release downloads not read (%s) - the home page leaves the line out" % e)
    _dl.append(n if n and n >= 10 else None)
    return _dl[0]


def put_downloads(text, code):
    if "{DL}" not in text:
        return text
    n = downloads()
    if n is None:
        return re.sub(r'<span class="dl">.*?</span></span>', "", text, flags=re.S)
    return text.replace("{DL}", "{:,}".format(n).replace(",", DL_SEP.get(code, ",")))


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
    for m in re.finditer(r"&amp;(#\d+|#x[0-9a-fA-F]+|[a-zA-Z]+);", text):   # an entity escaped twice shows as text
        problems.append("%s: double-escaped entity &amp;%s; (shows as text)" % (rel, m.group(1))); break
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
    icons_src = open(os.path.join(SRC, "assets", "js", "icons.js"), encoding="utf-8").read()
    srcs, lits = {}, {"__foot": foot_src[slice(*find_dict(foot_src, "FOOT"))], "__icons": icons_src[slice(*find_dict(icons_src, "var ICONS"))]}
    for page in PAGES:
        s = open(os.path.join(SRC, page), encoding="utf-8").read()
        srcs[page] = s
        span = find_dict(s, "window.I18N")
        if not span:
            sys.exit("%s has no window.I18N" % page)
        lits[page] = s[span[0]:span[1]]
    ev = eval_literals(lits)
    foot = ev.pop("__foot")
    ICONS.update(ev.pop("__icons"))
    built = [l for l in LANGS if all(l["code"] in ev[p] for p in PAGES)]
    # a partial page (the changelog) that is still mostly English in a language stays out of search for that language
    for page in PARTIAL:
        en_keys = [k for k in ev[page]["en"]]
        for l in built:
            own = ev[page].get(l["code"], {})
            if l["code"] != "en" and sum(1 for k in en_keys if k not in own) > len(en_keys) / 2:
                EXCL.add((page, l["code"]))
    # the tribute contributor lines (its JSON-LD Person descriptions follow the page language)
    trib = srcs["pages/tribute.html"]
    cl = trib[trib.index("var CONTRIB = ") + len("var CONTRIB = "):]
    cl = cl[:cl.index("];") + 1]
    for c in eval_literals({"c": "{a:" + cl + "}"})["c"]["a"]:
        CONTRIB[c["u"]] = c["d"]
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
                                      lambda _: footer_for(footer_tpl, t), s, count=1, flags=re.S)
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
    warns = []
    for rel, text in outputs.items():
        if rel.endswith(".html") and not rel.startswith("site/"):
            t = re.search(r"<title[^>]*>([^<]*)</title>", text)
            dsc = re.search(r'<meta name="description" content="([^"]*)" />', text)
            if t and width(htmlmod.unescape(t.group(1))) > 65:
                warns.append("%s: title is %d wide (aim <= 65)" % (rel, width(htmlmod.unescape(t.group(1)))))
            if dsc and width(htmlmod.unescape(dsc.group(1))) > 160:
                warns.append("%s: description is %d wide (aim <= 160)" % (rel, width(htmlmod.unescape(dsc.group(1)))))
    for w in warns:
        print("WARN", w)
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
    def lastmod(page):           # the last commit that touched the page source (Actions checks out full history)
        try:
            r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", os.path.join("site", page)], cwd=ROOT,
                               capture_output=True, text=True)
            return r.stdout.strip() or TODAY
        except OSError:
            return TODAY
    meta = {p: "\n    <lastmod>%s</lastmod>\n    <changefreq>%s</changefreq>\n    <priority>%s</priority>" % (lastmod(p), cf, pr)
            for p, (cf, pr) in SITEMAP_META.items()}
    rows = []
    for page in PAGES:
        cluster = [l for l in built if (page, l["code"]) not in EXCL]
        for l in cluster:
            alts = "".join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (a["tag"], url_of(a, page)) for a in cluster)
            alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % url_of(LANGS[0], page)
            rows.append("  <url>\n    <loc>%s</loc>%s%s\n  </url>" % (url_of(l, page), meta.get(page, ""), alts))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


if __name__ == "__main__":
    main()
