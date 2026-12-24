# LUMIX LX100 II address map, compared with the GX9

By [@GiacoAV](https://github.com/GiacoAV). Written 2026-12-24 for [discussion #10](https://github.com/hoangphi01/luxix/discussions/10).

> **LX100 II only (DC-LX100M2, firmware 1.1). Not tested on a GX9.** Nothing here is a file to install. GX9 and
> LX100 II files must never be swapped.

**What was tested, and how**

- LX100 II: one camera, firmware 1.1. The NOVA port runs on it, loaded from the card
  ([frxncyyy/nova pull request 39](https://github.com/frxncyyy/nova/pull/39)).
- "GX9 match" and the GX9 columns: the decrypted `program` and `postboot1` images of both cameras (GX9 firmware 1.5)
  were compared offline, and the code had one single match. It is a static match, not a hardware test. The same goes
  for LX100 II addresses the port does not use, such as SetGfx, the display sequencers and the screen-id.
- No dumps, no keys, no flashing procedure here.

**How to use it:** as a starting point for your own disassembly. Check the original bytes before any patch.
Addresses `0x04...` and `0x84...` are two views of the same bytes. The GX9 side is documented in
[GX9-MAPPING.md](../../docs/GX9-MAPPING.md) and [GX9-DISPLAY.md](../../docs/GX9-DISPLAY.md).

## Could NOVAX9 cross-run?

Not with the same binary, but a rebuild with its own address table looks realistic. The code is very close, all addresses move, and the memory map differs in one important way:

| | GX9 | LX100 II |
|---|---|---|
| `program` base (virtual) | `0x03e80000` | `0x03e30000` |
| `program` end = `postboot1` base | `0x047f0000` | `0x04790000` |
| `0xFF` padding at the end of `program` | `0x04757418..0x047f0000` | `0x0463dc30..0x04790000` |

So the GX9 loader address `0x047e0000` falls **inside `postboot1`** on the LX100 II, and a payload linked at `0x04758000` would only have `0x38000` bytes.
**Never run a GX9 file on an LX100 II, or the reverse.**

## 1. Firmware and loading from the card

Firmware 1.1. Three stages:

1. A small stub in `postboot1` padding (`0x84b66000`), reached from the `fs_open` service calls of `postboot2`. It checks `a:\NOVA.BIN` (magic, length, sum), copies it to `0x84b67000`, cleans the caches and calls it. With no card or a bad file, the camera starts as usual.
2. `NOVA.BIN` is only a relay: it loads `a:\NOVA2.BIN` to `0x8463e000`, checks the sum and reads it back.
3. `NOVA2.BIN` is the menu. The current builds use the same `GXLD` header as the GX9 loader, with the sum of the body in the free word at `+0x0c` and the entry at `+0x10`. The code in the NOVA pull request still has the older header.

So the hook is not the same as on the GX9. The equivalent of the GX9's `0x0407d06a` site exists at `0x04101936`, but the port does not use it. Holding DISP. at power-on keeps the menu out: the key word is already readable at the entry (tested).

## 2. Functions matched with the GX9

| Function | GX9 | LX100 II |
|---|---|---|
| LUT3D_PUSH | `0x0403e990` | `0x040234f4` |
| LUT3D_WRITER | `0x0403e87e` | `0x040233e2` |
| LUT call, live view + stills | `0x0403f31e` | `0x04023e82` |
| LUT call, playback | `0x0403f7b6` | `0x0402431a` |
| LUT signature comparator | `0x0423c628` | `0x0417c5d4` |
| LUT signature cache | `0x06359738` | `0x062d52f0` |
| SetGfx | `0x0405f850` | `0x04013d14` |
| VD event | `0x03f6f5d2` | `0x03f1b5ac` |
| LCD / EVF sequencer | `0x041d82ae` | `0x04011f52` |
| Sequencer tail | `0x041d8348` | `0x04011fec` |
| LCD display handler | `0x040613e2` | `0x0400ca4e` |
| HDMI sequencer | `0x041d834c` | `0x04011ff0` |
| Screen-id variable | `0x05ec0b4c` | `0x05e60938` |
| Screen-id getter / setter | `0x041b2eba` / `0x041b2ede` | `0x041351de` / `0x04135202` |
| Output geometry table | `0x03f1b640` | `0x03ecb640` |
| `fs_open` / `fs_read` / `fs_close` | `0x04209a2c` / `0x04209bea` / `0x04209bc0` | `0x0408c01c` / `0x0408c1da` / `0x0408c1b0` |
| `fs_write` / `fs_seek` | `0x04209c28` / `0x04209c64` | `0x0408c218` / `0x0408c254` |
| Create task / delay | `0x03fc2820` / `0x041b2f34` | `0x03f6b21c` / `0x0413c670` |
| Swap call (`postboot1`) | `0x047f4218` | `0x047942a0` |
| Swap function / eglWaitClient | `0x0480a442` / `0x047f83ae` | `0x047a062e` / `0x047a2b1e` |

**What differs:** the key scanner. The matching found no equivalent of `0x041b58a6`. My hook is at `0x03fcda60` (original call to `0x03fcd002`), and the key word is `0x06171d54`. These bits are the same as on the GX9: `0x01`, `0x02`, arrows, `0x80` (trash here), `0x800` DISP., `0x1000` MENU/SET. I also use `0x200` Q.MENU, `0x400` AF/AE LOCK and `0x10000` Fn1. The two dial deltas are at the same offsets, `+0x2e` and `+0x32`.

**LUT:** same section offset (`image + 0x14e4`), same `0xb78` size, mode 7, flags `0x07`. I hook the entry of LUT3D_PUSH, not the call site.

**Cr / Cb order:** the port uses the convention of [CAPTURE-LUT-SPEC.md](../../docs/CAPTURE-LUT-SPEC.md) section 4.1 (Cr in the low six bits, Cb in the high six). Checked on the camera on 2026-12-18 with a teal-orange LUT from the card: reds go orange and blues go teal, on the monitor and in the saved JPEG.

## 3. Screens and drawing

- Monitor 864x480, viewfinder 1280x720, both in 1280x720 buffers with a 5120-byte stride. The start of the output geometry table (96 bytes) is identical to the GX9's.
- The menu runs in its own low-priority task and renders to a private picture. The hook on the swap call waits for the camera's drawing to finish, then only copies that picture into the OSD buffers (descriptor at `0x097bf800`).
- I read the output size from `0x05e82404`: `0x036001e0` = monitor, `0x050002d0` = viewfinder.

## 4. Memory

- Code and picture: `0x8463e000..0x84790000`, **1,384,448 bytes**.
- Data, bss and stack: `0x84b68000..0x84bcf000`, **421,888 bytes**.
- The current menu file is 302,284 bytes. I treat its image as read-only at run time.

## 5. Other LX100 II addresses used by the port and by my other card tool

All of these run on the camera. How each one is used is explained in
[discussion #10](https://github.com/hoangphi01/luxix/discussions/10).

| What | LX100 II |
|---|---|
| Layer visibility: call / apply / build the request / lock | `0x04021094` / `0x04012762` / `0x04020fc6` / `0x04020f8c` |
| Display state base (monitor and TV) | `0x05e82124` |
| TV layer 3 (state base `+ 0x5a0`) | `0x05e826c4` |
| TV copy flags: buffer / state / geometry | `0x05e5ef20` / `0x05e5ef4c` / `0x05e5ef78` |
| TV interrupt, copy to the hardware | `0x0401de26` |
| Zebra / peaking, per output | `0x0408269a` / `0x03ff7eca` |
| Text reader / language / text tables | `0x048a0bc2` / `0x07e9e5a8` / `0x049bbdec` |
| Menu row active? / refresh of the tab states | `0x040d13c8` / `0x040b4f18` |
| Screen colours: copy / request | `0x04015ce0` / `0x040623ec` |
| Image block upload: first call / last section | `0x04023ba6` / `0x04023e82` |
| Photo effect record (grain) | `0x0403e020` |
| 29:59 limit | `0x041836de` |
| Live view JPEG: callback / start / stop / size | `0x06217790 + 0xc` / `0x041b4372` / `0x041b43da` / `0x041b43c0` |
| Recording / 4K burst running (u8) | `0x060965b9` / `0x06096b1e` |
| Card state (u8, 0 = no card) | `0x05e651be` |
| Firmware screen (1 = shooting) | `0x05e6096c` |

**Limits on this body:** a Full HD recording with a 2160p HDMI output freezes the picture. A real recording longer than
30 minutes and grain during a burst are not tested.
