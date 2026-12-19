#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
"""test_s5l.py - run as `python3 -I tools/novalut/test_s5l.py`. PASS/FAIL per test, nonzero exit on failure.

Optional: LUMINOL_BAKE=/path/to/bake_s5l.py also checks --clip output is byte-identical to Luminol's baker."""
import os
import sys
import glob
import shutil
import struct
import subprocess
import tempfile
import traceback
import contextlib
import io

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))   # the public repo root (tools/novalut/..)
sys.path.insert(0, HERE)
import s5l as S                                            # noqa: E402
import numpy as np                                         # noqa: E402

C = S.C
CUBES = sorted(glob.glob(os.path.join(REPO, 'luts', 'zctorbuildsthing', '*', '*.cube')))
TMP = tempfile.mkdtemp(prefix='s5l-test-')
RESULTS = []


def test(fn):
    try:
        fn()
        RESULTS.append((fn.__name__, True, ''))
        print('PASS', fn.__name__)
    except Exception as e:                                  # noqa: BLE001
        RESULTS.append((fn.__name__, False, str(e)))
        print('FAIL', fn.__name__, '-', e)
        traceback.print_exc()
    return fn


def _identity_cube(path, n=17, title='ID', extra=''):
    k = np.arange(n) / (n - 1.0)
    with open(path, 'w') as f:
        f.write('TITLE "%s"\n%sLUT_3D_SIZE %d\n' % (title, extra, n))
        for b in k:
            for g in k:
                for r in k:
                    f.write('%.6f %.6f %.6f\n' % (r, g, b))
    return path


@test
def round_trip_17_and_33():
    for n in (17, 33):
        rng = np.random.default_rng(n)
        ycc = rng.integers(0, 256, (n, n, n, 3), dtype=np.uint8)
        data = S.pack(ycc, b'\0' * S.LV_SIZE, 'Röll 400 Ünïcode title too long', 3, n)
        assert len(data) == S.SIZE[n]
        p = S.parse(data)
        assert p['n'] == n and p['style'] == 3 and np.array_equal(p['ycc'], ycc)
        assert len(p['title'].encode('utf-8')) <= 23


@test
def fail_closed_on_every_header_fault():
    data = bytearray(S.pack(np.zeros((17, 17, 17, 3), np.uint8), b'\0' * S.LV_SIZE, 'X', 0, 17))
    bad = {
        'short': bytes(data[:-1]), 'long': bytes(data) + b'\0',
        'magic': bytes(b'S5L2' + data[4:]),
        'version': bytes(data[:4] + struct.pack('<I', 2) + data[8:]),
        'flag': bytes(data[:8] + struct.pack('<I', S.F_LV | S.F_33) + data[12:]),
        'crc': bytes(data[:-1] + bytes([data[-1] ^ 1])),
    }
    for k, v in bad.items():
        try:
            S.parse(v)
        except S.S5LError:
            continue
        raise AssertionError('accepted a bad file: %s' % k)
    t = bytearray(data); t[0x10:0x28] = b'A' * 24                   # no NUL in the title: byte 0x27 forced NUL
    assert len(S.parse(bytes(t))['title']) == 23
    assert S.parse(bytes(data[:8] + struct.pack('<I', S.F_17) + data[12:]))['n'] == 17   # bit0 not required


@test
def even_node_round_trip_is_bit_exact():
    """A 9^3 table q placed on the even nodes as 8-bit 4q comes back as exactly q (the camera rule (v+2)>>2)."""
    rng = np.random.default_rng(1)
    q = rng.integers(0, 64, (9, 9, 9, 3), dtype=np.int32)          # [y][cb][cr]
    for n, s in ((17, 2), (33, 4)):
        ycc = rng.integers(0, 256, (n, n, n, 3), dtype=np.uint8)    # odd nodes = noise
        ycc[::s, ::s, ::s] = np.transpose(np.minimum(4 * q, 255), (2, 1, 0, 3))
        assert np.array_equal(S.to9(ycc, n), q.astype(np.uint8)), n


@test
def identity_cube_gives_identity_9cube():
    p = S.parse(S.bake_bytes(_identity_cube(os.path.join(TMP, 'id.cube')), 17))
    t9 = S.to9(p['ycc'], 17).astype(int)
    ident = C.identity_table().astype(int) if hasattr(C, 'identity_table') else None
    if ident is not None:
        assert np.abs(t9 - ident.reshape(t9.shape)).max() <= 1


@test
def delta_s5l_matches_the_cube_path_within_1_code():
    """S5L (delta, 17 and 33) through the camera reduction vs cube2gx3.build_table (= what the camera's .CUB path
    builds): at most 1 six-bit code apart, every sample cube."""
    assert CUBES, 'no sample cubes'
    for cp in CUBES:
        cube, dmin, dmax = C.read_cube(cp)
        ref = C.build_table(cube, dmin, dmax).astype(int)
        for n in (17, 33):
            t9 = S.to9(S.parse(S.bake_bytes(cp, n))['ycc'], n).astype(int)
            d = np.abs(t9 - ref).max()
            assert d <= 1, '%s %d: max diff %d' % (os.path.basename(cp), n, d)


@test
def style_and_title_from_the_cube():
    cp = _identity_cube(os.path.join(TMP, 'st.cube'), title='Warm Day', extra='#LUMIXPHOTOSTYLE NATURAL\n')
    p = S.parse(S.bake_bytes(cp, 17))
    assert p['title'] == 'Warm Day' and S.STYLE_TAGS[p['style']] == 'NAT'
    assert S.parse(S.bake_bytes(cp, 17, style='vlog'))['style'] == 1


@test
def cub_check_follows_the_camera_rules():
    ok = _identity_cube(os.path.join(TMP, 'ok33.cube'), 33)
    assert S.check_cub(ok)['n'] == 33
    for name, body in (('n65', None), ('one_d', 'LUT_1D_SIZE 4\n'), ('short', None)):
        p = os.path.join(TMP, name + '.cube')
        if name == 'n65':
            open(p, 'w').write('LUT_3D_SIZE 65\n0 0 0\n')
        elif name == 'one_d':
            open(p, 'w').write(body + '0 0 0\n0.3 0.3 0.3\n0.6 0.6 0.6\n1 1 1\n')
        else:
            open(p, 'w').write('LUT_3D_SIZE 17\n0 0 0\n')
        try:
            S.check_cub(p)
        except (S.S5LError, SystemExit):
            continue
        raise AssertionError('accepted %s' % name)
    big = os.path.join(TMP, 'big.cube')
    open(big, 'w').write('LUT_3D_SIZE 17\n' + ' ' * (S.CUB_MAX_BYTES + 1))
    try:
        S.check_cub(big)
        raise AssertionError('accepted a > 2 MiB file')
    except S.S5LError:
        pass


@test
def cli_writes_card_names_and_map():
    out = os.path.join(TMP, 'CUSTLUTS')
    src = _identity_cube(os.path.join(TMP, 'a.cube'))
    with contextlib.redirect_stdout(io.StringIO()):
        assert S.main(['bake', src, src, '--out', out, '--start', '15']) == 0
        assert S.main(['cub', _identity_cube(os.path.join(TMP, 'b.cube'), 33), '--out', out]) == 0
        assert S.main(['bake', src, src, '--out', out, '--start', '16']) == 1      # 017 does not exist
    names = sorted(os.listdir(out))
    assert names == ['015.S5L', '016.S5L', 'ID.CUB', 'MAP.TXT'], names    # cub default = the 8.3 name from TITLE "ID"
    assert all(n == n.upper() and len(n.split('.')[0]) <= 8 for n in names)


@test
def clip_mode_is_byte_identical_to_luminol_if_available():
    lb = os.environ.get('LUMINOL_BAKE')
    if not lb or not os.path.exists(lb):
        print('     (skipped: set LUMINOL_BAKE=/path/to/bake_s5l.py)')
        return
    for cp in CUBES[:3]:
        for n in (17, 33):
            ours = S.bake_bytes(cp, n, clip=True)
            out = os.path.join(TMP, 'lum.S5L')
            subprocess.run([sys.executable, lb, '--input', cp, '--out', out, '--size', str(n),
                            '--title', S.cube_meta(cp)['title'] or ''], check=True, capture_output=True)
            assert open(out, 'rb').read() == ours, '%s %d' % (os.path.basename(cp), n)


def _c_reader():
    """Build code/colour/src/s5l.c for the host (the SAME source the GX9 payload links) and wrap it with ctypes."""
    import ctypes
    src = os.path.join(REPO, 'code', 'colour', 'src')
    lib = os.path.join(TMP, 'libs5l.so')
    subprocess.run(['cc', '-O2', '-shared', '-fPIC', '-I', src, os.path.join(src, 's5l.c'), '-o', lib], check=True)
    L = ctypes.CDLL(lib)

    class Meta(ctypes.Structure):
        _fields_ = [('n', ctypes.c_uint32), ('crc', ctypes.c_uint32), ('style', ctypes.c_uint32),
                    ('title', ctypes.c_char * 24)]

    class Rd(ctypes.Structure):
        _fields_ = [(k, ctypes.c_uint32) for k in ('n', 'sh', 'crc_want', 'crc', 'off', 'need', 'y', 'cb', 'cr',
                                                    'acc')] + [('err', ctypes.c_int), ('dst', ctypes.c_void_p)]

    def read(data, chunk):
        """-> (rc, meta, 2187-byte table). Feeds the body in `chunk`-byte pieces, like the loader's FS reads."""
        m, r = Meta(), Rd()
        dst = ctypes.create_string_buffer(b'\xee' * 2187, 2187)
        rc = L.s5l_head(data[:64], ctypes.byref(m))
        if rc:
            return rc, m, None
        L.s5l_begin(ctypes.byref(r), ctypes.byref(m), dst)
        body = data[64:]
        for i in range(0, len(body), chunk):
            rc = L.s5l_feed(ctypes.byref(r), body[i:i + chunk], len(body[i:i + chunk]))
            if rc:
                return rc, m, None
        rc = L.s5l_end(ctypes.byref(r))
        return rc, m, (dst.raw if rc == 0 else None)
    return read


@test
def c_reader_equals_to9_and_fails_closed():
    """The camera's reader (src/s5l.c) builds exactly s5l.py to9() at 17^3 and 33^3 for any chunking, and rejects
    every damaged file (bug classes: apply before CRC, short / long file, EOF losing the last chunk)."""
    read = _c_reader()
    for cp in CUBES[:4] or [None]:
        for n in (17, 33):
            if cp is None:
                p = os.path.join(TMP, 'id.cube'); _identity_cube(p, n)
                cp = p
            data = S.bake_bytes(cp, n)
            want = S.to9(S.parse(data)['ycc'], n).tobytes()
            for chunk in (len(data), 49152, 4093, 1000):
                rc, m, tab = read(data, chunk)
                assert rc == 0 and tab == want, '%s %d chunk %d rc %d' % (os.path.basename(cp), n, chunk, rc)
            assert m.n == n and m.crc == struct.unpack_from('<I', data, 12)[0]
    data = bytearray(S.bake_bytes(CUBES[0] if CUBES else p, 17))
    faults = {
        'crc': (lambda d: d.__setitem__(5000, d[5000] ^ 1), -6),
        'magic': (lambda d: d.__setitem__(0, 0), -1),
        'version': (lambda d: d.__setitem__(4, 2), -2),
        'both grids': (lambda d: d.__setitem__(8, d[8] | 6), -3),
        'no grid': (lambda d: d.__setitem__(8, 1), -3),
        'short by 1': (lambda d: d.__delitem__(-1), -4),
        'long by 1': (lambda d: d.append(0), -5),
        'only 64 B': (lambda d: d.__delitem__(slice(64, None)), -4),
    }
    for name, (mut, code) in faults.items():
        d = bytearray(data); mut(d)
        rc, _, tab = read(bytes(d), 49152)
        assert rc == code and tab is None, '%s: rc %d (want %d)' % (name, rc, code)
    d = bytearray(data); d[0x10:0x18] = 'Ánh\x01'.encode('utf-8') + b'\0\0\0'
    _, m, _ = read(bytes(d), 49152)
    assert m.title == b'??nh?', m.title



@test
def tool_stamp_title_becomes_file_name():
    """Owner HW 2026-12-16: LUMIX Lab exports carry TITLE "Generated by Resolve"; the look is named by the file."""
    assert S.is_generic_title('Generated by Resolve') and S.is_generic_title('created with Lattice')
    assert S.is_generic_title('') and S.is_generic_title(None) and not S.is_generic_title('Teal Flat-S')
    assert not S.is_generic_title('Kodak Gold 200')
    src = os.path.join(TMP, 'Teal Flat-S.cube')
    _identity_cube(src, 2, 'Generated by Resolve', '#LUMIXPHOTOSTYLE STD\n')
    out = os.path.join(TMP, 'stamp')
    S.main(['cub', src, '--out', out, '--start', '9'])
    a, b = open(src, 'rb').read(), open(os.path.join(out, 'C09.CUB'), 'rb').read()
    assert b.split(b'\n')[0] == b'TITLE "Teal Flat-S"', b[:40]
    assert a.split(b'\n')[1:] == b.split(b'\n')[1:], 'only the TITLE line may change'
    assert S.cube_meta(os.path.join(out, 'C09.CUB'))['title'] == 'Teal Flat-S'
    S.main(['bake', src, '--out', out, '--start', '9'])
    assert S.parse(open(os.path.join(out, '009.S5L'), 'rb').read())['title'] == 'Teal Flat-S'
    keep = os.path.join(TMP, 'x.cube'); _identity_cube(keep, 2, 'Kodak Gold 200')
    S.main(['cub', keep, '--out', out, '--start', '10'])
    assert open(os.path.join(out, 'C10.CUB'), 'rb').read() == open(keep, 'rb').read(), 'a real title is copied as-is'
    nt = os.path.join(TMP, 'No Title.cube'); open(nt, 'w').write('LUT_3D_SIZE 2\n' + '0 0 0\n' * 8)
    S.main(['cub', nt, '--out', out, '--start', '8'])
    assert open(os.path.join(out, 'C08.CUB'), 'rb').read().startswith(b'TITLE "No Title"\nLUT_3D_SIZE 2')



@test
def name83_rule_and_default_names():
    """The shared 8.3 output-name contract (s5l.py name83 = novax9-site convert.js) and the default 8.3 outputs."""
    u = set()
    assert S.name83('Teal Flat-S', u) == 'TEALFLAT'
    assert S.name83('Teal Flat-S 2', u) == 'TEALFL01', 'a collision in the batch -> 6 chars + 01'
    assert S.name83('Kodak Gold 200', set()) == 'KODAKGOL'
    assert S.name83('Ánh Sáng', set()) == 'ANHSANG', 'accents dropped (NFKD)'
    assert S.name83('***', set()) == 'LUT' and S.name83('', set()) == 'LUT'
    assert S.name83('con', set()) == 'CONX' and S.name83('COM1', set()) == 'COM1X', 'DOS device names avoided'
    src = os.path.join(TMP, 'Teal Flat-S.cube')
    _identity_cube(src, 2, 'Generated by Resolve', '#LUMIXPHOTOSTYLE STD\n')
    out = os.path.join(TMP, 'n83')
    S.main(['cub', src, '--out', out])
    b = open(os.path.join(out, 'TEALFLAT.CUB'), 'rb').read()
    assert b.split(b'\n')[0] == b'TITLE "Teal Flat-S"', 'default cub: 8.3 name + the full name in TITLE'
    S.main(['bake', src, '--out', out])
    assert S.parse(open(os.path.join(out, 'TEALFLAT.S5L'), 'rb').read())['title'] == 'Teal Flat-S'
    S.main(['cub', src, '--out', out, '--slots'])
    assert os.path.exists(os.path.join(out, 'C01.CUB')), '--slots keeps the old fixed names'


shutil.rmtree(TMP, ignore_errors=True)
bad = [r for r in RESULTS if not r[1]]
print('%d/%d passed' % (len(RESULTS) - len(bad), len(RESULTS)))
sys.exit(1 if bad else 0)
