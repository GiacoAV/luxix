/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/gx9/emu/recipe_host.c); the code below this header is unchanged. See code/colour/README.md. */
/* recipe_host.c - host harness for developer/src/recipe.c (driven by gx9emu_recipe.py). Commands on argv[1]:
 *   ident     identity recipe over random tables -> exact copy (prints "ok" or the first mismatch)
 *   q4        6-bit <-> Q4 round trip for v 0..63 (via an identity-anchored curve on every channel)
 *   rgb  R G B  <recipe fields...>   one colour through the recipe (identity base): prints "R G B"
 *   table <recipe fields...>          identity base -> recipe table bytes on stdout as hex (729*3)
 *   fuzz N    N random recipes over random tables: every byte 0..63, no crash (prints "ok")
 *   look ST C H S SAT <recipe fields...>   RC7b reference pipeline for gx9emu_finetune: the raw table as hex on stdin ->
 *             recipe( tune_table( lut9_strength(raw, ST*10) ) ) as hex on stdout (separate buffers, no shortcuts)
 * recipe fields: key=value pairs: ab gm wN (wheel N) hB / sB / lB (HSL band B) cC.A (curve channel C anchor A) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "recipe.h"

static unsigned rs = 12345u;
static unsigned rnd(void) { rs = rs * 1103515245u + 12345u; return rs >> 8; }

static void parse(recipe_t *r, int argc, char **argv, int from)
{
    recipe_reset(r);
    for (int i = from; i < argc; i++) {
        char k[16]; int v; const char *eq = strchr(argv[i], '=');
        if (!eq || eq - argv[i] >= 15) continue;
        memcpy(k, argv[i], eq - argv[i]); k[eq - argv[i]] = 0; v = atoi(eq + 1);
        if (!strcmp(k, "ab")) r->ab = (signed char)v;
        else if (!strcmp(k, "gm")) r->gm = (signed char)v;
        else if (k[0] == 'w') r->wheel[atoi(k + 1)] = (signed char)v;
        else if (k[0] == 'h') r->hsl[atoi(k + 1)][0] = (signed char)v;
        else if (k[0] == 's') r->hsl[atoi(k + 1)][1] = (signed char)v;
        else if (k[0] == 'l') r->hsl[atoi(k + 1)][2] = (signed char)v;
        else if (k[0] == 'c') { int c = atoi(k + 1); const char *d = strchr(k, '.'); if (d) r->curve[c][atoi(d + 1)] = (unsigned char)v; }
    }
}

int main(int argc, char **argv)
{
    if (argc < 2) return 2;
    recipe_t r; lu8 a[LUT9_BYTES], b[LUT9_BYTES];
    if (!strcmp(argv[1], "ident")) {
        recipe_reset(&r);
        for (int t = 0; t < 200; t++) {
            for (int i = 0; i < LUT9_BYTES; i++) a[i] = (lu8)(rnd() % 64);
            recipe_apply(&r, a, b);
            if (memcmp(a, b, LUT9_BYTES)) { printf("mismatch table %d\n", t); return 1; }
            memcpy(b, a, LUT9_BYTES); recipe_apply(&r, b, b);          /* in place */
            if (memcmp(a, b, LUT9_BYTES)) { printf("mismatch in place %d\n", t); return 1; }
        }
        printf("ok\n"); return 0;
    }
    if (!strcmp(argv[1], "q4")) {
        /* the whole node path (6-bit -> Q4 -> RGB -> YCbCr -> 6-bit) with only a hue edit: greys have no hue, so
         * every neutral value 0..63 must come back unchanged (the lattice round trip is exact) */
        recipe_reset(&r); r.wheel[0] = 1;
        for (int v = 0; v < 64; v++) {
            for (int i = 0; i < LUT9_BYTES; i += 3) { a[i] = (lu8)v; a[i + 1] = 32; a[i + 2] = 32; }   /* neutral */
            recipe_apply(&r, a, b);
            for (int i = 0; i < LUT9_BYTES; i++) if (a[i] != b[i]) { printf("grey v=%d byte %d: %d -> %d\n", v, i % 3, a[i], b[i]); return 1; }
        }
        printf("ok\n"); return 0;
    }
    if (!strcmp(argv[1], "rgb") && argc >= 5) {
        int in[3] = { atoi(argv[2]), atoi(argv[3]), atoi(argv[4]) }, out[3];
        parse(&r, argc, argv, 5);
        recipe_rgb(&r, 0, in, out);
        printf("%d %d %d\n", out[0], out[1], out[2]); return 0;
    }
    if (!strcmp(argv[1], "table")) {
        parse(&r, argc, argv, 2);
        lut9_identity(a); recipe_apply(&r, a, b);
        for (int i = 0; i < LUT9_BYTES; i++) printf("%02x", b[i]);
        printf("\n"); return 0;
    }
    if (!strcmp(argv[1], "inplace")) {
        for (int t = 0; t < 200; t++) {
            recipe_reset(&r); r.ab = (signed char)((int)(rnd() % 19) - 9); r.gm = (signed char)((int)(rnd() % 19) - 9);
            r.hsl[rnd() % 8][1] = (signed char)((int)(rnd() % 201) - 100); r.curve[0][2] = (unsigned char)(100 + rnd() % 60);
            for (int i = 0; i < LUT9_BYTES; i++) a[i] = (lu8)(rnd() % 64);
            memcpy(b, a, LUT9_BYTES); recipe_apply(&r, a, a);
            if (r.ab || r.gm) { if (memcmp(a, b, LUT9_BYTES)) { printf("aliased WB call not refused %d\n", t); return 1; } }
            else { lu8 c[LUT9_BYTES]; recipe_apply(&r, b, c); if (memcmp(a, c, LUT9_BYTES)) { printf("in-place differs %d\n", t); return 1; } }
        }
        printf("ok\n"); return 0;
    }
    if (!strcmp(argv[1], "tune")) {
        /* FINE-TUNE vectors: (1) zero tune = exact copy, also aliased; (2) a non-zero aliased call is refused;
         * (3) identity base: the neutral axis stays monotone for all 11^3 tone combinations (and black / white
         * anchored); (4) saturation: the chroma of a saturated node scales by ~6 % a step, greys stay grey */
        signed char t[TUNE_ROWS] = { 0, 0, 0, 0 };
        for (int k = 0; k < 200; k++) {
            for (int i = 0; i < LUT9_BYTES; i++) a[i] = (lu8)(rnd() % 64);
            tune_table(t, a, b); if (memcmp(a, b, LUT9_BYTES)) { printf("zero tune differs %d\n", k); return 1; }
            memcpy(b, a, LUT9_BYTES); tune_table(t, b, b); if (memcmp(a, b, LUT9_BYTES)) { printf("zero tune aliased differs %d\n", k); return 1; }
        }
        t[0] = 3; memcpy(b, a, LUT9_BYTES); tune_table(t, b, b);
        if (memcmp(a, b, LUT9_BYTES)) { printf("aliased non-zero tune not refused\n"); return 1; }
        lut9_identity(a);
        for (int c = -5; c <= 5; c++) for (int h = -5; h <= 5; h++) for (int s = -5; s <= 5; s++) {
            signed char u[TUNE_ROWS] = { (signed char)c, (signed char)h, (signed char)s, 0 };
            tune_table(u, a, b);
            int prev = -1;
            for (int iy = 0; iy < 9; iy++) { int v = b[((iy * 9 + 4) * 9 + 4) * 3]; if (v < prev) { printf("not monotone c=%d h=%d s=%d node %d\n", c, h, s, iy); return 1; } prev = v; }
            if (b[((0 * 9 + 4) * 9 + 4) * 3] != 0 || b[((8 * 9 + 4) * 9 + 4) * 3] != 63) { printf("black/white moved c=%d h=%d s=%d\n", c, h, s); return 1; }
            for (int i = 0; i < LUT9_BYTES; i++) if (b[i] > 63) { printf("out of range\n"); return 1; }
            for (int y = 0; y <= 16384; y += 64) { int q = tune_y_q14(u, y); if (q < 0 || q > 16384) { printf("tune_y_q14 out of 0..16384 c=%d h=%d s=%d y=%d: %d\n", c, h, s, y, q); return 1; } }
        }
        for (int s = -5; s <= 5; s++) {
            signed char u[TUNE_ROWS] = { 0, 0, 0, (signed char)s };
            tune_table(u, a, b);
            int n = ((4 * 9 + 6) * 9 + 4) * 3, g = ((4 * 9 + 4) * 9 + 4) * 3;   /* Cb node 6 (code 192), Cr centre */
            int want = 32 * 100 + (a[n + 1] - 32) * (100 + 6 * s), got = b[n + 1] * 100;   /* Cb in 6-bit, x100 */
            if (abs(got - want) > 100) { printf("sat step %d: Cb %d want %d.%02d\n", s, b[n + 1], want / 100, want % 100); return 1; }
            if (b[g + 1] != 32 || b[g + 2] != 32) { printf("grey tinted at sat %d\n", s); return 1; }
        }
        printf("ok\n"); return 0;
    }
    if (!strcmp(argv[1], "look") && argc >= 7) {
        static char hx[LUT9_BYTES * 2 + 8]; lu8 c[LUT9_BYTES];
        if (!fgets(hx, sizeof hx, stdin) || strlen(hx) < LUT9_BYTES * 2) { printf("bad input\n"); return 1; }
        for (int i = 0; i < LUT9_BYTES; i++) { unsigned v; sscanf(hx + 2 * i, "%2x", &v); a[i] = (lu8)v; }
        signed char t[TUNE_ROWS] = { (signed char)atoi(argv[3]), (signed char)atoi(argv[4]), (signed char)atoi(argv[5]), (signed char)atoi(argv[6]) };
        parse(&r, argc, argv, 7);
        lut9_strength(a, b, atoi(argv[2]) * 10);
        tune_table(t, b, c);
        recipe_apply(&r, c, a);
        for (int i = 0; i < LUT9_BYTES; i++) printf("%02x", a[i]);
        printf("\n"); return 0;
    }
    if (!strcmp(argv[1], "fuzz") && argc >= 3) {
        int n = atoi(argv[2]);
        for (int t = 0; t < n; t++) {
            recipe_reset(&r);
            r.ab = (signed char)((int)(rnd() % 19) - 9); r.gm = (signed char)((int)(rnd() % 19) - 9);
            for (int k = 0; k < RCP_AXES; k++) r.wheel[k] = (signed char)((int)(rnd() % (2 * RCP_WHEEL_MAX + 1)) - RCP_WHEEL_MAX);   /* the editor's whole range (RC7c: +-5) */
            for (int k = 0; k < RCP_BANDS; k++) { r.hsl[k][0] = (signed char)((int)(rnd() % 61) - 30);
                r.hsl[k][1] = (signed char)((int)(rnd() % 201) - 100); r.hsl[k][2] = (signed char)((int)(rnd() % 201) - 100); }
            for (int c = 0; c < RCP_CH; c++) for (int k = 0; k < RCP_ANCH; k++) r.curve[c][k] = (unsigned char)(rnd() % 256);
            for (int i = 0; i < LUT9_BYTES; i++) a[i] = (lu8)(rnd() % 64);
            recipe_apply(&r, a, b);
            for (int i = 0; i < LUT9_BYTES; i++) if (b[i] > 63) { printf("out of range %d\n", t); return 1; }
        }
        printf("ok\n"); return 0;
    }
    return 2;
}
