/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/gx9/payload/nova_rcp.h); the code below this header is unchanged. */
/* nova_rcp.h - 0.3.0 RECIPES (mockup frames 40 list, 41 WHEEL, 42 HSL, 43 CURVE, 44 WB; TODO "0.3.0 final scope" R1-R10).
 * Writers: the key scan only (nova_gx9.c). Readers: the menu render (nova_gfx_glue.c, per band: never computes, only
 * draws what the key scan prepared - swatches, curve points, the "after" colour).
 * A recipe = a BASE look (by name for a custom LUT, R3) + a cached copy of the base table at creation (so applying or
 * editing never touches the card) + recipe_t params. RAM only (.bss): kept over a soft power-off, lost on a battery
 * pull (card save = R-B2). Edits go into a private copy; the live table changes ONLY in nova_rcp_commit (inactive slot,
 * dmb, flip, cap_sync) - never per step (R1). */
#ifndef NOVA_RCP_H
#define NOVA_RCP_H
#include "recipe.h"

#define NOVA_RCP_MAX       3                   /* frame 40: at most 3 recipes (NEW RECIPE shows only below 3; RAM budget, R9) */
#define NOVA_SCREEN_RCP    5u                  /* the list (frame 40); the resume target */
#define NOVA_SCREEN_RCPED  6u                  /* the editor (frames 41-44); never a resume target (R5) */
#define NOVA_RCP_PANELS    4                   /* WHEEL HSL CURVE WB */
#define NOVA_RCP_CVN       65                  /* curve points drawn (inputs 0, 4, .., 252, 255) */

typedef struct {
    recipe_t p;
    int base;                                  /* base look: filmdb index, NOVA_CUST_MARK, or -1 = NONE (identity) */
    char base_nm[13];                          /* a custom base's 8.3 name (R3) */
    char base_lbl[24];                         /* the base's chip label at creation ("NONE" for identity) */
    unsigned char used, id;                    /* id 1..3 = "RECIPE n", stable while it exists (R3) */
    unsigned int sw[4];                        /* swatch colours (skin, sky, foliage, grey) through base + recipe */
    lu8 tab[LUT9_BYTES];                       /* the base table (strength included), identity for NONE */
} nova_rcp_t;

extern nova_rcp_t nova_rcp[NOVA_RCP_MAX];
extern volatile int nova_rcp_act;              /* the recipe applied on top (slot), -1 none. .data: boots as -1 (R2) */
extern volatile unsigned int nova_rcp_sel;     /* list focus: 0..n-1 recipes (in slot order), n = NEW RECIPE */
extern volatile unsigned int nova_rcp_cur;     /* the slot being edited */
extern volatile unsigned int nova_rcp_panel, nova_rcp_row;
extern volatile unsigned int nova_rcp_hue, nova_rcp_band, nova_rcp_ch, nova_rcp_pt;
extern volatile unsigned int nova_rcp_gen;     /* ++ on every visible change (render signature) */
extern recipe_t nova_rcp_edit;                 /* the private working copy */
extern unsigned char nova_rcp_cv[NOVA_RCP_CVN]; /* the edited channel's curve, for the CURVE art */
extern unsigned int nova_rcp_after;            /* HSL: the focused band colour through the edit (AFTER box) */
int nova_rcp_count(void);
int nova_rcp_slot_at(int k);                   /* the k-th used slot, -1 */
extern const unsigned int NOVA_HUE_RGB[RCP_AXES];   /* data colours (0xRRGGBB) of the 12 wheel hues */
extern const unsigned int NOVA_BAND_RGB[RCP_BANDS]; /* data colours of the 8 HSL bands */
extern const char *const NOVA_HUE_NAME[RCP_AXES];
extern const char *const NOVA_BAND_NAME[RCP_BANDS];
extern const char *const NOVA_PT_NAME[RCP_ANCH];
extern const char *const NOVA_CH_NAME[RCP_CH];
#endif
