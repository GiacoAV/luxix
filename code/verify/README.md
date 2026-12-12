# Flash-safety verifier (`code/verify/`)

A small, **key-free** tool to check that a NOVAX9 firmware image (`GX9__V15.bin`) for the Panasonic LUMIX **GX9 /
GX7 Mark III (model MC282)** only changes the partitions it is supposed to, and leaves every safety-critical
partition **byte-identical to Panasonic stock**. A wrong byte in a bootloader, the EEPROM factory calibration, the
storage layout, or a persistent database can brick a camera with no recovery - this tool refuses any image that
touches one.

## Why it needs no content key

Firmware partitions are encrypted, but the same key + IV + plaintext always produce the **same ciphertext**. So an
unchanged partition hashes identically **without ever decrypting it**. This verifier ships with
[`stock_partitions.json`](stock_partitions.json) - the SHA-256 of each partition's **encrypted** bytes in the
Panasonic stock fw 1.5 image (just hashes of Panasonic's own blobs). The NOVAX9 content key is private and is never
used or needed here.

## Usage

```
python3 verify_flash_safety.py GX9__V15.bin
```

- **OK** means only the allowed partitions (`program`, `eep_fix`) differ from stock, and every other ("locked")
  partition is byte-identical. That is what a legitimate, minimal NOVAX9 build looks like.
- **REJECT** means a locked partition changed, a partition is missing, a size is wrong, or something other than the
  allowed list differs - do not flash it.

Other modes:

```
python3 verify_flash_safety.py --ref other.json image.bin     # verify against a specific reference table
python3 verify_flash_safety.py --emit-reference STOCK.bin      # regenerate stock_partitions.json from Panasonic stock
```

The `--emit-reference` mode lets anyone with the Panasonic stock fw 1.5 regenerate the reference table and confirm
the published hashes independently - the check is fully auditable.

## What is a "locked" partition

Everything except `program` and `eep_fix`: the bootloaders (`loader1`..`loader3`), the post-boot stages, the EEPROM
calibration (`eep_*`, including `eep_adj` - your body's unique factory calibration), the storage layout, and the
persistent databases (`ninsho_db`, `koutei_kao`, `fileinfo`, `history`, ...). NOVAX9 never changes any of these, and
this verifier makes that checkable by anyone, with no key and no camera.

> A note on calibration: a per-camera build that back-fills your own `eep_adj` is a different, local case and will
> correctly show `eep_adj` as changed. The reference here is for the **distributed** release image, which uses the
> generic stock calibration and so leaves `eep_adj` byte-identical to stock.

GX9 (MC282) only. NOVAX9 is an unofficial community project, not affiliated with or endorsed by Panasonic, with no
warranty.
