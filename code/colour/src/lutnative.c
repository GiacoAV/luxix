/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/src/lutnative.c); the code below this header is unchanged. See code/colour/README.md. */
/* lutnative.c - see lutnative.h.
 *
 * The node iteration below is transcribed structurally from flickering-star's expand()
 * (gx9_lut_core.c): 8 banks x 8 boundary orders, parity-split per axis, boundary sequence
 * 0x73561240, inner coordinate order (c0 outer, then c2, then c1). Lattice labels (HW-PROVEN 2026-12-17, owner files
 * P1000235/236 + P1000239/240, BLUEPRINT "Colour convention (SSOT)"): c0 = Y, c1 (inner) = Cr, c2 (middle) = Cb, and
 * the second u16 = Cr | Cb<<6 - the GX80 lut3d_pack labels: lut9_to_native(t) == lut3d_pack(t) byte for byte. (Until
 * 0.3.0RC6b this file assumed c1 = Cb / low bits = Cb, which showed every look with its colour shift mirrored across
 * Cb = Cr, on screen AND in the saved JPEG.) NOVA stores the node at t[((Y*9 + Cb)*9 + Cr)*3 + channel]. expand() blends the stored value with the node anchor by a
 * strength percent; we feed the table at full strength, so the stored lut9 value is the output. */
#include "lutnative.h"

static unsigned nat_cnt(unsigned bank)
{
    return ((bank & 4u) ? 4u : 5u) * ((bank & 2u) ? 4u : 5u) * ((bank & 1u) ? 4u : 5u);
}

unsigned lut9_to_native(unsigned short *out, const lu8 *t)
{
    unsigned bank, order, boundary, c0, c1, c2, nodes = 0;
    for (bank = 0; bank < 8u; ++bank) {
        for (order = 0; order < 8u; ++order) {
            boundary = (0x73561240u >> (order * 4u)) & 7u;
            if (boundary & bank) continue;
            for (c0 = (boundary & 4u) ? 8u : ((bank >> 2) & 1u); c0 < ((boundary & 4u) ? 9u : 8u); c0 += 2u)
                for (c2 = (boundary & 2u) ? 8u : ((bank >> 1) & 1u); c2 < ((boundary & 2u) ? 9u : 8u); c2 += 2u)
                    for (c1 = (boundary & 1u) ? 8u : (bank & 1u); c1 < ((boundary & 1u) ? 9u : 8u); c1 += 2u) {
                        const lu8 *e = t + (((c0 * 9u + c2) * 9u + c1) * 3u);      /* c2 = Cb, c1 = Cr */
                        *out++ = (unsigned short)e[0];                                  /* Y               */
                        *out++ = (unsigned short)(e[2] | ((unsigned)e[1] << 6));        /* Cr | Cb<<6      */
                        ++nodes;
                    }
        }
    }
    return nodes;
}

unsigned native_to_lut9(lu8 *t, const unsigned short *in)
{
    unsigned bank, order, boundary, c0, c1, c2, nodes = 0;
    for (bank = 0; bank < 8u; ++bank) {
        for (order = 0; order < 8u; ++order) {
            boundary = (0x73561240u >> (order * 4u)) & 7u;
            if (boundary & bank) continue;
            for (c0 = (boundary & 4u) ? 8u : ((bank >> 2) & 1u); c0 < ((boundary & 4u) ? 9u : 8u); c0 += 2u)
                for (c2 = (boundary & 2u) ? 8u : ((bank >> 1) & 1u); c2 < ((boundary & 2u) ? 9u : 8u); c2 += 2u)
                    for (c1 = (boundary & 1u) ? 8u : (bank & 1u); c1 < ((boundary & 1u) ? 9u : 8u); c1 += 2u) {
                        lu8 *e = t + (((c0 * 9u + c2) * 9u + c1) * 3u);           /* c2 = Cb, c1 = Cr */
                        unsigned short a = *in++, p = *in++;
                        e[0] = (lu8)(a & 63u);                                          /* Y               */
                        e[2] = (lu8)(p & 63u);                                          /* Cr (low)        */
                        e[1] = (lu8)((p >> 6) & 63u);                                   /* Cb (high)       */
                        ++nodes;
                    }
        }
    }
    return nodes;
}
