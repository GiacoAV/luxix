#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
"""test_cube_push.py - the GX9 .CUB path (src/cube.c PUSH parser: cube_begin / cube_feed / cube_end) builds exactly the
table of cube_convert (the proven parser, also checked against cube2gx3.py elsewhere), for any chunking, and fails
closed. Run as `python3 -I tools/novalut/test_cube_push.py`. PASS/FAIL per test, nonzero exit on failure.

Bug classes (from the NOVAX9 import research): reads of odd sizes (FuchaZ 68 B reads), the last
line without a newline / EOF losing the last chunk (GX80 cube.c b25), N above the Panasonic 33 limit, 1D LUTs, short
files, a BOM before the first keyword, the LUMIX Lab "#LUMIXPHOTOSTYLE" tag."""
import os
import sys
import glob
import struct
import shutil
import subprocess
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))   # the public repo root (tools/novalut/..)
SRC = os.path.join(REPO, 'code', 'colour', 'src')     # the same C the GX9 payload links
sys.path.insert(0, HERE)
import s5l as S                                            # noqa: E402

CUBES = sorted(glob.glob(os.path.join(REPO, 'luts', 'zctorbuildsthing', '*', '*.cube')))
TMP = tempfile.mkdtemp(prefix='cubepush-')
RESULTS = []

DRIVER = r'''
#include <stdio.h>
#include <stdlib.h>
#include "cube.h"
static FILE *f; static const char *fn;
int p_fopen(const char *p) { (void)p; f = fopen(fn, "rb"); return f ? 0 : -1; }
int p_fread(void *d, u32 n) { return (int)fread(d, 1, n, f); }
int p_fsize(void) { long c = ftell(f); fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, c, SEEK_SET); return (int)n; }
void p_fclose(void) { fclose(f); }
int p_fseek(u32 off) { return fseek(f, (long)off, SEEK_SET) ? -1 : 0; }
int fs_get_volume(int d, void **v) { (void)d; (void)v; return -1; }          /* cube_list host stubs (unused) */
int fs_find(void *v, void *s, int *h, void *a, int *fo, unsigned l, int *h2) { return -1; }
int fs_find_close(int a, int b) { return 0; }
static unsigned w[0x4000]; static unsigned char t[2187], buf[1 << 20];
/* argv: file flags mode(0 convert / N push chunk) nmax */
int main(int argc, char **argv) {
    fn = argv[1]; int flags = atoi(argv[2]), chunk = atoi(argv[3]), nmax = atoi(argv[4]), rc, style = 0;
    for (int i = 0; i < 2187; i++) t[i] = 0xee;
    if (!chunk) rc = cube_convert("x", t, flags, w, sizeof w, 0);
    else {
        cube_ps ps; char title[32]; FILE *g = fopen(fn, "rb"); size_t n;
        rc = cube_begin(&ps, t, flags, w, sizeof w, title, nmax);
        while (!rc && (n = fread(buf, 1, (size_t)chunk, g)) > 0) rc = cube_feed(&ps, buf, (u32)n);
        fclose(g); if (!rc) rc = cube_end(&ps); style = ps.style;
    }
    fwrite(&rc, 4, 1, stdout); fwrite(&style, 4, 1, stdout); fwrite(t, 1, 2187, stdout); return 0;
}
'''


def build():
    c = os.path.join(TMP, 'drv.c')
    open(c, 'w').write(DRIVER)
    exe = os.path.join(TMP, 'drv')
    subprocess.run(['cc', '-O2', '-w', '-DCUBE_HOST', '-DCUBE_PUSH', '-I', SRC, c, os.path.join(SRC, 'cube.c'), '-o', exe], check=True)
    return exe


EXE = build()                                              # tests run at definition (@test)


def run(path, flags=0, chunk=0, nmax=33):
    out = subprocess.run([EXE, path, str(flags), str(chunk), str(nmax)], capture_output=True, check=True).stdout
    rc, style = struct.unpack('<ii', out[:8])
    return rc, style, out[8:]


def test(fn):
    try:
        fn()
        RESULTS.append((fn.__name__, True)); print('PASS', fn.__name__)
    except Exception as e:                                  # noqa: BLE001
        RESULTS.append((fn.__name__, False)); print('FAIL', fn.__name__, '-', e); traceback.print_exc()
    return fn


def write(name, text):
    p = os.path.join(TMP, name)
    open(p, 'wb').write(text if isinstance(text, bytes) else text.encode())
    return p


def identity(n, title='ID', head='', tail='\n'):
    lines = [head + 'TITLE "%s"' % title, 'LUT_3D_SIZE %d' % n]
    for b in range(n):
        for g in range(n):
            for r in range(n):
                lines.append('%.6f %.6f %.6f' % (r / (n - 1), g / (n - 1), b / (n - 1)))
    return '\n'.join(lines) + tail


@test
def push_equals_convert_for_every_chunking():
    files = CUBES + [write('id17.cube', identity(17)), write('id33.cube', identity(33)), write('id2.cube', identity(2))]
    for p in files:
        for flags in (0, 1, 2):                             # delta, clip, V-Log lift
            rc0, _, ref = run(p, flags)
            assert rc0 == 0, '%s convert rc %d' % (p, rc0)
            for chunk in (1, 7, 68, 2048, 49152, 1 << 20):
                rc, _, tab = run(p, flags, chunk)
                assert rc == 0 and tab == ref, '%s flags %d chunk %d rc %d' % (os.path.basename(p), flags, chunk, rc)


@test
def push_fails_closed():
    cases = {
        'N 65 above the GX9 cap': (identity(65), -4),
        '1D LUT': ('LUT_1D_SIZE 16\n' + '0 0 0\n' * 16, -5),
        'data before the size': ('0 0 0\nLUT_3D_SIZE 2\n', -3),
        'short by one line': (identity(17).rsplit('\n', 2)[0] + '\n', -6),
        'one line too many': (identity(17) + '0 0 0\n', -6),
        'empty': ('', -3),
        'bad domain': ('DOMAIN_MIN 1 1 1\nDOMAIN_MAX 0 0 0\n' + identity(2), -8),
    }
    for name, (text, code) in cases.items():
        rc, _, _ = run(write('bad.cube', text), 0, 2048)
        assert rc == code, '%s: rc %d (want %d)' % (name, rc, code)


@test
def last_line_without_newline_and_bom_are_read():
    ref = run(write('a.cube', identity(17)), 0)[2]
    rc, _, tab = run(write('b.cube', identity(17, tail='')), 0, 4096)
    assert rc == 0 and tab == ref, 'no final newline rc %d' % rc
    rc, _, tab = run(write('c.cube', b'\xef\xbb\xbf' + identity(17).encode()), 0, 4096)
    assert rc == 0 and tab == ref, 'BOM rc %d' % rc
    rc, _, tab = run(write('d.cube', identity(17).replace('\n', '\r\n')), 0, 4096)
    assert rc == 0 and tab == ref, 'CRLF rc %d' % rc


@test
def lumix_photo_style_tag_matches_the_host_tool():
    for tag in ('VLOG', 'V-Log', 'STANDARD', 'nat', 'PORT', 'LIKE709', '2100HLG', 'BOGUS', ''):
        p = write('s.cube', '#LUMIXPHOTOSTYLE %s\n' % tag + identity(5))
        rc, style, _ = run(p, 0, 333)
        want = S.cube_meta(p)['style']
        assert rc == 0 and style == want, '%r: camera %d, s5l.py %d' % (tag, style, want)


shutil.rmtree(TMP, ignore_errors=True)
bad = [r for r in RESULTS if not r[1]]
print('%d/%d passed' % (len(RESULTS) - len(bad), len(RESULTS)))
sys.exit(1 if bad else 0)
