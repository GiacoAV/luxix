/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/gx9/payload/nova_qs.h); the code below this header is unchanged. */
/* nova_qs.h - 0.3.0 quick switch (hold AF/AE LOCK) + Favourites + RECENT: the shared state the glue draws.
 * Contract: docs/re/LUT-PREVIEW-UI.md rounds 2-5; mockup frames 33 / 33b / 33c / 33d / 33e / 34.
 * Writers: the key scan only (nova_gx9.c). Readers: the P2 task chip render and the menu (nova_gfx_glue.c). */
#ifndef NOVA_QS_H
#define NOVA_QS_H

#define NOVA_FAV_MAX   10                      /* owner round 3: the ring is short (NONE + 10) */
#define NOVA_RECENT_N  8                       /* the ring while there are no favourites */
#define NOVA_SCREEN_FAV 4u                     /* nova_screen of the FAVORITES screen (frame 34, HOME tile 1) */
#define NOVA_LOOK_UNREAD (-4)                  /* nova_look_now: the custom names are not read yet */
#define NOVA_LOOK_GONE(l) (20000 + (l) * 32 + 31)   /* a custom look whose file is gone (slot 31 >= any list size) */
extern volatile unsigned int nova_fav_sel, nova_fav_top;   /* FAVORITES grid cursor / first shown cell */

extern volatile int nova_fav[NOVA_FAV_MAX];     /* look codes: filmdb index, or NOVA_CUST_MARK(list, slot) */
extern volatile unsigned int nova_fav_n;
extern volatile int nova_recent[NOVA_RECENT_N]; /* newest first */
extern volatile unsigned int nova_recent_n;

extern volatile unsigned int nova_qs_on;        /* 1 = the name bar is open (never nova_menu_on) */
extern volatile unsigned int nova_qs_gen;       /* ++ on every visible change: the chip render key */
extern volatile int nova_qs_look;               /* the look in the bar, -1 = NONE */
extern volatile unsigned int nova_qs_pos;       /* ring position: 0 = NONE, 0xffff = the applied look is not in the ring */
extern volatile unsigned int nova_qs_cnt;       /* ring size including NONE */
extern volatile unsigned int nova_qs_recent;    /* 1 = the ring is RECENT (no favourites yet) */
extern volatile unsigned int nova_qs_st;        /* Strength 0..10 of the shown look */
extern volatile unsigned int nova_qs_pct_ttl;   /* > 0: the bar shows "N%" (33b) */
extern volatile unsigned int nova_qs_state;     /* 0 shown, 1 reading the card (33d), 2 missing / refused (33e) */

extern char nova_fav_nm[NOVA_FAV_MAX][13];      /* a custom favourite's 8.3 card name ("" for films) */
int nova_fav_look_now(unsigned int i);           /* favourite i -> the look now (custom: slot by name; gone = slot 31) */
int nova_look_now(int look, const char *nm);
int nova_fav_index(int look);                   /* position in the favourites, -1 = not a favourite */
int nova_fav_toggle(int look);                  /* 1 added, 0 removed, -1 full (10), -2 not a look (NONE) */
void nova_fav_remove_at(unsigned int i);
struct nova_alabel { int look; char lbl[24]; };  /* the applied custom LUT's chip label, noted at apply (RC3 review) */
extern struct nova_alabel nova_alab[2];          /* double-buffered; readers take nova_alab[nova_alab_i & 1] */
extern volatile unsigned int nova_alab_i;
extern char nova_applied_nm[13];                 /* the applied custom LUT's 8.3 name ("" = film / NONE) */
#endif
