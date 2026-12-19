/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/src/recipe.h); the code below this header is unchanged. See code/colour/README.md. */
/* recipe: in-camera colour recipes (0.3.0, mockup frames 05-09) baked into the 9x9x9 YCbCr table of lutc.h.
 * A recipe edits a BASE table: dst(node) = recipe(base(node)). Per node: the base output (6-bit YCbCr) -> 8-bit code
 * (Q4) -> RGB -> white balance gains -> tone curve (master, then R/G/B) -> YCbCr -> hue wheel + HSL in the CbCr plane
 * (hue rotation, chroma scale, luma shift weighted by the colour's hexcone hue) -> 6-bit. Integer only (the payload is
 * soft-float with no libgcc), every product fits in 32 bits, no 64-bit division. Freestanding: also built on the Mac by
 * developer/gx9/emu/gx9emu_recipe.py. An identity recipe reproduces the base byte for byte. */
#pragma once
#include "lutc.h"

#define RCP_AXES   12                 /* WHEEL: hue axes every 30 deg (0 = red), saturation -5..+5 */
#define RCP_BANDS  8                  /* HSL: red orange yellow green aqua blue purple magenta */
#define RCP_ANCH   5                  /* CURVE: anchors at inputs 0 64 128 192 255 */
#define RCP_CH     4                  /* CURVE channels: RGB (master), R, G, B */
#define RCP_WHEEL_MAX 5               /* WHEEL steps each way (0.3.1 RC7c, owner 2026-12-17: +-5, 10 % a step = +-50 %) */
#define RCP_WB_MAX    9               /* A-B and G-M shift steps */
#define RCP_HUE_MAX   30              /* HSL hue, degrees */
#define RCP_SL_MAX    100             /* HSL saturation / luminance, percent */

typedef struct {
    signed char ab, gm;                       /* WB: + = A (warm) / G; - = B / M */
    signed char wheel[RCP_AXES];              /* per hue axis saturation, -5..+5 (10 % a step) */
    signed char hsl[RCP_BANDS][3];            /* [band][0 hue deg, 1 sat %, 2 lum %] */
    unsigned char curve[RCP_CH][RCP_ANCH];    /* output code at each anchor input */
} recipe_t;

extern const unsigned char RCP_CURVE_X[RCP_ANCH];
extern const short RCP_BAND_DEG[RCP_BANDS];

void recipe_reset(recipe_t *r);
int  recipe_is_identity(const recipe_t *r);
int  recipe_curve_is_identity(const recipe_t *r, int ch);
/* dst = recipe o src (729 nodes). Identity recipe -> exact copy. dst may alias src ONLY without WB (WB samples src):
 * an aliased call with WB is refused (dst untouched). The payload always writes the inactive ping-pong slot. */
void recipe_apply(const recipe_t *r, const lu8 *src, lu8 *dst);
/* one 8-bit RGB colour through base (0 = none) then the recipe (swatches / before-after) */
void recipe_rgb(const recipe_t *r, const lu8 *base, const int in[3], int out[3]);
/* the curve of channel ch sampled at inputs 0, 4, .., (n-1)*4 (clamped to 255) -> out (the CURVE art) */
void recipe_curve_points(const recipe_t *r, int ch, unsigned char *out, int n);
/* WB shift as a Kelvin-like readout: ab * 100 (A = warmer = +) */
int  recipe_wb_kelvin(const recipe_t *r);

/* ---- FINE-TUNE (RC7b, owner 2026-12-18): photo-style tune applied BEFORE the look, like GX80 ----
 * t[TUNE_CONTRAST..TUNE_SAT], each -TUNE_MAX..+TUNE_MAX. Tone rows use GX80 feat.c tune() maths on the input luma
 * (one step = 10 GX80 units; Contrast pivot 0.45, Shadow y*n^3, Highlight y^3*n); Saturation scales the input
 * chroma by 6 % a step. dst(node) = src(tune(node)): src is sampled at the tuned input, so the look acts on the
 * tuned picture (GX80 feat_film_curve_y = LUT(tune(Standard))). All zero -> exact copy. dst must not alias src
 * unless the tune is all zero (an aliased non-zero call is refused, dst untouched). */
#define TUNE_CONTRAST 0
#define TUNE_HIGHLIGHT 1
#define TUNE_SHADOW 2
#define TUNE_SAT 3
#define TUNE_ROWS 4
#define TUNE_MAX 5
int  tune_is_zero(const signed char t[TUNE_ROWS]);
void tune_table(const signed char t[TUNE_ROWS], const lu8 *src, lu8 *dst);
/* the tone part alone on a neutral input, Q14 in and out (curve previews: LUT(tune(Standard))) */
int  tune_y_q14(const signed char t[TUNE_ROWS], int y);
