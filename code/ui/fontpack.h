/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/src/fontpack.h); the code below this header is unchanged. */
/* fontpack.h -- the GX9 packed font records (D1 font repack, 2026-12-18; generator developer/gen/mkassets_gx9.py, format
 * docs/re/mem030/DATA-FORMATS.md 1.2-1.3, BLUEPRINT "Font pack format"). Used only when gfx.c is built with
 * NOVA_FONTPACK=1 (the GX9 payload, build_payload.sh); the GX80 build keeps assets.h's byte-RLE records untouched.
 *   coverage  nibble stream, low nibble first, each glyph on a byte: 0 / 15 + L = run of L + 1 (1..16); 1..14 = one pixel
 *   glyph     8 B: off = byte offset into the ONE asset_blob (< 64 KB, asserted by the generator)
 *   kern      2 B {b, k}: the first glyph is implied by ks[a]..ks[a + 1]; pairs sorted by b inside a range
 *   font      kpx = 0: k in 1/16 px; kpx = px: k in font units of the shared Barlow SemiBold table (upem 1000), scaled at
 *             run time k16 = (k * px * 16 +- 500) / 1000, every pair kept (RC7b: no quarter-pixel cut; generator-asserted). */
#pragma once
#define glyph glyph_rle                                     /* assets.h's records stay declared under another name, so */
#define kern kern_rle                                       /* the later #include "assets.h" (i18n.h) is a no-op and   */
#define font font_rle                                       /* icon / comp / asset_blob keep their declarations        */
#define F_MD F_MD_rle                                       /* GX80 face names the GX9 bake reuses with packed records */
#define F_MDB F_MDB_rle
#include "assets.h"
#undef glyph
#undef kern
#undef font
#undef F_MD
#undef F_MDB
typedef struct { unsigned short off; signed char bx, by; unsigned char w, h; unsigned short adv16; } glyph;
typedef struct { unsigned char b; signed char k; } kern;
typedef struct { const glyph *g; const unsigned short *cp; const kern *kp; const unsigned short *ks;
                 unsigned char n, height, ascent, kpx; } font;
_Static_assert(sizeof(glyph) == 8, "packed glyph record is 8 B");
_Static_assert(sizeof(kern) == 2, "packed kern record is 2 B");
