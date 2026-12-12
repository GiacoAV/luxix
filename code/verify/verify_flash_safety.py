#!/usr/bin/env python3
"""Key-free flash-safety verifier for NOVAX9 (Panasonic LUMIX GX9 / GX7 Mark III, model MC282).

Checks that a firmware image (`GX9__V15.bin`) changes ONLY the partitions NOVAX9 is allowed to change, and that
every safety-critical ("locked") partition - the bootloaders, the EEPROM factory calibration, the storage layout,
the persistent databases - is **byte-identical to Panasonic stock**. A wrong byte in one of those can brick a body
with no recovery, so this tool refuses any image that touches one.

It works at the ENCRYPTED level: the same key + IV + plaintext always produce the same ciphertext, so an unchanged
partition hashes identically **without ever decrypting it**. The NOVAX9 content key is private and is NOT used or
needed here - this verifier ships with a table of the stock partitions' ciphertext SHA-256 hashes, which are just
hashes of Panasonic's own encrypted blobs.

Standard library only (hashlib, struct, json) - no install, no key, no camera.

usage:
  python3 verify_flash_safety.py GX9__V15.bin                 # verify against the bundled stock_partitions.json
  python3 verify_flash_safety.py --ref other.json image.bin   # verify against a specific reference table
  python3 verify_flash_safety.py --emit-reference STOCK.bin   # regenerate the reference from Panasonic stock fw 1.5

Exit code 0 = OK (safe, minimal diff); non-zero = REJECT.
"""
import sys, os, json, struct, hashlib

MODEL = b"MC282"
ALLOWED_DIFF = ["program", "eep_fix"]   # the only partitions a legitimate NOVAX9 build changes


def parse(path):
    d = open(path, "rb").read()
    if d[:4] != b"UPD\0" or d[12:12 + len(MODEL)] != MODEL:
        sys.exit(f"{path}: not an MC282 UPD image")
    count = struct.unpack_from("<I", d, 0x2E8)[0]
    parts = []
    for i in range(count):
        at = 0x2EC + i * 0x5C
        name, rel, size, _dest, _flags = struct.unpack_from("<12s4I", d, at)
        name = name.split(b"\0")[0].decode("ascii", "replace")
        cipher = d[rel + 512: rel + 512 + size]              # the partition's ENCRYPTED bytes (not decrypted)
        parts.append(dict(name=name, size=size, sha256=hashlib.sha256(cipher).hexdigest()))
    return count, parts


def emit_reference(stock, out_json):
    count, parts = parse(stock)
    for p in parts:
        p["locked"] = p["name"] not in ALLOWED_DIFF
    ref = dict(
        model="MC282",
        note="SHA-256 of each partition's ENCRYPTED bytes in the Panasonic stock GX9__V15 firmware (fw 1.5). "
             "No content key is used or needed. 'locked' partitions must never change in a NOVAX9 build.",
        allowed_diff=ALLOWED_DIFF, count=count, partitions=parts)
    with open(out_json, "w") as f:
        json.dump(ref, f, indent=2)
        f.write("\n")
    print(f"wrote {out_json}: {count} partitions ({sum(p['locked'] for p in parts)} locked)")
    return 0


def verify(image, ref_json):
    with open(ref_json) as f:
        ref = json.load(f)
    refp = {p["name"]: p for p in ref["partitions"]}
    allowed = set(ref.get("allowed_diff", ALLOWED_DIFF))
    count, parts = parse(image)
    viol = []
    if count != ref["count"]:
        viol.append(f"partition count {count} != stock {ref['count']}")
    seen, changed = set(), []
    for p in parts:
        seen.add(p["name"])
        r = refp.get(p["name"])
        if r is None:
            viol.append(f"{p['name']}: not a stock partition (unexpected)")
            continue
        if p["size"] != r["size"]:
            viol.append(f"{p['name']}: size {p['size']:#x} != stock {r['size']:#x}")
        if p["sha256"] != r["sha256"]:
            changed.append(p["name"])
            if p["name"] not in allowed:
                viol.append(f"{p['name']}: LOCKED partition changed vs stock (must be byte-identical)")
    for n in sorted(set(refp) - seen):
        viol.append(f"{n}: stock partition missing from the image")
    print(f"image: {image}")
    print(f"changed vs stock: {sorted(changed) or ['none']}   allowed: {sorted(allowed)}")
    if viol:
        print("RESULT: REJECT - this is NOT a minimal, safe NOVAX9 build:")
        for v in viol:
            print("  -", v)
        return 1
    print("RESULT: OK - only the allowed partitions differ; every locked partition is byte-identical to stock.")
    return 0


def main():
    a = sys.argv[1:]
    here = os.path.dirname(os.path.abspath(__file__))
    ref = os.path.join(here, "stock_partitions.json")
    if a[:1] == ["--emit-reference"]:
        return emit_reference(a[1], ref)
    if a[:1] == ["--ref"]:
        ref, a = a[1], a[2:]
    if not a:
        sys.exit(__doc__)
    return verify(a[0], ref)


if __name__ == "__main__":
    sys.exit(main() or 0)
