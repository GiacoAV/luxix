/* SPDX-License-Identifier: GPL-3.0-or-later
 * NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
 * Published from the NOVAX9 source tree (developer/src/recipe.c); the code below this header is unchanged. See code/colour/README.md. */
/* recipe.c - see recipe.h. Fixed point: colour values are 8-bit codes in Q4 (0..4080 nominal, may leave the range
 * between stages), chroma is signed around 0 (code 128 = 2048 in Q4). Gains / weights Q12 or Q8 as named. */
#include "recipe.h"

const unsigned char RCP_CURVE_X[RCP_ANCH] = { 0, 64, 128, 192, 255 };
const short RCP_BAND_DEG[RCP_BANDS] = { 0, 30, 60, 120, 180, 240, 270, 300 };   /* Lightroom-style band centres */

void recipe_reset(recipe_t *r)
{
    unsigned char *p = (unsigned char *)r;
    for (unsigned i = 0; i < sizeof(*r); i++) p[i] = 0;
    for (int c = 0; c < RCP_CH; c++) for (int a = 0; a < RCP_ANCH; a++) r->curve[c][a] = RCP_CURVE_X[a];
}
int recipe_curve_is_identity(const recipe_t *r, int ch)
{
    for (int a = 0; a < RCP_ANCH; a++) if (r->curve[ch][a] != RCP_CURVE_X[a]) return 0;
    return 1;
}
int recipe_is_identity(const recipe_t *r)
{
    if (r->ab || r->gm) return 0;
    for (int k = 0; k < RCP_AXES; k++) if (r->wheel[k]) return 0;
    for (int b = 0; b < RCP_BANDS; b++) if (r->hsl[b][0] || r->hsl[b][1] || r->hsl[b][2]) return 0;
    for (int c = 0; c < RCP_CH; c++) if (!recipe_curve_is_identity(r, c)) return 0;
    return 1;
}
int recipe_wb_kelvin(const recipe_t *r) { return r->ab * 100; }

/* ---- 6-bit table value <-> Q4 code (the lattice of lutc.c: 4 v up to v 56 = code 224, the last cell 31 codes wide) */
static int v_q4(int v) { return v <= 56 ? v << 6 : 3584 + ((v - 56) * 7936 / 7 >> 4); }
static int q4_v(int c)
{
    int v = c <= 3584 ? (c + 32) >> 6 : 56 + ((c - 3584) * 7 + 248) / 496;
    return v < 0 ? 0 : v > 63 ? 63 : v;
}

/* ---- context built once per apply (static: never on the key-scan stack) ---- */
static struct {
    int gr, gg, gb;                         /* WB gains Q12 */
    int cid[RCP_CH];                        /* curve channel is identity */
    short cv[RCP_CH][257];                  /* curve output Q4 at input codes 0..256 (256 = 255 + end slope) */
    int m0[RCP_CH], m4[RCP_CH];             /* end slopes Q8, for inputs outside 0..255 */
    int hue_on;                             /* any wheel / HSL value set */
} K;

/* monotone cubic (Fritsch-Carlson, harmonic-mean tangents) through the 5 anchors, sampled at every input code */
static void curve_build(const unsigned char *y, int ch)
{
    const unsigned char *x = RCP_CURVE_X;
    int d[RCP_ANCH - 1], m[RCP_ANCH];
    for (int i = 0; i < RCP_ANCH - 1; i++) d[i] = (((int)y[i + 1] - (int)y[i]) << 8) / (x[i + 1] - x[i]);   /* Q8 slope */
    m[0] = d[0]; m[RCP_ANCH - 1] = d[RCP_ANCH - 2];
    for (int i = 1; i < RCP_ANCH - 1; i++) {
        int a = d[i - 1], b = d[i];
        m[i] = (a <= 0 && b >= 0) || (a >= 0 && b <= 0) ? 0 : (2 * a * b) / (a + b);
    }
    for (int i = 0; i < RCP_ANCH - 1; i++) {
        int h = x[i + 1] - x[i];
        for (int k = x[i]; k <= x[i + 1]; k++) {
            int t = ((k - x[i]) << 8) / h, t2 = t * t >> 8, t3 = t2 * t >> 8;
            int h00 = 2 * t3 - 3 * t2 + 256, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
            int o = (int)y[i] * h00 + (int)y[i + 1] * h01 + ((h * m[i] * h10) >> 8) + ((h * m[i + 1] * h11) >> 8);
            o = (o + 8) >> 4;                                                                /* Q8 -> Q4 */
            K.cv[ch][k] = (short)(o < 0 ? 0 : o > 4080 ? 4080 : o);
        }
    }
    K.cv[ch][256] = (short)(K.cv[ch][255] + (m[RCP_ANCH - 1] >> 4));                     /* one code past the end */
    K.m0[ch] = m[0]; K.m4[ch] = m[RCP_ANCH - 1];
}
static int curve_eval(int ch, int v)                                   /* v Q4, may be outside 0..4080 */
{
    if (v < 0) return K.cv[ch][0] + (v * K.m0[ch] >> 8);
    if (v >= 4080) return K.cv[ch][255] + ((v - 4080) * K.m4[ch] >> 8);
    int i = v >> 4, f = v & 15;
    return K.cv[ch][i] + (((K.cv[ch][i + 1] - K.cv[ch][i]) * f + 8) >> 4);
}

static void ctx_build(const recipe_t *r)
{
    K.gr = 4096 + r->ab * 82 - r->gm * 31;     /* A: +2 % red, -2 % blue a step; G: +1.5 % green, -0.75 % red/blue */
    K.gb = 4096 - r->ab * 82 - r->gm * 31;
    K.gg = 4096 + r->gm * 61;
    for (int c = 0; c < RCP_CH; c++) { K.cid[c] = recipe_curve_is_identity(r, c); if (!K.cid[c]) curve_build(r->curve[c], c); }
    K.hue_on = 0;
    for (int k = 0; k < RCP_AXES; k++) if (r->wheel[k]) K.hue_on = 1;
    for (int b = 0; b < RCP_BANDS; b++) if (r->hsl[b][0] || r->hsl[b][1] || r->hsl[b][2]) K.hue_on = 1;
}

/* sin / cos Q12 of a small angle (|deg| <= 45) given in Q4 degrees: Taylor to x^5 / x^4, error < 1e-4 */
static void sincos_q12(int d16, int *s, int *c)
{
    int x = d16 * 1144 >> 8;                   /* Q12 radians: pi / 180 / 16 * 4096 = 4.468 */
    int x2 = x * x >> 12, x3 = x2 * x >> 12, x4 = x2 * x2 >> 12, x5 = x4 * x >> 12;
    *s = x - x3 / 6 + x5 / 120;
    *c = 4096 - x2 / 2 + x4 / 24;
}

static int wb_on(void) { return K.gr != 4096 || K.gg != 4096 || K.gb != 4096; }
/* WB on the INPUT side (GX80 put its WB gains before the LUT: film(WB(x))): Q4 YCbCr in place */
static void rcp_wb(int *py, int *pcb, int *pcr)
{
    int y = *py, cb = *pcb, cr = *pcr;
    int R = y + (cr * 5743 >> 12), G = y - (cb * 1410 >> 12) - (cr * 2925 >> 12), B = y + (cb * 7258 >> 12);
    R = R * K.gr >> 12; G = G * K.gg >> 12; B = B * K.gb >> 12;
    *py = (R * 19595 + G * 38470 + B * 7471) >> 16;
    *pcb = (B - *py) * 36984 >> 16;
    *pcr = (R - *py) * 46745 >> 16;
}
/* Q8 6-bit value (lut9_sample output) -> Q4 8-bit code, continuous (the lattice of v_q4) */
static int vq8_q4(int v) { return v <= 56 << 8 ? v >> 2 : 3584 + (v - (56 << 8)) * 496 / 1792; }
static int clamp_q8code(int q4) { int c = q4 << 4; return c < 0 ? 0 : c > 255 << 8 ? 255 << 8 : c; }

/* curve + hue edits on one colour (the base's OUTPUT), Q4 codes (y, cb, cr with chroma centred on 0) -> in place */
static void rcp_point(const recipe_t *r, int *py, int *pcb, int *pcr)
{
    int y = *py, cb = *pcb, cr = *pcr;
    int R = y + (cr * 5743 >> 12), G = y - (cb * 1410 >> 12) - (cr * 2925 >> 12), B = y + (cb * 7258 >> 12);
    if (!K.cid[0]) { R = curve_eval(0, R); G = curve_eval(0, G); B = curve_eval(0, B); }
    if (!K.cid[1]) R = curve_eval(1, R);
    if (!K.cid[2]) G = curve_eval(2, G);
    if (!K.cid[3]) B = curve_eval(3, B);
    if (!(K.cid[0] && K.cid[1] && K.cid[2] && K.cid[3])) {
        y  = (R * 19595 + G * 38470 + B * 7471) >> 16;
        cb = (B - y) * 36984 >> 16;
        cr = (R - y) * 46745 >> 16;
    }
    if (K.hue_on) {
        int mx = R > G ? (R > B ? R : B) : (G > B ? G : B), mn = R < G ? (R < B ? R : B) : (G < B ? G : B), C = mx - mn;
        if (C > 16) {                                          /* greys (< 1 code of chroma) have no hue */
            int h;                                             /* hexcone hue, Q4 degrees 0..5759 */
            if (mx == R) h = 960 * (G - B) / C; else if (mx == G) h = 1920 + 960 * (B - R) / C; else h = 3840 + 960 * (R - G) / C;
            if (h < 0) h += 5760; if (h >= 5760) h -= 5760;
            int dh = 0, ds = 0, dl = 0;                        /* Q8-weighted sums */
            {   int k = h / 480, f = (h - k * 480) * 256 / 480, k2 = (k + 1) % RCP_AXES;           /* wheel: 30 deg axes */
                ds += ((256 - f) * r->wheel[k] + f * r->wheel[k2]) * 10; }                       /* 10 % a step (+-5 = +-50 %) */
            {   int lo = RCP_BANDS - 1, hd = h >> 4;
                for (int b = 0; b < RCP_BANDS; b++) if (hd >= RCP_BAND_DEG[b]) lo = b;
                int hi = (lo + 1) % RCP_BANDS, c0 = RCP_BAND_DEG[lo] << 4, c1 = (hi ? RCP_BAND_DEG[hi] : 360) << 4;
                int f = (h - c0) * 256 / (c1 - c0);
                dh += (256 - f) * r->hsl[lo][0] + f * r->hsl[hi][0];
                ds += (256 - f) * r->hsl[lo][1] + f * r->hsl[hi][1];
                dl += (256 - f) * r->hsl[lo][2] + f * r->hsl[hi][2]; }
            if (dh) {                                          /* rotate (cb, cr): + = towards the next hue (red -> yellow) */
                int s, c; sincos_q12(dh >> 4, &s, &c);        /* dh Q8 deg -> Q4 deg */
                int nb = (cb * c - cr * s) >> 12, nr = (cb * s + cr * c) >> 12; cb = nb; cr = nr;
            }
            if (ds) {                                          /* chroma x (1 + ds / 100), never below grey */
                int f8 = 256 + ds / 100; if (f8 < 0) f8 = 0;
                cb = cb * f8 >> 8; cr = cr * f8 >> 8;
            }
            if (dl) y += (dl >> 8) * C * 2 / 500;             /* +-100 % = +-0.4 x the colour's chroma */
        }
    }
    *py = y; *pcb = cb; *pcr = cr;
}

void recipe_apply(const recipe_t *r, const lu8 *src, lu8 *dst)
{
    if (recipe_is_identity(r)) { if (dst != src) for (int i = 0; i < LUT9_BYTES; i++) dst[i] = src[i]; return; }
    ctx_build(r);
    int wb = wb_on();
    if (wb && src == dst) return;           /* WB samples the base: dst must not alias src (refused, payload RAM) */
    for (int i = 0, n = 0; i < LUT9_BYTES; i += 3, n++) {
        int y, cb, cr;
        if (wb) {                                              /* WB the node's INPUT, then sample the base there */
            int iy = n / 81, ib = (n / 9) % 9, ir = n % 9, o[3];
            y = (iy * 32 > 255 ? 255 : iy * 32) << 4; cb = ((ib * 32 > 255 ? 255 : ib * 32) << 4) - 2048;
            cr = ((ir * 32 > 255 ? 255 : ir * 32) << 4) - 2048;
            rcp_wb(&y, &cb, &cr);
            lut9_sample(src, clamp_q8code(y), clamp_q8code(cb + 2048), clamp_q8code(cr + 2048), o);
            y = vq8_q4(o[0]); cb = vq8_q4(o[1]) - 2048; cr = vq8_q4(o[2]) - 2048;
        } else { y = v_q4(src[i]); cb = v_q4(src[i + 1]) - 2048; cr = v_q4(src[i + 2]) - 2048; }
        rcp_point(r, &y, &cb, &cr);
        dst[i] = (lu8)q4_v(y); dst[i + 1] = (lu8)q4_v(cb + 2048); dst[i + 2] = (lu8)q4_v(cr + 2048);
    }
}

void recipe_curve_points(const recipe_t *r, int ch, unsigned char *out, int n)
{
    int id = recipe_curve_is_identity(r, ch);
    if (!id) curve_build(r->curve[ch], ch);
    for (int i = 0; i < n; i++) {
        int x = i * 4 > 255 ? 255 : i * 4, v = id ? x : (K.cv[ch][x] + 8) >> 4;
        out[i] = (unsigned char)(v < 0 ? 0 : v > 255 ? 255 : v);
    }
}

void recipe_rgb(const recipe_t *r, const lu8 *base, const int in[3], int out[3])
{
    int R = in[0] << 4, G = in[1] << 4, B = in[2] << 4;
    int y = (R * 19595 + G * 38470 + B * 7471) >> 16, cb = (B - y) * 36984 >> 16, cr = (R - y) * 46745 >> 16;
    int id = recipe_is_identity(r);
    if (!id) { ctx_build(r); if (wb_on()) rcp_wb(&y, &cb, &cr); }
    if (base) {
        int yy = (y + 8) >> 4, bb = ((cb + 2048) + 8) >> 4, rr = ((cr + 2048) + 8) >> 4, oy, ob, orr;
        yy = yy < 0 ? 0 : yy > 255 ? 255 : yy; bb = bb < 0 ? 0 : bb > 255 ? 255 : bb; rr = rr < 0 ? 0 : rr > 255 ? 255 : rr;
        lut9_apply_ycc(base, yy, bb, rr, &oy, &ob, &orr);
        y = oy << 4; cb = (ob << 4) - 2048; cr = (orr << 4) - 2048;
    }
    if (!id) rcp_point(r, &y, &cb, &cr);
    R = y + (cr * 5743 >> 12); G = y - (cb * 1410 >> 12) - (cr * 2925 >> 12); B = y + (cb * 7258 >> 12);
    int t[3] = { R, G, B };
    for (int c = 0; c < 3; c++) { int v = (t[c] + 8) >> 4; out[c] = v < 0 ? 0 : v > 255 ? 255 : v; }
}

/* ---- FINE-TUNE: GX80 feat.c tune() on the input (see recipe.h) ---- */
int tune_is_zero(const signed char t[TUNE_ROWS]) { return !t[0] && !t[1] && !t[2] && !t[3]; }
static int clamp14(int y) { return y < 0 ? 0 : y > 16384 ? 16384 : y; }
int tune_y_q14(const signed char t[TUNE_ROWS], int y)
{
    /* GX80 order and maths (feat.c tune): contrast, shadows, highlights; GX80 units = 10 x our step */
    int tc = t[TUNE_CONTRAST] * 10, ts = t[TUNE_SHADOW] * 10, th = t[TUNE_HIGHLIGHT] * 10, n;
    y = clamp14(y); n = 16384 - y;
    if (tc) { int s = ((((y - 7373) * y) >> 14) * n) >> 14; y = clamp14(y + s * tc * 2 / 50); n = 16384 - y; }   /* pivot 0.45 */
    if (ts) { int s = ((((((y * n) >> 14) * n) >> 14) * n) >> 14); y = clamp14(y + s * ts * 3 / 50); n = 16384 - y; }
    if (th) { int s = ((((((y * y) >> 14) * y) >> 14) * n) >> 14); y = clamp14(y + s * th * 3 / 50); }
    return y;
}
void tune_table(const signed char t[TUNE_ROWS], const lu8 *src, lu8 *dst)
{
    if (tune_is_zero(t)) { if (dst != src) for (int i = 0; i < LUT9_BYTES; i++) dst[i] = src[i]; return; }
    if (dst == src) return;                                            /* sampling src while writing it: refused */
    int sat = 100 + t[TUNE_SAT] * 6;                                   /* % of the input chroma */
    for (int iy = 0, i = 0; iy < 9; iy++) {
        int yq8 = iy < 8 ? (iy * 32) << 8 : 255 << 8;                  /* node input, 8-bit code in Q8 */
        int y14 = tune_y_q14(t, yq8 * 64 / 255);                       /* Q8 code -> Q14 */
        int ty = y14 * 255 / 64;                                       /* Q14 -> Q8 code (<= 4.2 M) */
        for (int ib = 0; ib < 9; ib++) for (int ir = 0; ir < 9; ir++, i += 3) {
            int c[2] = { ib < 8 ? (ib * 32) << 8 : 255 << 8, ir < 8 ? (ir * 32) << 8 : 255 << 8 }, o[3];
            for (int k = 0; k < 2; k++) { int v = (128 << 8) + (c[k] - (128 << 8)) * sat / 100; c[k] = v < 0 ? 0 : v > 255 << 8 ? 255 << 8 : v; }
            lut9_sample(src, ty, c[0], c[1], o);
            for (int k = 0; k < 3; k++) { int v = (o[k] + 128) >> 8; dst[i + k] = (lu8)(v < 0 ? 0 : v > 63 ? 63 : v); }
        }
    }
}
