/* meter.js - "Colour match on NOVAX9" for the LUT converter (2026-12-23): how closely the camera is estimated to
 * follow a LUT. Runs in the browser and in node; test_convert.mjs checks it against expect_meter in the golden vectors
 * (the same 9x9x9 table bytes, the same colour count, the statistics within 1e-9), written by the Python twin.
 *
 * colourMatch(cube, fmt, refFn = null, ycc = null) -> {table, hit, n, match, mean, p95, max, chroma, tint, grey}
 *   cube  = convert.js readCube() result (convert() returns it as .cube)
 *   fmt   = "cub" | "s5l17" | "s5l33" (the page's three outputs)
 *   refFn = a preset's model ([r, g, b] 0..1 -> [r, g, b]); null = the cube itself, applied as a desktop tool does
 *   ycc   = the S5L's own table (convert() returns it as .ycc), so it is not built twice; null = build it (delta)
 * match = 100 x hit / 4913: hit = the colours of U17 (the 17^3 sRGB grid) with CIEDE2000(reference, camera) <= X,
 *   2 = a difference you would only notice side by side. camera = the exact 9x9x9 6-bit table the GX9 holds for that
 *   output, applied as NOVAX9 models the camera: BT.601 full range, trilinear on the nodes 0, 32, .., 224, 255, the
 *   6-bit value decoded as 4v up to 56, then 224 + (v - 56) * 31 / 7. The result is an ESTIMATE made on that model,
 *   never a measurement of a camera frame.
 * grey = a black-and-white look, plain or toned: the reference has (almost) no colour (max CIELAB chroma over U17
 *   <= GREY_C), or one tint per lightness (tint <= TINT_C: sepia, selenium, split toning; owner 2026-12-23).
 *   BW_POLICY decides what the page shows for it: "hide" = no bar and no number, "show" = the bar as for any file.
 * tint = the mean distance (CIELAB a*b*) of each U17 colour of the reference from the mean tint of its L* bin (width
 *   TINT_W): about 0 for a monochrome look, toned or not, large for a colour look (meter.py tint_spread).
 * Every step keeps numpy's operation order where it decides a byte (the table); the statistics agree to ~1e-13. */
import { applyCube, buildYccTable } from "./convert.js?v=3";   /* keep the query equal to the page's convert.js import */

export const X = 2.0, GRID = 17, GREY_C = 6.0, TINT_W = 4.0, TINT_C = 4.0;   /* TINT_C: meter.py (MEASURED 2026-12-23) */
export const BW_POLICY = "hide";                                /* "hide" | "show" (owner decision 2026-12-23: hide) */
const clip = (x, lo, hi) => (x < lo ? lo : x > hi ? hi : x);
const KR = 0.299, KB = 0.114, KG = 1.0 - KR - KB;

/* the 9x9x9 6-bit table the GX9 holds, index ((iy * 9 + icb) * 9 + icr) * 3 + ch */
function table9Cub(cube) {                                      /* .CUB: the camera builds it (delta node rule) */
  const t = new Uint8Array(2187), o = [0, 0, 0];
  let w = 0;
  for (let iy = 0; iy < 9; iy++) for (let ib = 0; ib < 9; ib++) for (let ir = 0; ir < 9; ir++) {
    const Y = Math.min(255.0, 32.0 * iy), cb = Math.min(255.0, 32.0 * ib) - 128.0, cr = Math.min(255.0, 32.0 * ir) - 128.0;
    const rgb = [Y + 1.402 * cr, Y - 0.344136 * cb - 0.714136 * cr, Y + 1.772 * cb];
    const rgbc = rgb.map((x) => clip(x, 0, 255));
    applyCube(cube, rgbc[0] / 255.0, rgbc[1] / 255.0, rgbc[2] / 255.0, o);
    const r = rgb[0] + (o[0] * 255.0 - rgbc[0]), g = rgb[1] + (o[1] * 255.0 - rgbc[1]), b = rgb[2] + (o[2] * 255.0 - rgbc[2]);
    const y = KR * r + KG * g + KB * b, yc = [y, 128.0 + (b - y) / 1.772, 128.0 + (r - y) / 1.402];
    for (let c = 0; c < 3; c++) t[w++] = clip(Math.floor(yc[c] / 4.0 + 0.5), 0, 63);
  }
  return t;
}
function table9S5l(cube, n, ycc) {                              /* .S5L: our node j = its index 2j (17) / 4j (33), (v + 2) >> 2 */
  const src = ycc || buildYccTable(cube, n, false), s = n === 17 ? 2 : 4, t = new Uint8Array(2187);
  for (let iy = 0; iy < 9; iy++) for (let ib = 0; ib < 9; ib++) for (let ir = 0; ir < 9; ir++) {
    const k = ((ir * s * n + ib * s) * n + iy * s) * 3, o = ((iy * 9 + ib) * 9 + ir) * 3;   /* S5L [cr][cb][y], y fastest */
    for (let c = 0; c < 3; c++) t[o + c] = Math.min(63, (src[k + c] + 2) >> 2);
  }
  return t;
}

const code = (v) => (v <= 56 ? 4.0 * v : 224.0 + (v - 56.0) * 31.0 / 7.0);          /* 6-bit node value -> 8-bit code */
function axis(x) {                                              /* -> [node index, fraction] on 0, 32, .., 224, 255 */
  x = clip(x, 0, 255);
  const i = Math.min(Math.floor(x / 32.0), 7);
  return [i, i < 7 ? x / 32.0 - i : (x - 224.0) / 31.0];
}
function camera(tv, r8, g8, b8, out) {                          /* tv = the node codes (2187); 8-bit RGB in and out */
  const y = KR * r8 + KG * g8 + KB * b8, cb = 128.0 + (b8 - y) / 1.772, cr = 128.0 + (r8 - y) / 1.402;
  const [ia, fa] = axis(y), [ib, fb] = axis(cb), [ic, fc] = axis(cr);
  let oy = 0, ocb = 0, ocr = 0;
  for (let da = 0; da < 2; da++) for (let db = 0; db < 2; db++) for (let dc = 0; dc < 2; dc++) {
    const w = (da ? fa : 1 - fa) * (db ? fb : 1 - fb) * (dc ? fc : 1 - fc), k = (((ia + da) * 9 + (ib + db)) * 9 + (ic + dc)) * 3;
    oy += w * tv[k]; ocb += w * tv[k + 1]; ocr += w * tv[k + 2];
  }
  const cb2 = ocb - 128.0, cr2 = ocr - 128.0;
  out[0] = clip(oy + 1.402 * cr2, 0, 255); out[1] = clip(oy - 0.344136 * cb2 - 0.714136 * cr2, 0, 255); out[2] = clip(oy + 1.772 * cb2, 0, 255);
  return out;
}

/* sRGB 8-bit -> CIELAB (D65) */
const M = [[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]];
const WH = [0.95047, 1.0, 1.08883], E = (6 / 29) ** 3, K = 3 * (6 / 29) ** 2;
function lab(r8, g8, b8, out) {
  const lin = [r8, g8, b8].map((v) => { const c = clip(v / 255.0, 0, 1); return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
  const f = [0, 1, 2].map((i) => { const t = (lin[0] * M[i][0] + lin[1] * M[i][1] + lin[2] * M[i][2]) / WH[i]; return t > E ? Math.cbrt(t) : t / K + 4 / 29; });
  out[0] = 116 * f[1] - 16; out[1] = 500 * (f[0] - f[1]); out[2] = 200 * (f[1] - f[2]);
  return out;
}
const RAD = Math.PI / 180, P25 = 25.0 ** 7;
function de2000(l1, l2) {                                       /* CIEDE2000 */
  const [L1, a1, b1] = l1, [L2, a2, b2] = l2;
  const C1 = Math.hypot(a1, b1), C2 = Math.hypot(a2, b2), Cb = (C1 + C2) / 2;
  const G = 0.5 * (1 - Math.sqrt(Cb ** 7 / (Cb ** 7 + P25)));
  const a1p = (1 + G) * a1, a2p = (1 + G) * a2, C1p = Math.hypot(a1p, b1), C2p = Math.hypot(a2p, b2);
  const mod = (v) => ((v % 360) + 360) % 360;
  const h1 = mod(Math.atan2(b1, a1p) / RAD), h2 = mod(Math.atan2(b2, a2p) / RAD);
  const dL = L2 - L1, dC = C2p - C1p;
  let dh = h2 - h1; dh = dh > 180 ? dh - 360 : dh < -180 ? dh + 360 : dh; if (C1p * C2p === 0) dh = 0;
  const dH = 2 * Math.sqrt(C1p * C2p) * Math.sin(RAD * dh / 2);
  const Lb = (L1 + L2) / 2, Cbp = (C1p + C2p) / 2, hs = h1 + h2;
  let hb = Math.abs(h1 - h2) > 180 ? (hs < 360 ? hs / 2 + 180 : hs / 2 - 180) : hs / 2; if (C1p * C2p === 0) hb = hs;
  const T = 1 - 0.17 * Math.cos(RAD * (hb - 30)) + 0.24 * Math.cos(RAD * 2 * hb) + 0.32 * Math.cos(RAD * (3 * hb + 6)) - 0.20 * Math.cos(RAD * (4 * hb - 63));
  const dth = 30 * Math.exp(-(((hb - 275) / 25) ** 2)), RC = 2 * Math.sqrt(Cbp ** 7 / (Cbp ** 7 + P25));
  const SL = 1 + 0.015 * (Lb - 50) ** 2 / Math.sqrt(20 + (Lb - 50) ** 2), SC = 1 + 0.045 * Cbp, SH = 1 + 0.015 * Cbp * T;
  const RT = -Math.sin(RAD * 2 * dth) * RC;
  return Math.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH));
}

/* the mean distance (a*b*) of each colour from the mean tint of its L* bin; bins summed in U17 order (= meter.py) */
function tintSpread(L, A, B) {
  const n = L.length, bin = new Int32Array(n);
  let top = 0;
  for (let i = 0; i < n; i++) { bin[i] = Math.max(Math.floor(L[i] / TINT_W), 0); top = Math.max(top, bin[i]); }
  const cnt = new Float64Array(top + 1), sa = new Float64Array(top + 1), sb = new Float64Array(top + 1);
  for (let i = 0; i < n; i++) { cnt[bin[i]] += 1; sa[bin[i]] += A[i]; sb[bin[i]] += B[i]; }
  let s = 0;
  for (let i = 0; i < n; i++) s += Math.hypot(A[i] - sa[bin[i]] / cnt[bin[i]], B[i] - sb[bin[i]] / cnt[bin[i]]);
  return s / n;
}

export function colourMatch(cube, fmt, refFn = null, ycc = null) {
  const t6 = fmt === "cub" ? table9Cub(cube) : table9S5l(cube, fmt === "s5l33" ? 33 : 17, ycc);
  const tv = Float64Array.from(t6, code);
  const N = GRID, d = new Float64Array(N * N * N), o = [0, 0, 0], c = [0, 0, 0], la = [0, 0, 0], lb = [0, 0, 0];
  const RL = new Float64Array(N * N * N), RA = new Float64Array(N * N * N), RB = new Float64Array(N * N * N);
  let k = 0, sum = 0, hit = 0, chroma = 0;
  for (let bi = 0; bi < N; bi++) for (let gi = 0; gi < N; gi++) for (let ri = 0; ri < N; ri++) {
    const r = ri / (N - 1.0), g = gi / (N - 1.0), b = bi / (N - 1.0);
    const ref = refFn ? refFn([r, g, b]) : applyCube(cube, r, g, b, o);
    camera(tv, r * 255.0, g * 255.0, b * 255.0, c);
    lab(clip(ref[0], 0, 1) * 255.0, clip(ref[1], 0, 1) * 255.0, clip(ref[2], 0, 1) * 255.0, la);
    lab(c[0], c[1], c[2], lb);
    const e = de2000(la, lb);
    RL[k] = la[0]; RA[k] = la[1]; RB[k] = la[2];
    d[k++] = e; sum += e; if (e <= X) hit++;
    chroma = Math.max(chroma, Math.hypot(la[1], la[2]));
  }
  const tint = tintSpread(RL, RA, RB);
  d.sort();
  const p = 0.95 * (d.length - 1), lo = Math.floor(p);           /* numpy's default (linear) percentile */
  const p95 = d[lo] + (d[Math.min(lo + 1, d.length - 1)] - d[lo]) * (p - lo);
  return { table: t6, hit, n: d.length, match: (100 * hit) / d.length, mean: sum / d.length, p95, max: d[d.length - 1], chroma, tint,
           grey: chroma <= GREY_C || tint <= TINT_C };
}
/* the whole percent the page shows: 100 only when every test colour passes, never rounded up to 100 */
export const matchPct = (m) => (m.hit === m.n ? 100 : Math.min(99, Math.round(m.match)));
/* whether the page shows the bar and the number for a result (null = no result: a failed row) */
export const showMatch = (m) => !!m && !(m.grey && BW_POLICY === "hide");
