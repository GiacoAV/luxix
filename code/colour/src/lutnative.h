/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/src/lutnative.h); the code below this header is unchanged. See code/colour/README.md. */
/* lutnative.h - convert NOVA's lut9 (9^3, 6-bit, index order Y/Cb/Cr) to/from the GX9 native
 * image-engine LUT-block table consumed by 0x0403e990.
 *
 * The native table is the expanded form produced by flickering-star's expand(): 729 nodes, each
 * 2x u16 (Y in u16[0]; Cr low 6 bits and Cb high 6 bits in u16[1]), laid out in
 * an 8-bank even/odd-parity order with the boundary sequence 0x73561240. NOVA's lut9 is the same
 * lattice and bit depth, so this is a pure reindex/repack (full strength: values pass straight
 * through). native_to_lut9 is the exact inverse, used to prove the packing is a lossless bijection
 * under emulation.
 *
 * ONE packer (2026-12-17, corrected the same day by HW): inner lattice axis + low 6 bits = Cr, middle axis + high 6
 * bits = Cb - the GX80 lut3d_pack labels (lut9_to_native(t) == lut3d_pack(t)). THE native format for live view and the
 * saved JPEG (both graded by the warm IP hook).
 * SSOT: docs/re/BLUEPRINT.md "Colour convention (SSOT)"; pinned by gx9emu_colorconv.py + gx9emu_capsync case 5. */
#ifndef LUTNATIVE_H
#define LUTNATIVE_H
#include "lutc.h"

#define LUT9_NATIVE_NODES 729u
#define LUT9_NATIVE_U16   (LUT9_NATIVE_NODES * 2u)   /* 1458 u16 = 2916 bytes */

/* Pack a NOVA lut9 (LUT9_BYTES) into the native u16 table (LUT9_NATIVE_U16 entries).
 * Returns the number of nodes written (must be LUT9_NATIVE_NODES). */
unsigned lut9_to_native(unsigned short *out, const lu8 *t);

/* Exact inverse: unpack a native u16 table back into a lut9. Returns nodes read. */
unsigned native_to_lut9(lu8 *t, const unsigned short *in);

#endif
