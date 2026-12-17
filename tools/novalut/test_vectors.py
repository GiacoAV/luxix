#!/usr/bin/env python3
"""test_vectors.py - replay the golden vectors through s5l.py (the Python reference). Byte-exact or FAIL.

The vectors are what the in-browser converter (convert.js) is checked against: every case is a .cube input (inline,
or a file under luts/), the options, and either the SHA-256 + 8.3 name of the expected output or the fact that the
camera refuses the file. This script proves the Python tool still produces exactly those bytes; test_convert.mjs
proves the same for the JavaScript. Needs numpy and cube2gx3.py beside s5l.py (see s5l.py).

  python3 test_vectors.py [vectors.json | vectors.json.gz]
"""
import base64
import gzip
import hashlib
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s5l as S                                            # noqa: E402


def load(path):
    raw = open(path, 'rb').read()
    return json.loads(gzip.decompress(raw) if path.endswith('.gz') else raw)


def find_file(rel):
    d = HERE
    while True:
        p = os.path.join(d, rel)
        if os.path.exists(p):
            return p
        up = os.path.dirname(d)
        if up == d:
            raise FileNotFoundError(rel)
        d = up


def run(c, tmpdir):
    data = open(find_file(c['path']), 'rb').read() if c.get('path') else base64.b64decode(c['b64'])
    tmp = os.path.join(tempfile.mkdtemp(dir=tmpdir), c['file'])
    open(tmp, 'wb').write(data)
    used = set()
    if c['format'] == 'cub':
        meta = S.check_cub(tmp)
        ttl = S.display_title(meta['title'], tmp)
        out = data if ttl == (meta['title'] or '').strip() else S.retitle_cube(data, ttl)
        return out, S.name83(ttl, used) + '.CUB'
    out = S.bake_bytes(tmp, c['size'], c['clip'])
    return out, S.name83(S.display_title(S.cube_meta(tmp)['title'], tmp), used) + '.S5L'


def main():
    cands = sys.argv[1:] or [os.path.join(HERE, 'vectors.json.gz'), os.path.join(HERE, 'web', 'vectors.json')]
    path = next(p for p in cands if os.path.exists(p))
    cases = load(path)['cases']
    bad = refused = 0
    with tempfile.TemporaryDirectory() as tmpdir:
        for c in cases:
            try:
                out, name = run(c, tmpdir)
            except (S.S5LError, SystemExit, ValueError) as e:
                if 'expect_refuse' in c:
                    refused += 1
                else:
                    bad += 1; print('FAIL (refused, reference accepted)', c['name'], '-', str(e)[:100])
                continue
            if 'expect_refuse' in c:
                bad += 1; print('FAIL (accepted, reference refused)', c['name'], '-', c['expect_refuse'])
            elif hashlib.sha256(out).hexdigest() != c['expect_sha'] or name != c['expect_name']:
                bad += 1; print('FAIL', c['name'], 'name %s vs %s, len %d vs %d' % (name, c['expect_name'], len(out), c['expect_len']))
    print('%d/%d vectors agree (byte-identical outputs, %d refusals)' % (len(cases) - bad, len(cases), refused))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
