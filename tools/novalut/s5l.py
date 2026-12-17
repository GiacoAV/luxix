#!/usr/bin/env python3
"""s5l.py - NOVAX9 custom LUTs for the card: bake .cube -> S5L1, check/rename .cube -> C01.CUB, inspect, and the
camera-side 9^3 reduction (the reference the GX9 reader and the sims are checked against).

Card layout (NOVAX9 0.3.0): A:\\CUSTLUTS\\, up to 16 .S5L + 16 .CUB, any 8.3 name (the camera skips long names).

  s5l.py bake  a.cube b.cube ... --out <card>/CUSTLUTS [--size 17|33] [--clip] [--style auto|none|TAG] [--slots]
  s5l.py cub   a.cube ...        --out <card>/CUSTLUTS [--slots]       check (3D, N 2..33, <= 2 MiB) + copy as .CUB
  Output names: 8.3 from the LUT's TITLE (else the file name), e.g. LEICASTA.S5L; --slots = the old 001.S5L / C01.CUB.
  MAP.TXT in --out lists which file came from which .cube.
  s5l.py info  001.S5L                                                header, CRC, title, style, grid, neutral probe
  s5l.py to9   001.S5L [-o table.gx3]                                 the 9^3 table the GX9 builds from the file

S5L1 container (a clean-room description of the LumiMod/Luminol format):
  0x00 u32 magic 0x314C3553 "S5L1" | 0x04 u32 version 1 | 0x08 u32 flags (bit0 live-view block, bit1 17^3,
  bit2 33^3) | 0x0C u32 CRC32 (zlib) over [0x40, EOF) | 0x10 title[24] UTF-8 <= 23 B NUL-padded | 0x28 reserved[23]
  = 0 | 0x3F u8 photo style | 0x40 live-view block 2,944 B | 0xBC0 YCbCr table N^3 x u32 (Y | Cb<<8 | Cr<<16),
  index (cr*N + cb)*N + y, node k at min(k*step, 255) (step 16 for 17, 8 for 33). Sizes 22,660 / 146,756 B.

Two colour conventions for the table (both valid S5L1):
  delta (default) = the camera's .CUB reader / cube2gx3 build_table(clip=False): unclamped RGB + (LUT(clamped) - clamped),
                    trilinear, round half up. The GX9 .CUB path gives the same colours (<= 1 code at the 9^3 nodes).
  clip  (--clip)  = Luminol bake_s5l.py: clamp RGB, tetrahedral, clamp the output, Python round (half to even);
                    byte-compatible with Luminol's baker, for files that should look identical on an S5.
The live-view block is filled from Luminol's MIT slot map (s5l_slotmap.py) so the files also work on a Luminol S5.

Needs numpy and cube2gx3.py from the original GX80 NOVA by frxncyyy - it is NOT shipped with NOVAX9 (NOVA keeps its
own licence): https://github.com/frxncyyy/nova/blob/main/developer/tools/cube2gx3.py - put it beside this file.
The two refusals the camera makes that cube2gx3 does not (DOMAIN_MAX <= DOMAIN_MIN, a LUT under 2 points) are
checked here, in read_cube below, so the upstream file gives the same results.
"""
import os
import re
import sys
import shutil
import struct
import zlib
import argparse
try:
    import numpy as np
except ImportError:                                        # `python3 -I` skips the user site-packages: add it back
    import site
    site.addsitedir(site.getusersitepackages())
    import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
try:
    import cube2gx3 as C                                   # noqa: E402
except ImportError:
    sys.exit('s5l.py needs cube2gx3.py from the original NOVA by frxncyyy (not shipped with NOVAX9):\n'
             '  https://github.com/frxncyyy/nova/blob/main/developer/tools/cube2gx3.py\n'
             'Download it and put it beside s5l.py.')
from s5l_slotmap import SLOT_MAP                           # noqa: E402

MAGIC, VERSION = 0x314C3553, 1


def read_cube(path):
    """cube2gx3.read_cube plus the two refusals the camera makes (its .CUB reader): DOMAIN_MAX must be above
    DOMAIN_MIN on every channel, and a LUT needs at least 2 points. Same results with the upstream NOVA file."""
    cube, dmin, dmax = C.read_cube(path)
    if cube.shape[0] < 2:
        raise S5LError('%d-point LUT - a LUT needs at least 2 points' % cube.shape[0])
    if np.any(np.asarray(dmax) <= np.asarray(dmin)):
        raise S5LError('DOMAIN_MAX must be greater than DOMAIN_MIN')
    return cube, dmin, dmax
F_LV, F_17, F_33 = 0x01, 0x02, 0x04
HDR, LV_SIZE = 64, 2944
SIZE = {17: HDR + LV_SIZE + 17 ** 3 * 4, 33: HDR + LV_SIZE + 33 ** 3 * 4}      # 22,660 / 146,756
STYLE_TAGS = ("", "VLOG", "STD", "NAT", "VIVD", "LCLASN", "FLAT", "LAND", "PORT",
              "MONO", "LMONO", "LMONOD", "LMONOS", "CNED2", "CNEV2", "709L", "2100HLG")
STYLE_ALIASES = {"V-LOG": 1, "V_LOG": 1, "STANDARD": 2, "NATURAL": 3, "VIVID": 4, "SCENERY": 7, "LANDSCAPE": 7,
                 "PORTRAIT": 8, "LIKE709": 15, "HLG": 16, "2100HLGF": 16}
S5L_SLOTS, CUB_SLOTS = 16, 16                              # owner 2026-12-16: 16 S5L + 16 .cube (was 10)
CUB_MAX_N, CUB_MAX_BYTES = 33, 2 * 1024 * 1024             # Panasonic / LUMIX Lab limit; GX9 read-time cap


class S5LError(ValueError):
    pass


# ---------------------------------------------------------------- .cube source ------------------------------------
def style_code(token):
    t = (token or "").strip().upper()
    if not t or t in ("NONE", "ANY"):
        return 0
    if t in STYLE_TAGS:
        return STYLE_TAGS.index(t)
    if t in STYLE_ALIASES:
        return STYLE_ALIASES[t]
    raise S5LError("unknown photo style tag %r" % token)


def cube_meta(path):
    """TITLE, #LUMIXPHOTOSTYLE and the header facts the camera's names pass checks (first 512 bytes only, like the
    GX9 peek) plus the full-file checks the tool can afford."""
    raw = open(path, 'rb').read()
    title, style, n, one_d = None, 0, None, False
    for line in raw[:65536].decode('utf-8', 'replace').splitlines():
        s = line.lstrip('\ufeff').strip()
        u = s.upper()
        if u.startswith('#LUMIXPHOTOSTYLE'):
            parts = s.split()
            if len(parts) >= 2:
                try:
                    style = style_code(parts[1])
                except S5LError:
                    style = 0
            continue
        if not s or s.startswith('#'):
            continue
        if u.startswith('TITLE'):
            t = s[5:].strip()
            title = t[1:-1] if len(t) >= 2 and t[0] == t[-1] == '"' else t
        elif u.startswith('LUT_3D_SIZE'):
            n = int(s.split()[1])
        elif u.startswith('LUT_1D_SIZE'):
            one_d = True
        elif s[0] in '0123456789-+.':
            break
    return dict(title=title, style=style, n=n, one_d=one_d, size=len(raw))


def truncate_utf8(text, max_bytes=23):
    out = bytearray()
    for ch in text:
        b = ch.encode('utf-8')
        if len(out) + len(b) > max_bytes:
            break
        out += b
    return bytes(out)


# ---------------------------------------------------------------- samplers ----------------------------------------
def _tetra(cube, rgb01):
    """Tetrahedral sampling of an N^3 RGB LUT ([b][g][r] order, values 0..1) at rgb01 (...,3) in 0..1."""
    n = cube.shape[0]
    x = np.clip(rgb01, 0.0, 1.0) * (n - 1)
    i = np.minimum(np.floor(x).astype(int), n - 2)
    d = x - i
    ri, gi, bi = i[..., 0], i[..., 1], i[..., 2]
    dr, dg, db = d[..., 0], d[..., 1], d[..., 2]
    def at(o_b, o_g, o_r):
        return cube[bi + o_b, gi + o_g, ri + o_r]
    c0, c7 = at(0, 0, 0), at(1, 1, 1)
    out = np.empty(rgb01.shape, np.float64)
    # the six tetrahedra, chosen per sample (same ordering rules as the usual tetrahedral LUT lookup)
    conds = [
        (dr >= dg) & (dg >= db),
        (dr >= dg) & (dg < db) & (dr >= db),
        (dr >= dg) & (dg < db) & (dr < db),
        (dr < dg) & (db > dg),
        (dr < dg) & (db <= dg) & (db > dr),
        (dr < dg) & (db <= dg) & (db <= dr),
    ]
    cases = [
        (at(0, 0, 1), at(0, 1, 1), dr, dg, db),
        (at(0, 0, 1), at(1, 0, 1), dr, db, dg),
        (at(1, 0, 0), at(1, 0, 1), db, dr, dg),
        (at(1, 0, 0), at(1, 1, 0), db, dg, dr),
        (at(0, 1, 0), at(1, 1, 0), dg, db, dr),
        (at(0, 1, 0), at(0, 1, 1), dg, dr, db),
    ]
    for m, (c1, c2, w1, w2, w3) in zip(conds, cases):
        w1, w2, w3 = w1[..., None], w2[..., None], w3[..., None]
        v = c0 + (c1 - c0) * w1 + (c2 - c1) * w2 + (c7 - c2) * w3
        out[m] = v[m]
    return np.clip(out, 0.0, 1.0)


def _domain_remap(cube, dmin, dmax):
    """Luminol's DOMAIN handling for --clip: resample the table so its input domain becomes [0,1]."""
    if np.allclose(dmin, 0) and np.allclose(dmax, 1):
        return cube
    n = cube.shape[0]
    k = np.arange(n) / float(n - 1)
    B, G, R = np.meshgrid(k, k, k, indexing='ij')
    pts = np.stack([(R - dmin[0]) / (dmax[0] - dmin[0]), (G - dmin[1]) / (dmax[1] - dmin[1]),
                    (B - dmin[2]) / (dmax[2] - dmin[2])], axis=-1)
    return _tetra(cube, pts)


def node_values(n):
    step = 16 if n == 17 else 8
    return np.minimum(np.arange(n) * step, 255).astype(np.float64)


def build_ycc_table(cube, dmin, dmax, n, clip=False):
    """(n,n,n,3) uint8 {Y,Cb,Cr} indexed [cr][cb][y] = the S5L table content."""
    v = node_values(n)
    CR, CB, Y = np.meshgrid(v, v, v, indexing='ij')         # [cr][cb][y], y fastest
    if not clip:                                            # delta = the camera's .CUB reader / cube2gx3 (clip=False)
        rgb = C.ycc_to_rgb(Y, CB, CR)
        rgbc = np.clip(rgb, 0, 255)
        out = rgb + (C.apply_cube(cube, dmin, dmax, rgbc / 255.0) * 255.0 - rgbc)
        ycc = C.rgb_to_ycc(out)
        return np.clip(np.floor(ycc + 0.5), 0, 255).astype(np.uint8)
    cb, cr = CB - 128.0, CR - 128.0                         # clip = Luminol bake_s5l.py
    rgb01 = np.clip(np.stack([(Y + 1.402 * cr) / 255.0, (Y - 0.344136 * cb - 0.714136 * cr) / 255.0,
                              (Y + 1.772 * cb) / 255.0], axis=-1), 0.0, 1.0)
    o = _tetra(_domain_remap(np.clip(cube, 0, 1), dmin, dmax), rgb01) * 255.0
    r, g, b = o[..., 0], o[..., 1], o[..., 2]
    yo = np.clip(np.round(0.299 * r + 0.587 * g + 0.114 * b), 0, 255)
    cbo = np.clip(np.round(-0.168736 * r - 0.331264 * g + 0.5 * b), -128, 127) + 128
    cro = np.clip(np.round(0.5 * r - 0.418688 * g - 0.081312 * b), -128, 127) + 128
    return np.stack([yo, cbo, cro], axis=-1).astype(np.uint8)


def build_lv_block(cube, dmin, dmax, clip=False):
    """The S5 live-view 0xBEEF block: {0xBEEF, 1}, 729 x 2 u16 at SLOT_MAP positions, 24 B zero pad."""
    k = np.arange(9) / 8.0
    B, G, R = np.meshgrid(k, k, k, indexing='ij')           # [b][g][r]
    rgb01 = np.stack([R, G, B], axis=-1)
    o = (_tetra(_domain_remap(np.clip(cube, 0, 1), dmin, dmax), rgb01) if clip
         else np.clip(C.apply_cube(cube, dmin, dmax, rgb01), 0, 1))
    v6 = np.clip(np.round(o * 63.0), 0, 63).astype(int)
    words = [0] * (LV_SIZE // 2)
    words[0], words[1] = 0xBEEF, 1
    for b in range(9):
        for g in range(9):
            for r in range(9):
                r6, g6, b6 = v6[b, g, r]
                slot = SLOT_MAP[b * 81 + g * 9 + r]
                words[2 + slot * 2] = (r6 & 0x3F) | ((b6 & 0x3F) << 6) | ((g6 & 0x0F) << 12)
                words[2 + slot * 2 + 1] = (g6 >> 4) & 0x03
    return struct.pack('<%dH' % len(words), *words)


# ---------------------------------------------------------------- container ---------------------------------------
def pack(ycc, lv_block, title, style, n):
    if n not in SIZE:
        raise S5LError('grid must be 17 or 33')
    entries = ycc.astype(np.uint32)
    words = (entries[..., 0] | (entries[..., 1] << 8) | (entries[..., 2] << 16)).reshape(-1)
    body = lv_block + struct.pack('<%dI' % (n ** 3), *words.tolist())
    tb = truncate_utf8(title or '', 23)
    hdr = struct.pack('<4I24s23sB', MAGIC, VERSION, F_LV | (F_17 if n == 17 else F_33),
                      zlib.crc32(body) & 0xFFFFFFFF, tb + b'\0' * (24 - len(tb)), b'\0' * 23, style & 0xFF)
    data = hdr + body
    assert len(data) == SIZE[n]
    return data


def parse(data):
    """Fail-closed reader with the camera's rules: exact size, magic, version 1, grid flag matching the size (bit0
    not required), CRC over [0x40, EOF). Returns dict(title, style, n, ycc[(n,n,n,3)], flags)."""
    if len(data) not in (SIZE[17], SIZE[33]):
        raise S5LError('size %d is neither 22660 (17^3) nor 146756 (33^3)' % len(data))
    magic, ver, flags, crc = struct.unpack_from('<4I', data, 0)
    if magic != MAGIC:
        raise S5LError('not an S5L1 file (magic 0x%08x)' % magic)
    if ver != VERSION:
        raise S5LError('S5L version %d is not 1' % ver)
    n = 17 if len(data) == SIZE[17] else 33
    if not (flags & (F_17 if n == 17 else F_33)):
        raise S5LError('grid flag does not match the %d^3 size' % n)
    if zlib.crc32(data[HDR:]) & 0xFFFFFFFF != crc:
        raise S5LError('CRC mismatch (damaged file)')
    t = bytearray(data[0x10:0x28]); t[23] = 0
    title = bytes(t).split(b'\0', 1)[0].decode('utf-8', 'replace')
    style = data[0x3F] if data[0x3F] < len(STYLE_TAGS) else 0
    w = np.frombuffer(data, '<u4', n ** 3, HDR + LV_SIZE).reshape(n, n, n)
    ycc = np.stack([w & 0xFF, (w >> 8) & 0xFF, (w >> 16) & 0xFF], axis=-1).astype(np.uint8)
    return dict(title=title, style=style, n=n, ycc=ycc, flags=flags)


def to9(ycc, n):
    """The GX9 9^3 table built from an S5L table: our node j = source index 2j (17) / 4j (33), 6-bit =
    min(63, (v+2)>>2), re-ordered from [cr][cb][y] to ours [iy][icb][icr] -> (9,9,9,3) uint8 {Y,Cb,Cr}. This is the
    exact integer rule the camera uses (CUSTLUTS-SPEC section 3 / 8)."""
    s = 2 if n == 17 else 4
    sub = ycc[::s, ::s, ::s].astype(np.int32)              # [cr][cb][y] at our nodes
    v6 = np.minimum(63, (sub + 2) >> 2)
    return np.transpose(v6, (2, 1, 0, 3)).astype(np.uint8)  # -> [y][cb][cr]


# A TITLE that names the TOOL, not the look (owner HW 2026-12-16: a LUMIX Lab export "Teal Flat-S.cube" carries
# TITLE "Generated by Resolve" and showed as GENERATED BY RESOLVE on the camera). Such a stamp is treated as no title.
_GENERIC = re.compile(r'^\s*(generated|created|exported|made|written)\s+(by|with|from|in|using)\b', re.I)


def is_generic_title(t):
    return not t or not t.strip() or bool(_GENERIC.match(t))


def display_title(meta_title, path):
    """The look's name: the file's TITLE unless it is a tool stamp, else the source file name (no extension)."""
    if not is_generic_title(meta_title):
        return meta_title.strip()
    return os.path.splitext(os.path.basename(path))[0]


def retitle_cube(raw, title):
    """The .cube bytes with its TITLE line set to title (replaced in place, or inserted first). Every other byte kept."""
    t = title.replace('"', "'")
    lines = raw.split(b'\n')
    for i, ln in enumerate(lines[:4096]):
        s = ln.lstrip(b'\xef\xbb\xbf').strip()
        if s[:5].upper() == b'TITLE':
            eol = b'\r' if ln.endswith(b'\r') else b''
            lines[i] = ('TITLE "%s"' % t).encode('utf-8') + eol
            return b'\n'.join(lines)
        if s and s[:1] not in b'#' and s[:1] not in b'TLD':
            break
    eol = b'\r\n' if b'\r\n' in raw[:4096] else b'\n'
    return ('TITLE "%s"' % t).encode('utf-8') + eol + raw


def bake_bytes(cube_path, n=17, clip=False, style='auto', title=None):
    meta = cube_meta(cube_path)
    if meta['one_d']:
        raise S5LError('%s: 1D / shaper LUTs are not supported' % cube_path)
    cube, dmin, dmax = read_cube(cube_path)
    if style == 'auto':
        st = meta['style']
    else:
        st = style_code(style)
    name = title or display_title(meta['title'], cube_path)
    return pack(build_ycc_table(cube, dmin, dmax, n, clip), build_lv_block(cube, dmin, dmax, clip), name, st, n)


def check_cub(path):
    """The rules the camera applies to a .CUB (names pass + apply): 3D, LUT_3D_SIZE 2..33, <= 2 MiB, parses."""
    meta = cube_meta(path)
    if meta['size'] > CUB_MAX_BYTES:
        raise S5LError('%s: %d bytes is over the 2 MiB camera limit' % (path, meta['size']))
    if meta['one_d']:
        raise S5LError('%s: 1D LUTs are not supported' % path)
    if meta['n'] is None:
        raise S5LError('%s: no LUT_3D_SIZE line' % path)
    if not 2 <= meta['n'] <= CUB_MAX_N:
        raise S5LError('%s: %d-point LUT - use 33 points or bake it to S5L' % (path, meta['n']))
    read_cube(path)                                         # full parse: right number of lines, numbers
    return meta


# ---------------------------------------------------------------- CLI ----------------------------------------------
# The 8.3 OUTPUT NAME (owner 2026-12-16: the camera lists A:\CUSTLUTS and takes any 8.3 name; long names are skipped).
# SHARED CONTRACT with the web converter (novax9-site convert.js) - change both together:
#   accents dropped (NFKD, non-ASCII removed), A-Z / 0-9 only, upper case, at most 8 characters, "LUT" when nothing is
#   left, a DOS device name (CON PRN AUX NUL COM1-9 LPT1-9) gets an "X", a collision in the same batch becomes the first
#   6 characters + 01..99. The FULL name goes into the TITLE (the camera shows the TITLE first).
import unicodedata
_RESERVED = {'CON', 'PRN', 'AUX', 'NUL'} | {'COM%d' % i for i in range(1, 10)} | {'LPT%d' % i for i in range(1, 10)}


def name83(full, used):
    base = unicodedata.normalize('NFKD', full or '').encode('ascii', 'ignore').decode('ascii').upper()
    base = ''.join(c for c in base if 'A' <= c <= 'Z' or '0' <= c <= '9') or 'LUT'
    stem = base[:8]
    if stem in _RESERVED:
        stem = (stem + 'X')[:8]
    k = 1
    while stem in used:
        if k > 99:
            raise S5LError('more than 99 names start with %s' % base[:6])
        stem = base[:6] + '%02d' % k
        k += 1
    used.add(stem)
    return stem


def _update_map(out_dir, rows):
    path = os.path.join(out_dir, 'MAP.TXT')
    old = {}
    if os.path.exists(path):
        for line in open(path, errors='replace'):
            if '\t' in line and not line.startswith('#'):
                k, v = line.rstrip('\n').split('\t', 1)
                old[k] = v
    old.update(rows)
    with open(path, 'w') as f:
        f.write('# NOVAX9 CUSTLUTS map: card file <TAB> source / title (written by s5l.py; the camera does not read it)\n')
        for k in sorted(old):
            f.write('%s\t%s\n' % (k, old[k]))


def main(argv=None):
    ap = argparse.ArgumentParser(description='NOVAX9 custom LUTs: S5L1 baker / .CUB checker / inspector')
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('bake'); b.add_argument('inputs', nargs='+'); b.add_argument('--out', required=True)
    b.add_argument('--start', type=int, default=None); b.add_argument('--size', type=int, choices=(17, 33), default=17)
    b.add_argument('--slots', action='store_true', help='old fixed names 001..016.S5L (default: 8.3 names from the title)')
    b.add_argument('--clip', action='store_true'); b.add_argument('--style', default='auto')
    c = sub.add_parser('cub'); c.add_argument('inputs', nargs='+'); c.add_argument('--out', required=True)
    c.add_argument('--start', type=int, default=None)
    c.add_argument('--slots', action='store_true', help='old fixed names C01..C16.CUB (default: 8.3 names from the title)')
    i = sub.add_parser('info'); i.add_argument('file')
    t = sub.add_parser('to9'); t.add_argument('file'); t.add_argument('-o')
    a = ap.parse_args(argv)
    try:
        slots = getattr(a, 'slots', False) or getattr(a, 'start', None) is not None
        if a.cmd in ('bake', 'cub') and a.start is None:
            a.start = 1
        used = set()
        if a.cmd == 'bake':
            if slots and (a.start < 1 or a.start + len(a.inputs) - 1 > S5L_SLOTS):
                raise S5LError('slots %d..%d do not fit 001..%03d' % (a.start, a.start + len(a.inputs) - 1, S5L_SLOTS))
            if not slots and len(a.inputs) > S5L_SLOTS:
                raise S5LError('%d files: the camera loads at most %d .S5L' % (len(a.inputs), S5L_SLOTS))
            os.makedirs(a.out, exist_ok=True)
            rows = {}
            for k, src in enumerate(a.inputs):
                if slots:
                    name = '%03d.S5L' % (a.start + k)
                else:
                    name = name83(display_title(cube_meta(src)['title'], src), used) + '.S5L'
                data = bake_bytes(src, a.size, a.clip, a.style)
                tmp = os.path.join(a.out, name + '.tmp')
                open(tmp, 'wb').write(data); os.replace(tmp, os.path.join(a.out, name))
                p = parse(data)
                rows[name] = '%s\t%s' % (os.path.basename(src), p['title'])
                print('%s  <- %s  "%s"  %d^3  style %s  %s' % (name, os.path.basename(src), p['title'], p['n'],
                                                             STYLE_TAGS[p['style']] or 'any', 'clip' if a.clip else 'delta'))
            _update_map(a.out, rows)
        elif a.cmd == 'cub':
            if slots and (a.start < 1 or a.start + len(a.inputs) - 1 > CUB_SLOTS):
                raise S5LError('slots C%02d..C%02d do not fit C01..C%02d' % (a.start, a.start + len(a.inputs) - 1, CUB_SLOTS))
            if not slots and len(a.inputs) > CUB_SLOTS:
                raise S5LError('%d files: the camera loads at most %d .CUB' % (len(a.inputs), CUB_SLOTS))
            os.makedirs(a.out, exist_ok=True)
            rows = {}
            for k, src in enumerate(a.inputs):
                meta = check_cub(src)
                raw = open(src, 'rb').read()
                ttl = display_title(meta['title'], src)
                if slots:
                    name = 'C%02d.CUB' % (a.start + k)
                else:
                    name = name83(ttl, used) + '.CUB'
                if ttl != (meta['title'] or '').strip():                   # a tool stamp / no title -> the file name
                    raw = retitle_cube(raw, ttl)
                tmp = os.path.join(a.out, name + '.tmp')
                open(tmp, 'wb').write(raw); os.replace(tmp, os.path.join(a.out, name))
                rows[name] = '%s\t%s' % (os.path.basename(src), ttl)
                print('%s  <- %s  %d-point  "%s"%s' % (name, os.path.basename(src), meta['n'], ttl,
                      '  (was "%s")' % meta['title'] if meta['title'] and ttl != meta['title'].strip() else ''))
            _update_map(a.out, rows)
        elif a.cmd == 'info':
            p = parse(open(a.file, 'rb').read())
            mid = 8 if p['n'] == 17 else 16
            neutral = p['ycc'][mid, mid, :, :]
            print('file    : %s' % a.file)
            print('title   : %s' % p['title'])
            print('grid    : %d^3   flags 0x%x   CRC OK' % (p['n'], p['flags']))
            print('style   : %s' % (STYLE_TAGS[p['style']] or 'any'))
            print('neutral : Y %s' % ' '.join(str(int(v)) for v in neutral[:, 0]))
        elif a.cmd == 'to9':
            p = parse(open(a.file, 'rb').read())
            t9 = to9(p['ycc'], p['n'])
            if a.o:
                C.write_gx3(a.o, t9, p['title'])
            print('9^3 table built (%d bytes)%s' % (t9.size, (' -> ' + a.o) if a.o else ''))
    except (S5LError, OSError, SystemExit) as e:
        print('s5l: %s' % e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
