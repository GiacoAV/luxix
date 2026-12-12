/* preimage.h - the one safety habit every GX9 patch needs: verify before you write.
 *
 * A "preimage" is the exact bytes you expect to find at an address BEFORE you patch it. GX9 firmware differs
 * between region builds (MC282.upd vs MC282e.upd) and could change between versions. If you blindly write a
 * trampoline at an address that holds something else on another camera, you corrupt an unrelated function.
 * The rule: read the current bytes, compare them to the preimage you recorded on YOUR disassembly, and only
 * patch if they match. If they do not, refuse and report - never guess.
 *
 * This file is public and deliberately generic: it enforces the habit without shipping any address or any
 * patch of ours. Fill in your own preimage from your own disassembly.
 */
#ifndef GX9_PREIMAGE_H
#define GX9_PREIMAGE_H

#include "gx9_public.h"

/* Return 1 if the `len` bytes at `addr` equal `want`, else 0. Call this before EVERY patch. */
static inline int gx9_preimage_ok(const void *addr, const u8 *want, u32 len)
{
    const volatile u8 *p = (const volatile u8 *)addr;
    for (u32 i = 0; i < len; i++)
        if (p[i] != want[i])
            return 0;
    return 1;
}

/* Guarded patch: only copy `patch` over `addr` when the current bytes match `want`. Returns 1 on success,
 * 0 if the preimage did not match (nothing written). Clean the instruction/data caches yourself afterward
 * for the region you touched - a stale cache line is a classic false negative. */
static inline int gx9_patch_guarded(void *addr, const u8 *want, const u8 *patch, u32 len)
{
    if (!gx9_preimage_ok(addr, want, len))
        return 0;                       /* bytes are not what we expect on this image -> refuse */
    volatile u8 *p = (volatile u8 *)addr;
    for (u32 i = 0; i < len; i++)
        p[i] = patch[i];
    return 1;
}

#endif /* GX9_PREIMAGE_H */
