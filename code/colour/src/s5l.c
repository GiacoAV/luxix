/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/src/s5l.c); the code below this header is unchanged. See code/colour/README.md. */
/* s5l.c - S5L1 custom-LUT stream reader (see s5l.h). NOVAX9 0.3.0. */
#include "s5l.h"

u32 s5l_crc32(u32 c, const u8 *p, u32 n)
{
    c = ~c;
    while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xedb88320u & (0u - (c & 1u))); }
    return ~c;
}

static u32 rd32(const u8 *p) { return (u32)p[0] | ((u32)p[1] << 8) | ((u32)p[2] << 16) | ((u32)p[3] << 24); }

int s5l_head(const u8 *h, s5l_meta *m)
{
    if (rd32(h) != S5L_MAGIC) return S5L_E_MAGIC;
    if (rd32(h + 4) != 1u) return S5L_E_VERSION;
    u32 f = rd32(h + 8) & 6u;
    if (f == 2u) m->n = 17u; else if (f == 4u) m->n = 33u; else return S5L_E_GRID;
    m->crc = rd32(h + 12);
    m->style = h[0x3f] < S5L_STYLES ? h[0x3f] : 0u;
    u32 i = 0;
    for (; i < S5L_TITLE_MAX && h[0x10 + i]; i++) {
        u8 ch = h[0x10 + i];
        m->title[i] = (ch >= 0x20u && ch <= 0x7eu) ? (char)ch : '?';    /* our font is ASCII: UTF-8 bytes -> '?' */
    }
    m->title[i] = 0;
    return S5L_OK;
}

void s5l_begin(s5l_rd *r, const s5l_meta *m, u8 *dst)
{
    r->n = m->n; r->sh = (m->n == 17u) ? 1u : 2u; r->crc_want = m->crc;           /* node step 2 / 4 = 1 << sh */
    r->crc = 0u; r->off = 0u; r->need = S5L_BODY(m->n); r->y = r->cb = r->cr = 0u; r->acc = 0u;
    r->err = S5L_OK; r->dst = dst;
}

/* Entry e of the file table = (cr*N + cb)*N + y. Keep it when y, cb, cr are all multiples of the step; our index is
 * (iy*9 + icb)*9 + icr. Three counters walk y fastest, as the file does: no division (no libcall). */
int s5l_feed(s5l_rd *r, const u8 *p, u32 n)
{
    if (r->err) return r->err;
    if (n > r->need - r->off) { r->err = S5L_E_LONG; return r->err; }
    r->crc = s5l_crc32(r->crc, p, n);
    for (u32 i = 0; i < n; i++) {
        u32 o = r->off + i;
        if (o < S5L_LV) continue;                                    /* live-view block: CRC only */
        u32 b = (o - S5L_LV) & 3u;
        if (b < 3u) r->acc |= (u32)p[i] << (8u * b);
        if (b == 3u) {
            u32 sh = r->sh, mk = (1u << sh) - 1u;
            if (((r->y | r->cb | r->cr) & mk) == 0u) {
                u32 d = (((r->y >> sh) * 9u + (r->cb >> sh)) * 9u + (r->cr >> sh)) * 3u;
                for (u32 c = 0; c < 3u; c++) {
                    u32 v = ((r->acc >> (8u * c)) & 0xffu) + 2u; v >>= 2;
                    r->dst[d + c] = (u8)(v > 63u ? 63u : v);
                }
            }
            r->acc = 0u;
            if (++r->y == r->n) { r->y = 0u; if (++r->cb == r->n) { r->cb = 0u; r->cr++; } }
        }
    }
    r->off += n;
    return r->err;
}

int s5l_end(s5l_rd *r)
{
    if (r->err) return r->err;
    if (r->off != r->need) return r->err = S5L_E_SHORT;
    if (r->crc != r->crc_want) return r->err = S5L_E_CRC;
    return S5L_OK;
}
