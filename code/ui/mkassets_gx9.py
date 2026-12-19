#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
# Published from the NOVAX9 source tree (developer/gen/mkassets_gx9.py); only its file paths were changed for this repository.
"""Generate developer/gx9/payload/gx9_assets.c + gx9_assets.h: the GX9-only font set (type scale v2), PACKED (D1).

The shared developer/src/assets.c (gen/mkassets.py) carries every face and icon the GX80 build draws (131 KB) and needs
Linux font paths (Noto, Material Symbols). The GX9 payload draws text only, in Barlow faces, so it links this file
instead. Runs on macOS (Pillow + fontTools only).

Format (D1 font repack, 2026-12-18, docs/re/mem030/DATA-FORMATS.md 1.2-1.3; records in developer/src/fontpack.h, drawn by
developer/src/gfx.c built with NOVA_FONTPACK=1 - the GX80 build keeps the byte RLE of assets.h):
  - coverage: the same 4-bit (0..15) raster as before, as a NIBBLE stream (low nibble first; each glyph starts on a byte):
    nibble 0 or 15 + a length nibble L = a run of L + 1 (1..16) pixels of 0 / 15; nibble 1..14 = one pixel of that value.
  - glyph: {u16 off; s8 bx, by; u8 w, h; u16 adv16} = 8 B; off = byte offset into the ONE asset_blob (< 64 KB, asserted).
  - kern: {u8 b; s8 k} = 2 B; the first glyph is implied by ks[a]..ks[a + 1] (pairs sorted by b inside a range).
    The Barlow SemiBold faces share ONE table in font units (upem 1000), scaled at run time:
    k16 = (ku * px * 16 +- 500) / 1000, every non-zero pair kept (RC7b 2026-12-19: the old quarter-pixel cut made text
    ~1 px wider per 200 px than the browser mockup). This script ASSERTS that the run-time formula gives every face
    exactly its own 1/16 px kerning.
    Other faces (Condensed, Medium) keep their own table in 1/16 px (font.kpx = 0).
  - cp: ONE code point table for every face (all faces carry the same characters, asserted).

Faces = the text roles of docs/re/UI_TYPESCALE.md (sizes in glass px):
    F_CAP18   Barlow SemiBold 18            cap   brand line, ISO tab, version, hints, keycaps
    F_MDB     Barlow SemiBold 20            body  tile sub-line, active-look bar, DETAIL line
    F_HDR24   Barlow SemiBold 24            hdr   wordmark, breadcrumb, clock
    F_NAME27  Barlow Condensed SemiBold 27  name  film names, tile titles, NONE, tabs
    F_MD      Barlow Medium 20              the live-view chip (tracked +3 px)
    F_ROW30   Barlow SemiBold 30            row   list rows: label AND value (SETTINGS, sheets, editor rows)
Characters: ASCII + the extras the face really has (cmap-checked; no fallback faces). Missing glyphs draw as '?'.
usage: python3 developer/gen/mkassets_gx9.py [--check]   (--check: fail if the committed files are stale)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')
OUTD = os.path.join(HERE, 'out')                          # code/ui/out in the public repo (generated, not committed)
os.makedirs(OUTD, exist_ok=True)
ASCII = ''.join(chr(c) for c in range(32, 127))
EXTRAS = '·°×–—’…•‹›±µ½'
SPECS = [   # name, file, px, kerning table ('sb' = the shared Barlow SemiBold table in font units, 'own' = 1/16 px), role
    ('F_CAP18', 'Barlow-SemiBold.ttf', 18, 'sb', 'cap'),
    ('F_MDB', 'Barlow-SemiBold.ttf', 20, 'sb', 'body'),
    ('F_HDR24', 'Barlow-SemiBold.ttf', 24, 'sb', 'hdr'),
    ('F_NAME27', 'BarlowCondensed-SemiBold.ttf', 27, 'own', 'name'),
    ('F_MD', 'Barlow-Medium.ttf', 20, 'own', 'chip'),
    ('F_ROW30', 'Barlow-SemiBold.ttf', 30, 'sb', 'row'),     # RC7b (owner 2026-12-18): list rows, label AND value
]
SHARED_TTF = 'Barlow-SemiBold.ttf'


def nibbles(values):
    """4-bit coverage -> nibble list: 0 / 15 + (run - 1) for runs of 1..16, else the value itself (one pixel)."""
    out = []; i = 0; n = len(values)
    while i < n:
        v = values[i]
        if v in (0, 15):
            j = i
            while j < n and values[j] == v and j - i < 16: j += 1
            out += [v, j - i - 1]
        else:
            out.append(v); j = i + 1
        i = j
    if len(out) & 1: out.append(0)                              # pad to a byte; the decoder stops at the last row
    return bytes(out[k] | (out[k + 1] << 4) for k in range(0, len(out), 2))


def unnibble(data, count):
    """Decoder model (the same rules as gfx.c glyph_draw under NOVA_FONTPACK): the first `count` pixels."""
    nib = [x for b in data for x in (b & 15, b >> 4)]; out = []; k = 0
    while len(out) < count:
        v = nib[k]; k += 1
        if v in (0, 15): out += [v] * (nib[k] + 1); k += 1
        else: out.append(v)
    return out[:count]


def gpos_kern(tt):
    """Pair kerning (font units) from the GPOS 'kern' feature, read with fontTools: Pillow on macOS has no raqm, so
    getlength('AV') ignores GPOS. First subtable that covers a pair wins (OpenType lookup order). Returns f(gA, gB)."""
    if 'GPOS' not in tt: return lambda a, b: 0
    g = tt['GPOS'].table
    idx = sorted({i for fr in g.FeatureList.FeatureRecord if fr.FeatureTag == 'kern' for i in fr.Feature.LookupListIndex})
    subs = []
    for li in idx:
        lk = g.LookupList.Lookup[li]
        for st in lk.SubTable:
            if lk.LookupType == 9: st = st.ExtSubTable
            if getattr(st, 'LookupType', 2) != 2 and lk.LookupType not in (2, 9): continue
            subs.append(st)
    def xadv(v): return (getattr(v, 'XAdvance', 0) or 0) if v is not None else 0
    def kern(a, b):
        for st in subs:
            cov = st.Coverage.glyphs
            if a not in cov: continue
            if st.Format == 1:
                for r in st.PairSet[cov.index(a)].PairValueRecord:
                    if r.SecondGlyph == b: return xadv(r.Value1)
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs.get(a, 0); c2 = st.ClassDef2.classDefs.get(b, 0)
                v = xadv(st.Class1Record[c1].Class2Record[c2].Value1)
                if v: return v
        return 0
    return kern


def k16_of(gk, size, upem):
    """The 1/16 px kerning of one pair at one size (round half away from zero, every pair kept)."""
    t = gk * size * 16; k = (abs(t) * 1000 // upem + 500) // 1000 * (1 if t >= 0 else -1)   # half away from 0, as gfx.c
    return max(-127, min(127, k))                                 # every kern kept (RC7b: the quarter-pixel cut drifted text vs the mockup)


def k16_runtime(ku, px):
    """gfx.c kern_of for a shared table (font units): round half away from zero, every pair kept."""
    t = ku * px * 16; k = (abs(t) + 500) // 1000 * (1 if t >= 0 else -1)
    return k


def raster(path, size, chars):
    f0 = ImageFont.truetype(path, size); big = ImageFont.truetype(path, 512); scale = size / 512
    asc, desc = f0.getmetrics(); rows = []
    for ch in chars:
        adv16 = round(big.getlength(ch) * scale * 16)
        bb = f0.getbbox(ch)
        if bb is None or bb[2] <= bb[0] or bb[3] <= bb[1]:
            rows.append((None, 0, 0, 0, 0, adv16)); continue
        w, hh = bb[2] - bb[0], bb[3] - bb[1]
        im = Image.new('L', (w, hh), 0); ImageDraw.Draw(im).text((-bb[0], -bb[1]), ch, font=f0, fill=255)
        rows.append(([round(p * 15 / 255) for p in im.tobytes()], bb[0], bb[1], w, hh, adv16))
    return rows, asc, desc


def generate():
    blob = bytearray(); c = []; stats = []
    h = ['/* GENERATED by developer/gen/mkassets_gx9.py -- DO NOT EDIT. GX9 type scale (docs/re/UI_TYPESCALE.md), packed',
         ' * font records (D1): build gfx.c with NOVA_FONTPACK=1 (developer/src/fontpack.h). */',
         '#pragma once', '#include "gfx.h"   /* NOVA_FONTPACK=1 -> the packed glyph / kern / font records of fontpack.h */',
         '#if !NOVA_FONTPACK', '#error "gx9_assets.c holds packed fonts: build with -DNOVA_FONTPACK=1 (build_payload.sh)"', '#endif']
    chars = None; faces = []
    for name, file, size, kt, role in SPECS:
        path = os.path.join(FONTS, file); tt = TTFont(path); cmap = tt.getBestCmap()
        ch = [x for x in dict.fromkeys(ASCII + EXTRAS) if ord(x) in cmap]
        if chars is None: chars = ch
        assert ch == chars, '%s: character set differs from the first face (one shared cp table)' % name
        faces.append((name, file, size, kt, role, path, tt, cmap))
    n = len(chars); idx = {x: i for i, x in enumerate(chars)}
    letters = [x for x in chars if x.isalnum() or x in ".,'-’"]
    assert n < 256

    # ---- kerning: the shared SemiBold table (font units) + own tables (1/16 px)
    def gks(tt, cmap):
        gk = gpos_kern(tt); upem = tt['head'].unitsPerEm; assert upem == 1000, 'shared kern formula assumes upem 1000'
        return {(idx[a], idx[b]): gk(cmap[ord(a)], cmap[ord(b)]) for a in letters for b in letters}, upem
    sb = [f for f in faces if f[3] == 'sb']; tables = {}
    if sb:
        assert all(f[1] == SHARED_TTF for f in sb)
        ku, upem = gks(sb[0][6], sb[0][7])
        pairs = sorted((a, b, k) for (a, b), k in ku.items() if any(k16_of(k, f[2], upem) for f in sb))
        assert all(-128 <= k <= 127 for _, _, k in pairs), 'shared kern value out of int8'
        for f in sb:                                            # bit-exact: the formula == each face's own table
            for (a, b), k in ku.items():
                assert k16_runtime(k, f[2]) == k16_of(k, f[2], upem), '%s pair %d,%d: run-time kern differs' % (f[0], a, b)
        tables['sb'] = ('kern_sb', pairs)
    def emit_kern(sym, pairs):
        ks = [0] * (n + 1)
        for a, _, _ in pairs: ks[a + 1] += 1
        for i in range(n): ks[i + 1] += ks[i]
        c.append('static const kern %s[]={%s};' % (sym, ','.join('{%d,%d}' % (b, k) for _, b, k in pairs)))
        c.append('static const unsigned short %s_ks[]={%s};' % (sym, ','.join(map(str, ks))))
        return len(pairs) * 2 + (n + 1) * 2
    kbytes = {}
    if 'sb' in tables: kbytes['sb'] = emit_kern(*tables['sb'])
    c.append('static const unsigned short font_cp[]={%s};' % ','.join(str(ord(x)) for x in chars))

    for name, file, size, kt, role, path, tt, cmap in faces:
        rows, asc, desc = raster(path, size, chars); b0 = len(blob); recs = []
        for cov, bx, by, w, hh, adv16 in rows:
            off = len(blob)
            if cov is not None:
                enc = nibbles(cov); assert unnibble(enc, len(cov)) == cov
                blob.extend(enc)
            assert off < 65536 and -128 <= bx < 128 and -128 <= by < 128 and adv16 < 65536
            recs.append((off, bx, by, w, hh, adv16))
        if kt == 'own':
            ku, upem = gks(tt, cmap)
            pairs = sorted((a, b, k16_of(k, size, upem)) for (a, b), k in ku.items() if k16_of(k, size, upem))
            ksym = '%s_k' % name; kbytes[name] = emit_kern(ksym, pairs); kpx = 0; kn = len(pairs); kdesc = '%4d kern' % kn
        else:
            ksym = tables['sb'][0]; kpx = size
            kn = sum(1 for _, _, k in tables['sb'][1] if k16_runtime(k, size)); kdesc = '%4d kern (shared)' % kn
        c.append('static const glyph %s_g[]={%s};' % (name, ','.join('{%d,%d,%d,%d,%d,%d}' % r for r in recs)))
        c.append('const font %s={%s_g,font_cp,%s,%s_ks,%d,%d,%d,%d};' % (name, name, ksym, ksym, n, asc + desc, asc, kpx))
        h.append('extern const font %s;   /* %s: %s %dpx, box %dpx, ascent %d */' % (name, role, file[:-4], size, asc + desc, asc))
        stats.append('%-9s %-5s %6d B glyphs  %4d B records  %s  %d chars' % (name, role, len(blob) - b0, n * 8, kdesc, n))
    assert len(blob) < 65536, 'asset_blob must stay below 64 KB (u16 glyph offsets)'
    tab = n * 8 * len(faces) + sum(kbytes.values()) + 2 * n
    stats.append('tables: glyph records %d B, kern %d B (%s), cp %d B' % (n * 8 * len(faces), sum(kbytes.values()),
                 ', '.join('%s %d' % kv for kv in kbytes.items()), 2 * n))
    body = ['/* GENERATED by developer/gen/mkassets_gx9.py -- DO NOT EDIT. GX9-only fonts (replaces developer/src/assets.c',
            ' * in the GX9 payload), packed (D1: nibble coverage, 8 B glyphs, 2 B kerns, shared SemiBold kerning, one cp table).',
            ' * Barlow / Barlow Condensed, SIL OFL 1.1 (developer/gen/fonts/OFL.txt). */',
            '#include "gx9_assets.h"',
            'const unsigned char asset_blob[%d]={%s};' % (len(blob), ','.join(str(b) for b in blob))] + c
    return '\n'.join(h) + '\n', '\n'.join(body) + '\n', stats, len(blob), tab


def main():
    hs, cs, stats, n, tab = generate()
    ph, pc = os.path.join(OUTD, 'gx9_assets.h'), os.path.join(OUTD, 'gx9_assets.c')
    if '--check' in sys.argv:
        stale = [p for p, s in ((ph, hs), (pc, cs)) if not os.path.exists(p) or open(p).read() != s]
        print('gx9_assets: %s' % ('STALE: ' + ', '.join(os.path.basename(p) for p in stale) if stale else 'up to date'))
        sys.exit(1 if stale else 0)
    open(ph, 'w').write(hs); open(pc, 'w').write(cs)
    for s in stats: print(s)
    print('asset_blob %d B (%.1f KB) + tables %d B = %d B -> %s' % (n, n / 1024, tab, n + tab, os.path.relpath(pc, os.getcwd())))


if __name__ == '__main__':
    main()
