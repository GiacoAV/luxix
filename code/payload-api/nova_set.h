/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/gx9/payload/nova_set.h); the code below this header is unchanged. */
/* nova_set.h - 0.3.x SETTINGS v1 (mockup frames 17 / 17b / 17c list, 19 / 19b confirm, 22 toast; owner 2026-12-17
 * "theo de xuat"). ONE list, no tabs: Status chip in live view (On/Off), Quick switch (On/Off), Language (soon),
 * Reset NOVAX9 settings... RAM only (.bss: zero = the default On; kept over a soft power-off, lost on a battery pull;
 * card save = R-B2 hybrid). Writers: the key scan only (nova_gx9.c). Readers: the menu render + the live-view chip and
 * quick-switch gates. Nothing here touches the card, EEPROM, camera settings or a forbidden register. */
#ifndef NOVA_SET_H
#define NOVA_SET_H
#define NOVA_SCREEN_SET   7u                    /* the SETTINGS list (HOME page 2, tile 6); never a resume target (HOME) */
#define NOVA_SET_ROWS     5u                    /* chip, quick switch, language, reset, About NOVAX9 (RC7a: ABOUT moved off HOME) */
#define NOVA_SET_ROW_ABOUT 4u
#define NOVA_SET_INFO_ROWS 0x0bu                /* RC7b rule A: rows whose DISP. box has text (chip, quick switch, reset) */
extern volatile unsigned int nova_set_chip_off; /* 1 = no status chip in live view (the quick-switch bar still shows) */
extern volatile unsigned int nova_set_qs_off;   /* 1 = AF/AE LOCK is fully stock: no hold, no replay */
extern volatile unsigned int nova_set_sel;      /* focused row 0..4 */
extern volatile unsigned int nova_set_sheet;    /* 1 = the reset confirm sheet is open (frames 19 / 19b) */
extern volatile unsigned int nova_set_btn;      /* sheet focus: 0 CANCEL (default), 1 RESET */
#endif
