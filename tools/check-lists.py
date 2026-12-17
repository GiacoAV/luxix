#!/usr/bin/env python3
"""Fail if any page has an <ol>/<ul> that no CSS rule styles (it would show the browser-default indent and markers).

STYLE_RULE SL-21: lists are styled explicitly (`.prose ol` + `::marker`, or a grid row with a badge). A common slip is
putting the container class ON the list (`<ol class="prose">`): `.prose ol` only matches a list INSIDE `.prose`, so
the list silently falls back to the default look. This check reads assets/css/site.css plus each page's own <style>,
and for every list asks: does some selector whose last part is `ol`/`ul` (or one of the list's own classes) match it,
given the classes on its ancestors? Run from the site root: python3 tools/check-lists.py
"""
import glob, re, sys
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def selectors(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out = []
    for head, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if head.strip().startswith("@"):
            continue
        styles_list = bool(re.search(r"(^|;)\s*(padding(-left)?|list-style(-type)?)\s*:", body))
        for sel in head.split(","):
            parts = [p for p in re.split(r"[\s>+~]+", re.sub(r"::?[a-z-]+(\([^)]*\))?", "", sel).strip()) if p]
            # a rule counts only if it names the list tag itself, or sets the list's indent / markers
            if parts and (styles_list or re.match(r"^(ol|ul)\b", parts[-1])):
                out.append(parts)
    return out


def parse(compound):
    tag = re.match(r"^[a-z0-9]*", compound).group(0)
    return tag, set(re.findall(r"\.([\w-]+)", compound)), set(re.findall(r"#([\w-]+)", compound))


def matches(compound, tag, classes, ident):
    t, c, i = parse(compound)
    return (not t or t == tag) and c <= classes and i <= ({ident} if ident else set()) and (t or c or i)


class Lists(HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []; self.lists = []; self.style = ""; self.in_style = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        node = (tag, set((a.get("class") or "").split()), a.get("id"))
        if tag in ("ol", "ul"):
            self.lists.append((self.getpos()[0], node, list(self.stack)))
        if tag == "style":
            self.in_style = True
        if tag not in VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k][0] == tag:
                del self.stack[k:]; break

    def handle_data(self, d):
        if self.in_style:
            self.style += d


base = selectors(open("assets/css/site.css", encoding="utf-8").read())
bad = 0
pages = sorted(glob.glob("*.html") + glob.glob("pages/**/*.html", recursive=True) + ["assets/_footer.html"]
               + glob.glob("_src/**/*.html", recursive=True)  # sources (templates included)
               + [f for l in ("vi", "ja", "zh") for f in glob.glob(l + "/**/*.html", recursive=True)])  # built languages
for f in pages:
    p = Lists(); p.feed(open(f, encoding="utf-8").read())
    sels = base + selectors(p.style)
    for line, (tag, cls, ident), anc in p.lists:
        ok = False
        for parts in sels:
            if not matches(parts[-1], tag, cls, ident):
                continue
            # every earlier compound must match some ancestor, in order
            k = len(anc)
            for comp in reversed(parts[:-1]):
                while k > 0 and not matches(comp, *anc[k - 1]):
                    k -= 1
                if k == 0:
                    break
                k -= 1
            else:
                ok = True; break
        if not ok:
            print("UNSTYLED <%s class=%r> %s:%d" % (tag, " ".join(sorted(cls)), f, line)); bad += 1
print("lists: %d pages checked, %s" % (len(pages), "all styled" if not bad else "%d unstyled" % bad))
sys.exit(1 if bad else 0)
