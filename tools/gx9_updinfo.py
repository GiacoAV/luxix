#!/usr/bin/env python3
"""Inspect a Panasonic UPD firmware package (read-only).

Parses the UPD directory and lists every component with its file offset, size,
load destination, encryption flag and CBC IV. Works on any `UPD\\0` image
(GX80 MC262, GX9 MC282, ...). It does NOT decrypt: the component bytes stay
encrypted, and decryption needs the Panasonic content key, which is not included.

Part of the NOVAX9 open tooling - a small, read-only helper that pokes at the
firmware container only. Verify anything surprising against your own copy.

Usage:
    python3 -I gx9_updinfo.py /abs/path/to/GX9__V15.bin
"""
import sys, struct, zlib

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    data = open(sys.argv[1], "rb").read()
    if data[:4] != b"UPD\0":
        sys.exit("not a UPD image (magic != 'UPD\\0')")

    model = data[12:28].split(b"\0")[0].decode("ascii", "replace")
    hdr_len, fmt_rev = struct.unpack_from("<II", data, 4)
    body_len = struct.unpack_from("<I", data, 0x3C)[0]
    outer_crc = struct.unpack_from("<I", data, 0x40)[0]
    ver = struct.unpack_from("<H", data, 0x1c)[0]
    count = struct.unpack_from("<I", data, 0x2E8)[0]

    crc_ok = outer_crc == (zlib.crc32(data[512:]) & 0xFFFFFFFF)
    vendor_ok = data[0x200:0x20C] == b"panasonic\x00\x00\x00"
    print(f"file              : {sys.argv[1]}")
    print(f"size              : {len(data)}")
    print(f"model code        : {model!r}")
    print(f"header len / rev  : {hdr_len} / {fmt_rev}")
    print(f"header version@1c : 0x{ver:04x}")
    print(f"body len @0x3c    : {body_len}  (match={body_len == len(data)-512})")
    print(f"outer CRC32 @0x40 : 0x{outer_crc:08x}  (match={crc_ok})")
    print(f"header repeat ok  : {data[:0x40] == data[0x2A0:0x2E0]}")
    print(f"vendor marker ok  : {vendor_ok}")
    print(f"components        : {count}")
    print()
    print(f"{'#':>2} {'name':<12} {'file_off':>10} {'size':>10} {'dest':>12} {'flags':>5}  iv / plaintext-sha256(16)")
    print("-" * 104)
    for i in range(count):
        at = 0x2EC + i * 0x5C
        name, rel, size, dest, flags, sha, iv, _ = struct.unpack_from("<12s4I32s16s16s", data, at)
        nm = name.split(b"\0")[0].decode("ascii", "replace")
        start = rel + 512
        tag = iv.hex() if flags == 3 else ("plaintext" if flags == 2 else f"flags={flags}")
        print(f"{i:>2} {nm:<12} {start:>10} {size:>10} 0x{dest:08x} {flags:>5}  {tag}  sha={sha.hex()[:16]}")

if __name__ == "__main__":
    main()
