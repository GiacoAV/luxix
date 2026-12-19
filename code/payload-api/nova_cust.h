/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/gx9/payload/nova_cust.h); the code below this header is unchanged. */
/* nova_cust.h - 0.3.0 custom LUT import: the card loader (CUSTLUTS-SPEC v3.1 section 8). Built only with NOVA_CUSTLUTS.
 *
 * Card: A:\CUSTLUTS\001..016.S5L (list 0) and A:\CUSTLUTS\C01..C16.CUB (list 1) - or, with NOVA_DIRLIST, any 8.3 name listed A-Z; the card root A:\ is tried once if the
 * subfolder finds nothing (open HW question: does our FS layer open subfolders?).
 *
 * Contexts (U2 policy, gx9emu_task group 9):
 *   TASK (nova_p2_task):  nova_cust_task_step() - the ONLY place the loader touches the card: at most ONE FS call per
 *                         task loop, each behind the gates and the FS owner word; writes the names, the stage table.
 *   KEY SCAN:             nova_cust_keys() once per scan (gates + 4 s settle, resets, results -> LRU);
 *                         nova_cust_names() / nova_cust_get() post jobs through a seq mailbox and read the LRU. No FS.
 *   VD hook:              nothing.
 * Never writes the card (no write entry is referenced). */
#ifndef NOVA_CUST_H
#define NOVA_CUST_H
#include "lutc.h"

#define NOVA_CUST_LISTS   2
#define NOVA_CUST_SLOTS   16                 /* per list (16 S5L + 16 CUB) */
#define NOVA_CUST_S5L_N   16
#define NOVA_CUST_CUB_N   16                                            /* owner 2026-12-16: 16 S5L + 16 CUB = 32 */
#define NOVA_CUST_BASE    20000              /* nova_applied marker: BASE + list*32 + slot */
#define NOVA_CUST_MARK(l, s) (NOVA_CUST_BASE + (l) * 32 + (s))
#define NOVA_CUST_LRU     4
#define NOVA_CUST_SETTLE  316u               /* key scans (~4 s at ~79 Hz) a ready card must stay ready (GX80 nova_fs_ok) */
#define NOVA_CUST_CHUNK   32768u             /* bytes per read (32 KB; RAM item 4/5 2026-12-17: the scratch is CUBE_WORK_SIZE now, a 17^3 S5L takes 2 reads) */
#define NOVA_CUST_CUB_CAP (2u * 1024u * 1024u)

enum { NC_UNKNOWN = 0, NC_OK = 1, NC_BAD = 2, NC_MISSING = 3 };          /* entry state */
enum { NC_NAMES_INVALID = 0, NC_NAMES_READING = 1, NC_NAMES_VALID = 2 };  /* per-list names state */
enum {                                                                    /* job / entry error codes (< 0) */
    NC_E_NOCARD = -14, NC_E_ABORT = -13, NC_E_BIG = -12, NC_E_READ = -11, NC_E_OPEN = -10,
    NC_E_S5L = -100,                    /* + s5l.h code: -101 magic, -102 version, -103 grid, -104 short, -105 long, -106 CRC */
    NC_E_CUB = -200                     /* + cube.h code: -204 size (N > 33), -205 1D, -206 count, -203 no size, ... */
};

typedef struct {
    unsigned char state, n, style, pad;  /* n = grid (17 / 33) or LUT_3D_SIZE (0 = not seen in the peek) */
    short err;                           /* why it is NC_BAD */
    char title[24];                      /* printable ASCII, may be "" (the UI then shows the file name) */
} nova_cust_ent_t;

extern nova_cust_ent_t nova_cust_ent[NOVA_CUST_LISTS][NOVA_CUST_SLOTS];
extern volatile unsigned nova_cust_names_state[NOVA_CUST_LISTS];
extern unsigned char nova_cust_strength[NOVA_CUST_LISTS][NOVA_CUST_SLOTS];   /* 0..10 (x10 %), default 10 */
extern volatile unsigned nova_cust_root;                                        /* 1 = the files were found in A:\ */

int  nova_fs_take(unsigned who);         /* 1 = got the FS (who: 1 key scan NOVALUTS, 2 loader); 0 = busy, retry later */
void nova_fs_give(void);

void nova_cust_keys(int new_power_on, int jobs_allowed);         /* key scan, every scan */
int  nova_cust_names(int list);                                  /* key scan: names state; posts NAMES when invalid */
int  nova_cust_get(int list, int slot, lu8 *dst);                /* key scan: 1 table in dst (nova_look_build: Strength + tune),
                                                                  * 0 reading (job posted / running), < 0 error */
int  nova_cust_raw(int list, int slot, lu8 *dst);                /* RC7b preview: the same, but dst = the LUT at 100 % (a copy) */
int  nova_cust_busy(void);                                      /* a job is posted or running */
int  nova_cust_task_step(void);                                  /* task: 1 = made an FS call this loop */

/* UI helpers (key scan + render task; no FS). */
#define NOVA_SCREEN_CUST 3u                                       /* nova_screen value of the CUSTOM LUTS screen */
extern volatile unsigned nova_cust_names_gen;                     /* ++ whenever any names change (render dirty) */
int  nova_cust_present(int list, signed char *slots);             /* slots of files that OPENED (ok or bad), in order */
int  nova_cust_slot_of(int list, const char *name);              /* the slot of a card file name now; -1 gone, -2 names not read */
void nova_cust_fname(int list, int slot, char *out);              /* "001.S5L" / "C01.CUB" / a listed "TEALFLAT.CUB" (out >= 13) */
#ifndef NOVA_DIRLIST
#define NOVA_DIRLIST 1                                                  /* names from the A:\CUSTLUTS listing (0 = fixed slots only) */
#endif
extern volatile unsigned int nova_cust_listed, nova_cust_skipped[];
const char *nova_cust_reason(int err);                            /* short reason for a code: "damaged", "1D LUT", ... */
int  nova_cust_card_state(void);                                  /* 0 no card, 1 settling (~4 s), 2 ready */
void nova_cust_rescan(void);                                      /* key scan: names read again (guide DONE) */

/* FILM PACK state (owner 2026-12-16: only our NOVALUTS.BIN is ever read; missing / wrong -> frames 03n / 03w, no
 * on-device fallback). Probed by the loader in the task when FILMS opens (open + 8 B header + close), refined by every
 * record read (the per-record CRC in nova_read_lut_record). Reset on a card change / new power-on. */
enum { NC_PACK_UNKNOWN = 0, NC_PACK_OK = 1, NC_PACK_MISSING = 2, NC_PACK_INVALID = 3 };
extern volatile unsigned nova_pack_state;
int  nova_cust_pack(void);                                        /* key scan: the state; posts the probe while unknown */
void nova_cust_pack_set(int st);                                  /* key scan: a record read's verdict */
#endif
