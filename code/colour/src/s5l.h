/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/src/s5l.h); the code below this header is unchanged. See code/colour/README.md. */
/* s5l.h - S5L1 custom-LUT reader for the GX9 (NOVAX9 0.3.0, docs/re/CUSTLUTS-SPEC.md v3.1 section 8).
 * Clean-room reader of the S5L1 container (layout: tools/novalut/s5l.py docstring; IMPORT-RESEARCH.md Part C):
 *   0x00 magic 0x314C3553 | 0x04 version 1 | 0x08 flags (bit1 17^3, bit2 33^3) | 0x0C CRC32 over [0x40, EOF)
 *   0x10 title[24] | 0x28 reserved[23] | 0x3F style | 0x40 live-view block 2,944 B | 0xBC0 N^3 x u32 Y|Cb<<8|Cr<<16,
 *   index (cr*N + cb)*N + y.
 * The 9^3 table it builds is EXACTLY tools/novalut/s5l.py to9(): node j = source index 2j (17^3) / 4j (33^3),
 * 6-bit = min(63, (v+2)>>2), re-ordered to ours (iy*9 + icb)*9 + icr x {Y, Cb, Cr} (= the 2187 bytes of a .GX3).
 *
 * STREAMING: s5l_begin, then s5l_feed() the bytes from offset 0x40 in any chunk sizes (one 22,597 B read for 17^3, or
 * 48 KB chunks for 33^3), then s5l_end(). The running CRC covers every fed byte; nodes are picked in stream order into
 * the caller's `dst`. dst is a STAGING buffer: it is only meaningful when s5l_end() returns S5L_OK (CRC + length
 * checked). Never publish it before that (bug class: "apply before CRC").
 * Freestanding: no libc, no floating point, no division, byte reads only (no unaligned access).
 */
#ifndef S5L_H
#define S5L_H
#include "plat.h"

#define S5L_MAGIC     0x314C3553u
#define S5L_HDR       64u
#define S5L_LV        2944u
#define S5L_BODY(n)   (S5L_LV + 4u * (u32)(n) * (u32)(n) * (u32)(n))   /* bytes after the header: 22,596 / 146,692 */
#define S5L_SIZE(n)   (S5L_HDR + S5L_BODY(n))                            /* 22,660 / 146,756 */
#define S5L_TITLE_MAX 23u
#define S5L_TABLE     2187u
#define S5L_STYLES    17u

enum {
    S5L_OK = 0,
    S5L_E_MAGIC = -1,          /* not an S5L1 file */
    S5L_E_VERSION = -2,        /* version != 1 */
    S5L_E_GRID = -3,           /* neither or both of the 17^3 / 33^3 flags */
    S5L_E_SHORT = -4,          /* fewer bytes than the grid needs */
    S5L_E_LONG = -5,           /* more bytes than the grid needs */
    S5L_E_CRC = -6             /* CRC mismatch: damaged file */
};

typedef struct {
    u32 n;                     /* 17 or 33 */
    u32 crc;                   /* stored CRC32 */
    u32 style;                 /* 0..16 (unknown -> 0) */
    char title[S5L_TITLE_MAX + 1];   /* printable ASCII only (others -> '?'), NUL-terminated, may be "" */
} s5l_meta;

typedef struct {
    u32 n, sh, crc_want, crc, off, need, y, cb, cr, acc;
    int err;
    u8 *dst;
} s5l_rd;

u32  s5l_crc32(u32 crc, const u8 *p, u32 n);           /* zlib CRC32, table-free (GX80 g9_camset.c crc_upd) */
int  s5l_head(const u8 *h, s5l_meta *m);               /* the 64-byte header -> S5L_OK / S5L_E_MAGIC/VERSION/GRID */
void s5l_begin(s5l_rd *r, const s5l_meta *m, u8 *dst);
int  s5l_feed(s5l_rd *r, const u8 *p, u32 n);          /* body bytes in order; returns r->err (0 while fine) */
int  s5l_end(s5l_rd *r);                               /* length + CRC -> S5L_OK: dst holds the 9^3 table */

#endif
