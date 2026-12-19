/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/gx9/payload/nova_ft.h); the code below this header is unchanged. */
/* nova_ft.h - RC7b stage B (0.3.1): film DETAIL (screen 8, frames 29 / 29b), FINE-TUNE (screen 9, frames 37 / 37b / 37d /
 * 37i; 0.3.1 page 2 = the look's colour wheel + Reset all..., frames 37w / 37r / 37s; opened from the quick switch, 37q)
 * and the DISP. info box (STYLE_RULE rule A; frames 03i / 37i and the SETTINGS rows). Writers: the key scan only
 * (nova_gx9.c). Readers: the menu render (nova_gfx_glue.c). RAM only. The previews never touch the live table: the look's
 * 100 % table is BORROWED in qs_raw (the quick switch's cache, invalidated on borrow) and the previewed table is built
 * into qs_save (idle while the menu is open); a film record is read at most once per rest (18 scans). */
#ifndef NOVA_FT_H
#define NOVA_FT_H
#define NOVA_SCREEN_DET 8u                     /* film DETAIL (PLAY on a FILMS cell); never a resume target (FILMS) */
#define NOVA_SCREEN_FT  9u                     /* FINE-TUNE (PLAY on DETAIL / on sheet 36 / DOWN on the quick switch); resume = its
                                                * opener's list (from the quick switch: the list holding the look) */
#define NOVA_FT_FROM_LV 0x100u                 /* nova_ft_from: opened by DOWN on the quick switch (crumb LIVE VIEW > FINE-TUNE;
                                                * the name bar steps the quick switch's ring; Keep / Cancel close to live view) */
#define NOVA_LP_CVN    65                      /* curve samples: input x = k / 64 of the scene range (Q14) */
#define NOVA_FT_ROWS    9u                     /* row 0 = the name bar, 1 Strength, 2..5 Contrast / Highlight / Shadow / Saturation
                                                * (page 1); 6 Hue, 7 Hue sat., 8 Reset all... (page 2, frames 37w / 37r) */
#define NOVA_FT_ROW_HUE 6u
#define NOVA_FT_ROW_HSAT 7u
#define NOVA_FT_ROW_RESET 8u
extern volatile unsigned int nova_pop;         /* the DISP. box: 0 = closed, else nova_pop_sig() of the item it was opened on */
unsigned int nova_pop_sig(void);               /* the focused item now (screen, item); the box shows only while it matches */
extern volatile int nova_det_film;             /* DETAIL: the filmdb index shown */
extern volatile unsigned int nova_det_focus;   /* DETAIL: 0 = APPLY, 1 = the Strength strip */
extern volatile unsigned int nova_det_st;      /* DETAIL: the previewed Strength 0..10 (held until SET) */
extern volatile int nova_ft_look;              /* FINE-TUNE: the look on the name bar (filmdb index or NOVA_CUST_MARK) */
extern volatile unsigned int nova_ft_from;     /* FINE-TUNE: the opener (NOVA_SCREEN_DET, NOVA_SCREEN_CUST or NOVA_FT_FROM_LV) */
extern volatile unsigned int nova_ft_row;      /* FINE-TUNE: focused row 0..8 (page 2 = rows 6..8) */
extern volatile unsigned int nova_ft_st;       /* FINE-TUNE: working Strength 0..10 */
extern signed char nova_ft_t[4];               /* FINE-TUNE: working tune, recipe.h TUNE_CONTRAST..TUNE_SAT (-5..+5) */
extern signed char nova_ft_w[12];              /* FINE-TUNE page 2: working colour wheel, RCP_AXES values -5..+5 */
extern volatile unsigned int nova_ft_hue;      /* FINE-TUNE page 2: the focused axis 0..11 (the Hue row) */
extern volatile unsigned int nova_ft_sheet;    /* FINE-TUNE: 1 = the Reset all... confirm (frame 37s) is open */
extern volatile unsigned int nova_ft_btn;      /* the confirm's focused button: 0 = CANCEL (default), 1 = RESET */
extern volatile unsigned int nova_lp_ok;       /* preview: 0 = pending (the render shows the Standard line and plain patches),
                                                * 1 = through the look's table, 2 = curve only (patches stay the camera's) */
extern unsigned char nova_lp_std[NOVA_LP_CVN]; /* the Standard curve, output code 0..255 (GX80 rec_standard) */
extern unsigned char nova_lp_cv[NOVA_LP_CVN];  /* the previewed curve: LUT(tune(Standard(x))) at the Strength */
extern unsigned char nova_lp_patch[24][3];     /* the FILM half of the 24 patches (RGB) */
extern const unsigned char nova_chart[24][3];  /* the CAMERA half: GX80 menu.c CHART[24] */
#endif
