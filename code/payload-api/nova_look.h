/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/gx9/payload/nova_look.h); the code below this header is unchanged. */
/* nova_look.h - RC7b (0.3.1) stage A: THE look builder + the per-look FINE-TUNE store (RAM only, never the card).
 *
 * Pipeline of every live look table (GX80 order, owner 2026-12-18; BLUEPRINT "Look pipeline"):
 *     dst = recipe( wheel( tune_table( lut9_strength(raw, Strength) ) ) )
 * i.e. dst(node) = R(W(S(tune(node)))) with S = the look at its Strength: the FINE-TUNE tone / Saturation rows act on the
 * picture BEFORE the look, like GX80's tuner on the Photo Style tone record (feat.c feat_film_curve_y = blend(tune(x),
 * LUT(tune(x)), s)); the look's colour WHEEL (FINE-TUNE page 2, 0.3.1, owner 2026-12-19) acts AFTER the look, like the
 * RECIPES wheel - it IS the recipe engine with only the wheel set (same art = same meaning). With a recipe on top, the
 * look's wheel is folded into a local copy of that recipe (per axis sum, clamped +-RCP_WHEEL_MAX), so there is still ONE
 * recipe pass. Writers: the key scan only (one writer). The builder always writes the INACTIVE ping-pong slot; the
 * caller then does dmb -> flip nova_film_live -> nova_cap_sync. Zero tune + zero wheel + no recipe = lut9_strength alone
 * (byte-identical to 0.3.0). */
#ifndef NOVA_LOOK_H
#define NOVA_LOOK_H
#include "lutc.h"
#include "recipe.h"

/* raw = the look at 100 %, st = Strength 0..10, tune = packed FINE-TUNE (0 = none), wheel = the look's RCP_AXES wheel
 * values -RCP_WHEEL_MAX..+RCP_WHEEL_MAX (0 = none), rcp = a recipe on top (0 = none), dst = the inactive slot (never raw,
 * never the live slot). */
void nova_look_build(const lu8 *raw, unsigned int st, unsigned int tune, const signed char *wheel, const recipe_t *rcp, lu8 *dst);
/* the same with the look's KEPT tune + wheel (every rebuild of a look that is applied or staged: film read, HOME-bar
 * rest / Keep, quick-switch stage, custom-LUT build) */
void nova_look_build_kept(const lu8 *raw, unsigned int st, int look, lu8 *dst);

/* packed FINE-TUNE: four signed nibbles, nibble k = t[k] (TUNE_CONTRAST, TUNE_HIGHLIGHT, TUNE_SHADOW, TUNE_SAT), each
 * -TUNE_MAX..+TUNE_MAX; 0 = no tune */
unsigned int nova_tune_pack(const signed char t[TUNE_ROWS]);
void nova_tune_unpack(unsigned int tune, signed char t[TUNE_ROWS]);

/* the store (films by filmdb index, custom LUTs by 8.3 NAME beside their Strength); look = filmdb index or
 * NOVA_CUST_MARK(list, slot). Reset NOVAX9 settings clears every tune. */
unsigned int nova_tune_get(int look);                 /* the look's kept tune (0 = none) */
void nova_tune_set(int look, unsigned int tune);      /* store only; the live table is not touched */
/* the look's colour wheel (FINE-TUNE page 2, 0.3.1): RCP_AXES values -RCP_WHEEL_MAX..+RCP_WHEEL_MAX, 10 % a step (the
 * recipe wheel's meaning), stored packed as 4-bit signed nibbles (NOVA_WHEEL_PK = 6 B a look) beside the tune: films in
 * nova_film_wheel (by filmdb index), custom LUTs in their nova_cst entry (by 8.3 name). Reset NOVAX9 settings clears
 * every wheel. get: w <- the kept values (zeros if none), returns nonzero if any value is set. set: store only. */
#define NOVA_WHEEL_PK ((RCP_AXES + 1) / 2)
int  nova_wheel_get(int look, signed char w[RCP_AXES]);
void nova_wheel_set(int look, const signed char w[RCP_AXES]);
/* FINE-TUNE Keep: store the tune AND the wheel (wheel = 0: no wheel) together; if look is the APPLIED one and no recipe is
 * on, rebuild the live table now through the builder
 * (one cap_sync). A recipe on top: stored only, the recipe is untouched; a look that is not applied: stored only (it
 * shows the next time that look is applied). 1 = live rebuilt; 0 = stored only (also: a custom LUT that is not in the
 * loader's cache - its re-read is posted, but loader jobs run only on the screens nova_cust_keys allows); -1 = the
 * card is busy for a film record read (stored; call again). A custom look's tune is stored by its 8.3 name, so its
 * names must be read (CUSTOM LUTS listed) or the set is dropped. */
int  nova_tune_keep(int look, unsigned int tune, const signed char *wheel);
#endif
