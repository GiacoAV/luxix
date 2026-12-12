/* hook_skeleton.c - a buildable starting point for the open saved-photo (capture-path) bug. GX9 / MC282 only.
 *
 * WHAT THIS IS: an empty, freestanding ARMv7 payload that shows the SHAPE of a capture-path patch - a
 * preimage-guarded trampoline on a published capture-path CALL SITE, plus an empty hook body for you to fill
 * with a candidate fix. It builds (build.sh) and is meant to be verified OFFLINE first (sim_check.py), the way
 * the maintainer develops. It is NOT the NOVAX9 film engine and it does NOT touch the flash/boot path.
 *
 * WHAT THIS IS NOT, and must never become: the content key, the install/flash/boot internals (the firmware
 * hook site, the loader install mechanism), or the full loader/payload source. Those stay private (safety).
 * See docs/SAFE_RULE.md section 2 and docs/DEVELOPER.md "Where to start" for the public map and what we tried.
 *
 * THE GOAL (from DEVELOPER.md): live view is graded, saved JPEGs are not. The still/encode path is never routed
 * through the colour engine. Mirror the live-view grade onto the capture/encode path - and make a film SWITCH
 * change the +0xb70 signature so the committer re-uploads (a constant signature is the freeze).
 */
#include "gx9_public.h"
#include "preimage.h"

/* ---------------------------------------------------------------------------------------------------------
 * 1) YOUR HOOK BODY. This runs in place of (or around) a capture-path call. Keep it SHORT and non-blocking:
 *    a capture-path function can run per frame. Do not develop, do not touch NV, do not activate style 0x0c.
 *    A good first experiment: when a film is active, make the stills unit's signature at request+0xb70 depend
 *    on the selected film so a switch is seen as "dirty". Fill this in and prove it in sim_check.py first.
 * --------------------------------------------------------------------------------------------------------- */
static void cap_hook(volatile u8 *request)
{
    /* request+0x00 == 1 is the stills unit; 0 is live view (leave live view alone). */
    if (request[GX9_UNIT_OFF] != 1u)
        return;

    /* TODO (contributor): write a film-derived signature at request+GX9_SIG_OFF so it CHANGES on a film
     * switch. Study how the upstream GX80 build grades both live view and the file (its develop hook re-copies
     * the LUT and bumps a monotonic serial every change). The published GX9 map is in DEVELOPER.md.
     *
     * Example shape only (NOT a working fix - derive the serial from the real selected-film state):
     *     volatile u8 *sig = request + GX9_SIG_OFF;
     *     u32 serial = your_per_film_serial();   // must differ per film SET
     *     sig[0] = (u8)serial; sig[1] = (u8)(serial >> 8); sig[2] = (u8)(serial >> 16);
     */
    (void)request;
}

/* ---------------------------------------------------------------------------------------------------------
 * 2) INSTALL. Replace a published capture-path CALL SITE with a branch to your trampoline, ONLY if the bytes
 *    there match the preimage you recorded on your own disassembly. Never patch a hot body; never the flash
 *    hook. `PATCH_SITE` / `PREIMAGE` / `PATCH` are left as placeholders for you to fill from YOUR image.
 * --------------------------------------------------------------------------------------------------------- */

/* Fill these from your own disassembly of the call site you choose (e.g. a cold caller near GX9_STILLS_CALLER).
 * Leaving them zero means "not configured" and install() refuses - that is intentional. */
#define PATCH_SITE   0u                         /* the call-site address to trampoline (NOT a hot body) */
#define PATCH_LEN    4u
static const u8 PREIMAGE[PATCH_LEN] = { 0, 0, 0, 0 };   /* bytes you expect there on your image */
static const u8 PATCH[PATCH_LEN]    = { 0, 0, 0, 0 };   /* your branch-to-trampoline encoding */

/* Returns 1 if the hook was installed, 0 if it refused (not configured, or preimage mismatch). */
int nova_candidate_install(void)
{
    if (PATCH_SITE == 0u)
        return 0;                               /* not configured yet - safe no-op */
    return gx9_patch_guarded((void *)PATCH_SITE, PREIMAGE, PATCH, PATCH_LEN);
    /* Remember to clean I-/D-cache over the patched range after a successful install. */
}

/* Payload entry. Your loader calls this once. Keep whatever ran before intact. */
void nova_candidate_entry(void)
{
    (void)cap_hook;                             /* referenced by your trampoline once PATCH_SITE is set */
    nova_candidate_install();
}
