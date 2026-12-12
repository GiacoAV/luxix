/* gx9_public.h - public constants for the NOVAX9 capture-path workspace (GX9 / MC282 only).
 *
 * This header holds ONLY what is already public: the mapped capture/develop-path addresses for the open
 * saved-photo bug. The authoritative map (with what we have tried and why each attempt failed) is
 * docs/DEVELOPER.md "Where to start"; this file is a convenience copy for a buildable skeleton. If the two
 * ever disagree, DEVELOPER.md wins.
 *
 * NOT in this file, and NOT public: the recovered content key, the install/flash/boot internals (the firmware
 * hook site, the loader install mechanism), and the full loader/payload source. Do not add them here. See
 * docs/SAFE_RULE.md section 2.
 *
 * Firmware build: DC-GX9 v1.5 (MC282), labelled 1.6. Addresses are for that image. Different region builds
 * (MC282.upd vs MC282e.upd) can differ - guard every patch with a preimage check (see preimage.h).
 */
#ifndef GX9_PUBLIC_H
#define GX9_PUBLIC_H

typedef unsigned char      u8;
typedef unsigned short     u16;
typedef unsigned int       u32;

/* --- The capture / develop pipeline (public map; see DEVELOPER.md for the full story) ------------------- */

/* Capture-request builder, and the gate inside it: when the active Photo Style id == 0x0c the builder points
 * request+0x18c at a node-descriptor and copies the sub-lattices into the capture context. */
#define GX9_CAP_REQ_BUILDER   0x040513bcu
#define GX9_CAP_GATE          0x04051a42u

/* Stills builder (per-frame, single caller 0x041d0cbe): reads request+0x18c and copies the 8 sub-lattices
 * (125/100/100/80/100/80/80/64 nodes, {u16 a, u16 bc} each) into the capture-context LUT. */
#define GX9_STILLS_BUILDER    0x041c7e80u
#define GX9_STILLS_CALLER     0x041d0cbeu

/* Per-capture rebuild chain: capture command #3 handler re-derives the file LUT every shot from the per-slot
 * custom-style params, through the master packed LUT and the expander, into the node source. 0x074f2544 is the
 * expander's OUTPUT (regenerated every shot) - NOT a stable inject point. */
#define GX9_CAP_CMD3          0x0425392eu
#define GX9_SLOT_PARAMS       0x05f801acu
#define GX9_MASTER_LUT        0x0619e0bcu
#define GX9_EXPANDER          0x0423c662u
#define GX9_NODE_SOURCE       0x074f2544u

/* The change-detection signature the committer compares to decide whether to re-upload a unit's LUT. A
 * CONSTANT value here is the freeze: live view updates on a film switch but saved photos keep the first film.
 * It lives at section+0xb70 inside the capture context; the stills unit is request+0x00 == 1. */
#define GX9_SIG_OFF           0xb70u          /* request/section + 0xb70 */
#define GX9_UNIT_OFF          0x00u           /* request+0x00: 0 = live view, 1 = stills */

/* The 8 sub-lattice node counts the stills builder expects (sum = 729 = 9^3). */
#define GX9_LATTICE_COUNTS    { 125u, 100u, 100u, 80u, 100u, 80u, 80u, 64u }

/* --- HARD SAFETY LINE (read before you patch anything) ------------------------------------------------- */
/* These are from our own failed builds. Breaking one corrupts JPEGs, floods re-develops, or risks the camera.
 *   - NEVER wrap a hot / per-frame function (the ISP develop ~1200/s, or the stills builder entry). Trampoline
 *     a cold CALL SITE, never the hot body.
 *   - NEVER activate Photo Style id 0x0c, register a LUT, or write a slot/style global: it poisons the review
 *     develop (noise/black) and persists.
 *   - NEVER write to non-volatile storage (EEPROM / settings) from a hook.
 *   - NEVER re-assert from a free-running loop (e.g. the keyscan): it re-develops the review image = flicker.
 *   - ALWAYS preimage-guard a patch (preimage.h): if the bytes are not what you expect, refuse.
 */

#endif /* GX9_PUBLIC_H */
