#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
"""nlut.py - read / write the NLUT pack format (the same layout as gen/mkluts.py NOVALUTS.BIN).

Layout, little-endian:
  header (8 bytes):  char magic[4] = 'NLUT'; u16 count; u16 record_size = 2212
  count records, each record_size bytes:
     +0   char name[20]     printable ASCII, NUL padded, max 19 chars + NUL
     +20  u8   group        11 = "My LUTs" (gen/mkluts.py GROUPS) for user LUTs
     +21  u8   flags        0
     +22  u8   pad[2]       0
     +24  u8   table[2187]  9x9x9x{Y,Cb,Cr}, 6 bit (0..63), index ((iy*9 + icb)*9 + icr)*3 + ch
     +2211 u8  pad          0 (record padded to 2212)
The camera reader (gx9/payload/nova_gx9.c nova_read_lut_record) reads the 8-byte header, then skips
rec*2212 + 24 bytes to reach the table, which this layout satisfies by construction.

Pure python + numpy; pack_bytes / unpack_bytes do no I/O (portable to a browser), write_pack is atomic
(temp file in the same directory + fsync + os.replace, so a crash never leaves a partial pack).
"""
import os
import struct
import tempfile
import unicodedata
import numpy as np

MAGIC = b'NLUT'
HEADER_SIZE = 8
REC_SIZE = 2212
NAME_SIZE = 20
NAME_MAX = 19
TABLE_OFF = 24
TABLE_BYTES = 9 * 9 * 9 * 3                      # 2187
MAX_RECORDS = 16
GROUP_MY_LUTS = 11
FLAGS_USER = 0


class PackError(ValueError):
    """an NLUT pack that cannot be built or read"""


def _shorten(s):
    """fit a long name into 19 chars, keeping the meaningful part: 'Ricoh GR - Kodak Chrome' -> 'Ricoh Kodak Chrome',
    'Ricoh GR - Natural Negative' -> 'Natural Negative'; otherwise cut at a word boundary"""
    if len(s) <= NAME_MAX:
        return s
    if ' - ' in s:
        head, rest = s.split(' - ', 1)
        for cand in (head.split()[0] + ' ' + rest if head.split() else rest, rest):
            if 0 < len(cand) <= NAME_MAX:
                return cand
        s = rest
    cut = s[:NAME_MAX + 1]
    if ' ' in cut and cut.rfind(' ') >= 10:
        return cut[:cut.rfind(' ')].rstrip()
    return s[:NAME_MAX].rstrip()


def sanitize_name(s, fallback='LUT'):
    """any text -> printable ASCII, single spaces, <= 19 chars (accents folded, other characters dropped)"""
    s = unicodedata.normalize('NFKD', str(s or ''))
    s = ''.join(c for c in s if 0x20 <= ord(c) < 0x7f)
    s = _shorten(' '.join(s.split()))
    return s or fallback


def unique_names(names):
    """make names unique (case-insensitive) by a ' 2', ' 3', ... suffix, staying within 19 chars"""
    out = []; seen = set()
    for n in names:
        n = sanitize_name(n); cand = n; k = 2
        while cand.lower() in seen:
            sfx = ' %d' % k
            cand = n[:NAME_MAX - len(sfx)].rstrip() + sfx; k += 1
        seen.add(cand.lower()); out.append(cand)
    return out


def check_table(t):
    t = np.asarray(t)
    if t.size != TABLE_BYTES:
        raise PackError('table must have %d values, got %d' % (TABLE_BYTES, t.size))
    if not np.all(np.isfinite(t.astype(np.float64))):
        raise PackError('table contains NaN/inf')
    return np.clip(np.rint(t.astype(np.float64)), 0, 63).astype(np.uint8).reshape(9, 9, 9, 3)


def pack_bytes(records):
    """records: list of dicts {name, table (9,9,9,3), group (default 11), flags (default 0)} -> bytes"""
    if len(records) > MAX_RECORDS:
        raise PackError('a pack holds at most %d LUTs, got %d' % (MAX_RECORDS, len(records)))
    names = unique_names([r['name'] for r in records])
    out = bytearray(MAGIC + struct.pack('<HH', len(records), REC_SIZE))
    for r, nm in zip(records, names):
        t = check_table(r['table'])
        g = int(r.get('group', GROUP_MY_LUTS)); fl = int(r.get('flags', FLAGS_USER))
        if not (0 <= g <= 255 and 0 <= fl <= 255):
            raise PackError('group/flags out of range')
        rec = nm.encode('ascii').ljust(NAME_SIZE, b'\0') + bytes([g, fl, 0, 0]) + t.reshape(-1).tobytes()
        assert len(rec) == TABLE_OFF + TABLE_BYTES
        out += rec.ljust(REC_SIZE, b'\0')
    assert len(out) == HEADER_SIZE + len(records) * REC_SIZE
    return bytes(out)


def unpack_bytes(data):
    """bytes -> list of dicts {name, group, flags, table}; strict validation"""
    if len(data) < HEADER_SIZE or data[:4] != MAGIC:
        raise PackError('not an NLUT pack (bad magic)')
    n, rs = struct.unpack_from('<HH', data, 4)
    if rs != REC_SIZE:
        raise PackError('unexpected record size %d (expected %d)' % (rs, REC_SIZE))
    if len(data) != HEADER_SIZE + n * rs:
        raise PackError('pack size %d does not match %d records' % (len(data), n))
    recs = []
    for i in range(n):
        o = HEADER_SIZE + i * rs
        name = data[o:o + NAME_SIZE].split(b'\0', 1)[0].decode('ascii', 'replace')
        t = np.frombuffer(data[o + TABLE_OFF:o + TABLE_OFF + TABLE_BYTES], np.uint8).reshape(9, 9, 9, 3).copy()
        recs.append(dict(name=name, group=data[o + 20], flags=data[o + 21], table=t))
    return recs


def read_pack(path):
    with open(path, 'rb') as f:
        data = f.read(HEADER_SIZE + 65535 * REC_SIZE + 1)
    return unpack_bytes(data)


def write_pack(path, records):
    """build the pack in memory (all checks first), then write atomically; returns the byte count"""
    data = pack_bytes(records)
    unpack_bytes(data)                                   # self-check before anything touches the disk
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.nlut-', suffix='.tmp', dir=d)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return len(data)
