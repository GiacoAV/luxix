/* convert.js - NOVAX9 custom LUT converter (client-side, no upload). A byte-exact JavaScript version of developer/tools/novalut/s5l.py
 * (bake / cub) + cube2gx3.read_cube / apply_cube. Every arithmetic step keeps numpy's operation order so the float64
 * results - and the output bytes - match the Python tool (checked by test_convert.mjs against vectors.json).
 *
 * Outputs for the GX9 (NOVAX9 0.3.0, A:\CUSTLUTS):
 *   CUB  - the .cube itself with its TITLE line set to the full name, saved under an 8.3 name (TEALFLAT.CUB)
 *   S5L  - Luminol's S5L1 container (17^3 or 33^3), "delta" (default, = the camera's .CUB path) or "clip" (= Luminol)
 * The 8.3 name rule is a SHARED CONTRACT with s5l.py name83 and the camera's listing (nova_cust.c nc_ls_cb).
 *
 * SLOT_MAP below is a data table from LumiMod/Luminol tools/bake_s5l.py (BEEF9_SLOT_OFF), used under the MIT License:
 *   MIT License - Copyright (c) 2026 LumiMod
 *   Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
 *   documentation files (the "Software"), to deal in the Software without restriction, including without limitation
 *   the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
 *   permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright
 *   notice and this permission notice shall be included in all copies or substantial portions of the Software.
 *   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
 */
export const MAGIC = 0x314C3553, VERSION = 1, F_LV = 1, F_17 = 2, F_33 = 4, HDR = 64, LV_SIZE = 2944;
export const CUB_MAX_N = 33, CUB_MAX_BYTES = 2 * 1024 * 1024, S5L_SLOTS = 16, CUB_SLOTS = 16;
export const STYLE_TAGS = ["", "VLOG", "STD", "NAT", "VIVD", "LCLASN", "FLAT", "LAND", "PORT", "MONO", "LMONO", "LMONOD",
  "LMONOS", "CNED2", "CNEV2", "709L", "2100HLG"];
const STYLE_ALIASES = { "V-LOG": 1, "V_LOG": 1, "STANDARD": 2, "NATURAL": 3, "VIVID": 4, "SCENERY": 7, "LANDSCAPE": 7,
  "PORTRAIT": 8, "LIKE709": 15, "HLG": 16, "2100HLGF": 16 };
const SLOT_MAP = [
0,125,1,126,2,127,3,128,96,405,505,406,506,407,507,408,508,485,16,141,17,142,18,143,19,144,100,
421,521,422,522,423,523,424,524,489,32,157,33,158,34,159,35,160,104,437,537,438,538,439,539,440,540,493,
48,173,49,174,50,175,51,176,108,453,553,454,554,455,555,456,556,497,64,189,65,190,66,191,67,192,116,
225,325,226,326,227,327,228,328,305,585,665,586,666,587,667,588,668,649,241,341,242,342,243,343,244,344,309,
601,681,602,682,603,683,604,684,653,257,357,258,358,259,359,260,360,313,617,697,618,698,619,699,620,700,657,
273,373,274,374,275,375,276,376,317,633,713,634,714,635,715,636,716,661,289,389,290,390,291,391,292,392,321,
4,129,5,130,6,131,7,132,97,409,509,410,510,411,511,412,512,486,20,145,21,146,22,147,23,148,101,
425,525,426,526,427,527,428,528,490,36,161,37,162,38,163,39,164,105,441,541,442,542,443,543,444,544,494,
52,177,53,178,54,179,55,180,109,457,557,458,558,459,559,460,560,498,68,193,69,194,70,195,71,196,117,
229,329,230,330,231,331,232,332,306,589,669,590,670,591,671,592,672,650,245,345,246,346,247,347,248,348,310,
605,685,606,686,607,687,608,688,654,261,361,262,362,263,363,264,364,314,621,701,622,702,623,703,624,704,658,
277,377,278,378,279,379,280,380,318,637,717,638,718,639,719,640,720,662,293,393,294,394,295,395,296,396,322,
8,133,9,134,10,135,11,136,98,413,513,414,514,415,515,416,516,487,24,149,25,150,26,151,27,152,102,
429,529,430,530,431,531,432,532,491,40,165,41,166,42,167,43,168,106,445,545,446,546,447,547,448,548,495,
56,181,57,182,58,183,59,184,110,461,561,462,562,463,563,464,564,499,72,197,73,198,74,199,75,200,118,
233,333,234,334,235,335,236,336,307,593,673,594,674,595,675,596,676,651,249,349,250,350,251,351,252,352,311,
609,689,610,690,611,691,612,692,655,265,365,266,366,267,367,268,368,315,625,705,626,706,627,707,628,708,659,
281,381,282,382,283,383,284,384,319,641,721,642,722,643,723,644,724,663,297,397,298,398,299,399,300,400,323,
12,137,13,138,14,139,15,140,99,417,517,418,518,419,519,420,520,488,28,153,29,154,30,155,31,156,103,
433,533,434,534,435,535,436,536,492,44,169,45,170,46,171,47,172,107,449,549,450,550,451,551,452,552,496,
60,185,61,186,62,187,63,188,111,465,565,466,566,467,567,468,568,500,76,201,77,202,78,203,79,204,119,
237,337,238,338,239,339,240,340,308,597,677,598,678,599,679,600,680,652,253,353,254,354,255,355,256,356,312,
613,693,614,694,615,695,616,696,656,269,369,270,370,271,371,272,372,316,629,709,630,710,631,711,632,712,660,
285,385,286,386,287,387,288,388,320,645,725,646,726,647,727,648,728,664,301,401,302,402,303,403,304,404,324,
80,205,81,206,82,207,83,208,120,469,569,470,570,471,571,472,572,501,84,209,85,210,86,211,87,212,121,
473,573,474,574,475,575,476,576,502,88,213,89,214,90,215,91,216,122,477,577,478,578,479,579,480,580,503,
92,217,93,218,94,219,95,220,123,481,581,482,582,483,583,484,584,504,112,221,113,222,114,223,115,224,124
];

export class ConvertError extends Error {}

/* ---------------------------------------------------------------- small helpers ---------------------------------- */
const clip = (x, lo, hi) => (x < lo ? lo : x > hi ? hi : x);
function roundHalfEven(x) {                                   /* numpy np.round (rint): halves go to the even neighbour */
  const r = Math.round(x);
  if (Math.abs(x - Math.trunc(x)) === 0.5) return 2 * Math.round(x / 2);
  return r;
}
const NUM = /^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/;     /* strict: no hex, no inf/nan, no empty string */
function num(t) { if (!NUM.test(t)) return NaN; return Number(t); }
let CRC_T = null;
export function crc32(bytes) {
  if (!CRC_T) { CRC_T = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; CRC_T[n] = c >>> 0; } }
  let c = 0xFFFFFFFF;
  for (let i = 0; i < bytes.length; i++) c = CRC_T[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xFFFFFFFF) >>> 0;
}
const utf8 = (s) => new TextEncoder().encode(s);
export function truncateUtf8(text, maxBytes = 23) {
  const out = []; let n = 0;
  for (const ch of text) { const b = utf8(ch); if (n + b.length > maxBytes) break; out.push(...b); n += b.length; }
  return Uint8Array.from(out);
}
export function styleCode(token) {
  const t = (token || "").trim().toUpperCase();
  if (!t || t === "NONE" || t === "ANY") return 0;
  const i = STYLE_TAGS.indexOf(t); if (i >= 0) return i;
  if (t in STYLE_ALIASES) return STYLE_ALIASES[t];
  throw new ConvertError("unknown photo style tag " + token);
}
const PY_LINES = /\r\n|[\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]/;   /* Python str.splitlines() */

/* ---------------------------------------------------------------- titles and names -------------------------------- */
const GENERIC = /^\s*(generated|created|exported|made|written)\s+(by|with|from|in|using)\b/i;
export const isGenericTitle = (t) => !t || !t.trim() || GENERIC.test(t);
export function fileStem(name) {                               /* os.path.splitext(os.path.basename(name))[0] */
  const b = name.replace(/^.*[\\/]/, "");
  let lead = 0; while (lead < b.length && b[lead] === ".") lead++;
  const i = b.lastIndexOf(".");
  return i > lead ? b.slice(0, i) : b;
}
export function displayTitle(metaTitle, fileName) {
  if (!isGenericTitle(metaTitle)) return metaTitle.trim();
  return fileStem(fileName);
}
const RESERVED = new Set(["CON", "PRN", "AUX", "NUL", ...[1, 2, 3, 4, 5, 6, 7, 8, 9].flatMap((i) => ["COM" + i, "LPT" + i])]);
export function name83(full, used) {                           /* = s5l.py name83 (shared contract) */
  let base = (full || "").normalize("NFKD").replace(/[^\x00-\x7f]/g, "").toUpperCase().replace(/[^A-Z0-9]/g, "");
  if (!base) base = "LUT";
  let stem = base.slice(0, 8);
  if (RESERVED.has(stem)) stem = (stem + "X").slice(0, 8);
  let k = 1;
  while (used.has(stem)) {
    if (k > 99) throw new ConvertError("more than 99 names start with " + base.slice(0, 6));
    stem = base.slice(0, 6) + String(k).padStart(2, "0"); k++;
  }
  used.add(stem);
  return stem;
}

/* ---------------------------------------------------------------- .cube source ------------------------------------ */
export function cubeMeta(bytes) {                              /* = s5l.py cube_meta (first 64 KB) */
  const text = new TextDecoder("utf-8").decode(bytes.subarray(0, 65536));
  let title = null, style = 0, n = null, oneD = false;
  for (const line of text.split(PY_LINES)) {
    const s = line.replace(/^\ufeff+/, "").trim();
    const u = s.toUpperCase();
    if (u.startsWith("#LUMIXPHOTOSTYLE")) {
      const parts = s.split(/\s+/);
      if (parts.length >= 2) { try { style = styleCode(parts[1]); } catch (e) { style = 0; } }
      continue;
    }
    if (!s || s.startsWith("#")) continue;
    if (u.startsWith("TITLE")) {
      const t = s.slice(5).trim();
      title = t.length >= 2 && t[0] === '"' && t[t.length - 1] === '"' ? t.slice(1, -1) : t;
    } else if (u.startsWith("LUT_3D_SIZE")) {
      const v = parseInt(s.split(/\s+/)[1], 10); if (!Number.isFinite(v)) throw new ConvertError("bad LUT_3D_SIZE"); n = v;
    } else if (u.startsWith("LUT_1D_SIZE")) oneD = true;
    else if ("0123456789-+.".includes(s[0])) break;
  }
  return { title, style, n, oneD, size: bytes.length };
}
export function readCube(bytes) {                              /* = cube2gx3.read_cube; data in file order [b][g][r] */
  const text = new TextDecoder("utf-8").decode(bytes);
  let size = null; const dmin = [0, 0, 0], dmax = [1, 1, 1]; const data = [];
  for (const line of text.split(/\r\n|\n|\r/)) {
    const s = line.trim();
    if (!s || s.startsWith("#")) continue;
    const t = s.split(/\s+/); const k = t[0].toUpperCase();
    if (k === "LUT_3D_SIZE") { size = parseInt(t[1], 10); continue; }
    if (k === "DOMAIN_MIN") { for (let c = 0; c < 3; c++) dmin[c] = num(t[1 + c]); continue; }
    if (k === "DOMAIN_MAX") { for (let c = 0; c < 3; c++) dmax[c] = num(t[1 + c]); continue; }
    if (k === "TITLE" || k === "LUT_1D_SIZE" || k === "LUT_3D_INPUT_RANGE" || k === "LUT_1D_INPUT_RANGE") {
      if (k.startsWith("LUT_1D")) throw new ConvertError("1D LUTs are not supported");
      if (k === "LUT_3D_INPUT_RANGE") { const a = num(t[1]), b = num(t[2]); dmin.fill(a); dmax.fill(b); }
      continue;
    }
    if (t.length < 3) { if (t.every((x) => NUM.test(x))) throw new ConvertError("a data line with fewer than 3 numbers"); continue; }
    const a = num(t[0]), b = num(t[1]), c = num(t[2]);
    if (Number.isNaN(a) || Number.isNaN(b) || Number.isNaN(c)) continue;   /* Python: float() raises -> skip */
    data.push(a, b, c);
  }
  if (size === null || !Number.isFinite(size)) throw new ConvertError("no LUT_3D_SIZE");
  if (data.length !== size ** 3 * 3) throw new ConvertError("expected " + size ** 3 + " entries, got " + data.length / 3);
  if ([...dmin, ...dmax].some((v) => !Number.isFinite(v))) throw new ConvertError("bad DOMAIN line");
  if (size < 2) throw new ConvertError(size + "-point LUT - a LUT needs at least 2 points");
  if ([0, 1, 2].some((c) => !(dmax[c] > dmin[c]))) throw new ConvertError("DOMAIN_MAX must be greater than DOMAIN_MIN");   /* = the camera's cube.c (CUBE_E_DOMAIN) */
  return { n: size, data: Float64Array.from(data), dmin, dmax };
}

/* ---------------------------------------------------------------- samplers ---------------------------------------- */
export function applyCube(cube, r01, g01, b01, out) {           /* = cube2gx3.apply_cube (trilinear), out[3] 0..1; meter.js uses it too */
  const n = cube.n, d = cube.data, x = [r01, g01, b01], i0 = [0, 0, 0], f = [0, 0, 0];
  for (let c = 0; c < 3; c++) {
    let v = (x[c] - cube.dmin[c]) / (cube.dmax[c] - cube.dmin[c]);
    v = clip(v, 0.0, 1.0) * (n - 1);
    i0[c] = Math.min(Math.floor(v), n - 2); f[c] = v - i0[c];
  }
  const [r0, g0, b0] = i0, fr = f[0], fg = f[1], fb = f[2];
  const at = (db, dg, dr, ch) => d[(((b0 + db) * n + (g0 + dg)) * n + (r0 + dr)) * 3 + ch];
  for (let ch = 0; ch < 3; ch++) {
    const c00 = at(0, 0, 0, ch) * (1 - fr) + at(0, 0, 1, ch) * fr;
    const c01 = at(0, 1, 0, ch) * (1 - fr) + at(0, 1, 1, ch) * fr;
    const c10 = at(1, 0, 0, ch) * (1 - fr) + at(1, 0, 1, ch) * fr;
    const c11 = at(1, 1, 0, ch) * (1 - fr) + at(1, 1, 1, ch) * fr;
    const c0 = c00 * (1 - fg) + c01 * fg;
    const c1 = c10 * (1 - fg) + c11 * fg;
    out[ch] = c0 * (1 - fb) + c1 * fb;
  }
  return out;
}
function tetra(n, d, r01, g01, b01, out) {                     /* = s5l.py _tetra on a clipped table, out[3] 0..1 */
  const x = [clip(r01, 0.0, 1.0) * (n - 1), clip(g01, 0.0, 1.0) * (n - 1), clip(b01, 0.0, 1.0) * (n - 1)];
  const i = x.map((v) => Math.min(Math.floor(v), n - 2));
  const dr = x[0] - i[0], dg = x[1] - i[1], db = x[2] - i[2];
  const ri = i[0], gi = i[1], bi = i[2];
  const at = (ob, og, or_, ch) => d[(((bi + ob) * n + (gi + og)) * n + (ri + or_)) * 3 + ch];
  let p1, p2, w1, w2, w3;
  if (dr >= dg && dg >= db) { p1 = [0, 0, 1]; p2 = [0, 1, 1]; w1 = dr; w2 = dg; w3 = db; }
  else if (dr >= dg && dg < db && dr >= db) { p1 = [0, 0, 1]; p2 = [1, 0, 1]; w1 = dr; w2 = db; w3 = dg; }
  else if (dr >= dg && dg < db && dr < db) { p1 = [1, 0, 0]; p2 = [1, 0, 1]; w1 = db; w2 = dr; w3 = dg; }
  else if (dr < dg && db > dg) { p1 = [1, 0, 0]; p2 = [1, 1, 0]; w1 = db; w2 = dg; w3 = dr; }
  else if (dr < dg && db <= dg && db > dr) { p1 = [0, 1, 0]; p2 = [1, 1, 0]; w1 = dg; w2 = db; w3 = dr; }
  else { p1 = [0, 1, 0]; p2 = [0, 1, 1]; w1 = dg; w2 = dr; w3 = db; }
  for (let ch = 0; ch < 3; ch++) {
    const c0 = at(0, 0, 0, ch), c7 = at(1, 1, 1, ch), c1 = at(p1[0], p1[1], p1[2], ch), c2 = at(p2[0], p2[1], p2[2], ch);
    const v = c0 + (c1 - c0) * w1 + (c2 - c1) * w2 + (c7 - c2) * w3;
    out[ch] = clip(v, 0.0, 1.0);
  }
  return out;
}
const allclose = (a, b) => a.every((v, k) => Math.abs(v - b[k]) <= 1e-8 + 1e-5 * Math.abs(b[k]));
function clipTable(cube) {                                     /* np.clip(cube, 0, 1) then _domain_remap */
  const n = cube.n, d = cube.data.map((v) => clip(v, 0, 1));
  if (allclose(cube.dmin, [0, 0, 0]) && allclose(cube.dmax, [1, 1, 1])) return d;
  const out = new Float64Array(d.length), o = [0, 0, 0], mn = cube.dmin, mx = cube.dmax;
  for (let b = 0; b < n; b++) for (let g = 0; g < n; g++) for (let r = 0; r < n; r++) {
    const R = r / (n - 1), G = g / (n - 1), B = b / (n - 1);
    tetra(n, d, (R - mn[0]) / (mx[0] - mn[0]), (G - mn[1]) / (mx[1] - mn[1]), (B - mn[2]) / (mx[2] - mn[2]), o);
    const k = ((b * n + g) * n + r) * 3; out[k] = o[0]; out[k + 1] = o[1]; out[k + 2] = o[2];
  }
  return out;
}

/* ---------------------------------------------------------------- tables ------------------------------------------ */
const KR = 0.299, KB = 0.114, KG = 1.0 - KR - KB;
export function buildYccTable(cube, n, useClip) {               /* -> Uint8Array n^3*3, [cr][cb][y] y fastest */
  const step = n === 17 ? 16 : 8, v = [];
  for (let k = 0; k < n; k++) v.push(Math.min(k * step, 255));
  const out = new Uint8Array(n * n * n * 3), o = [0, 0, 0];
  const ct = useClip ? clipTable(cube) : null;
  let w = 0;
  for (let icr = 0; icr < n; icr++) for (let icb = 0; icb < n; icb++) for (let iy = 0; iy < n; iy++) {
    const Y = v[iy], CB = v[icb], CR = v[icr];
    if (!useClip) {
      const cb = CB - 128.0, cr = CR - 128.0;
      const rgb = [Y + 1.402 * cr, Y - 0.344136 * cb - 0.714136 * cr, Y + 1.772 * cb];
      const rgbc = rgb.map((x) => clip(x, 0, 255));
      applyCube(cube, rgbc[0] / 255.0, rgbc[1] / 255.0, rgbc[2] / 255.0, o);
      const r = rgb[0] + (o[0] * 255.0 - rgbc[0]), g = rgb[1] + (o[1] * 255.0 - rgbc[1]), b = rgb[2] + (o[2] * 255.0 - rgbc[2]);
      const y = KR * r + KG * g + KB * b;
      const yc = [y, 128.0 + (b - y) / 1.772, 128.0 + (r - y) / 1.402];
      for (let c = 0; c < 3; c++) out[w++] = clip(Math.floor(yc[c] + 0.5), 0, 255);
    } else {
      const cb = CB - 128.0, cr = CR - 128.0;
      tetra(n === 0 ? 0 : cube.n, ct, clip((Y + 1.402 * cr) / 255.0, 0.0, 1.0),
            clip((Y - 0.344136 * cb - 0.714136 * cr) / 255.0, 0.0, 1.0), clip((Y + 1.772 * cb) / 255.0, 0.0, 1.0), o);
      const r = o[0] * 255.0, g = o[1] * 255.0, b = o[2] * 255.0;
      out[w++] = clip(roundHalfEven(0.299 * r + 0.587 * g + 0.114 * b), 0, 255);
      out[w++] = clip(roundHalfEven(-0.168736 * r - 0.331264 * g + 0.5 * b), -128, 127) + 128;
      out[w++] = clip(roundHalfEven(0.5 * r - 0.418688 * g - 0.081312 * b), -128, 127) + 128;
    }
  }
  return out;
}
export function buildLvBlock(cube, useClip) {                  /* the S5 live-view 0xBEEF block, 2944 B */
  const words = new Uint16Array(LV_SIZE / 2); words[0] = 0xBEEF; words[1] = 1;
  const ct = useClip ? clipTable(cube) : null, o = [0, 0, 0];
  for (let b = 0; b < 9; b++) for (let g = 0; g < 9; g++) for (let r = 0; r < 9; r++) {
    const R = r / 8.0, G = g / 8.0, B = b / 8.0;
    if (useClip) tetra(cube.n, ct, R, G, B, o);
    else { applyCube(cube, R, G, B, o); for (let c = 0; c < 3; c++) o[c] = clip(o[c], 0, 1); }
    const r6 = clip(roundHalfEven(o[0] * 63.0), 0, 63), g6 = clip(roundHalfEven(o[1] * 63.0), 0, 63), b6 = clip(roundHalfEven(o[2] * 63.0), 0, 63);
    const slot = SLOT_MAP[b * 81 + g * 9 + r];
    words[2 + slot * 2] = (r6 & 0x3F) | ((b6 & 0x3F) << 6) | ((g6 & 0x0F) << 12);
    words[2 + slot * 2 + 1] = (g6 >> 4) & 0x03;
  }
  const out = new Uint8Array(LV_SIZE), dv = new DataView(out.buffer);
  for (let k = 0; k < words.length; k++) dv.setUint16(k * 2, words[k], true);
  return out;
}
export function pack(ycc, lv, title, style, n) {               /* = s5l.py pack */
  if (n !== 17 && n !== 33) throw new ConvertError("grid must be 17 or 33");
  const cells = n * n * n, body = new Uint8Array(LV_SIZE + cells * 4);
  body.set(lv, 0);
  const dv = new DataView(body.buffer);
  for (let k = 0; k < cells; k++) dv.setUint32(LV_SIZE + k * 4, ycc[k * 3] | (ycc[k * 3 + 1] << 8) | (ycc[k * 3 + 2] << 16), true);
  const out = new Uint8Array(HDR + body.length), h = new DataView(out.buffer);
  h.setUint32(0, MAGIC, true); h.setUint32(4, VERSION, true); h.setUint32(8, F_LV | (n === 17 ? F_17 : F_33), true);
  h.setUint32(12, crc32(body), true);
  out.set(truncateUtf8(title || "", 23), 0x10);
  out[0x3F] = style & 0xff;
  out.set(body, HDR);
  return out;
}

/* ---------------------------------------------------------------- .cube retitle (bytes) ---------------------------- */
const isSp = (c) => c === 0x20 || (c >= 0x09 && c <= 0x0d);
function bstrip(a) { let i = 0, j = a.length; while (i < j && isSp(a[i])) i++; while (j > i && isSp(a[j - 1])) j--; return a.subarray(i, j); }
function concat(parts) { let n = 0; for (const p of parts) n += p.length; const o = new Uint8Array(n); let k = 0; for (const p of parts) { o.set(p, k); k += p.length; } return o; }
export function retitleCube(raw, title) {                      /* = s5l.py retitle_cube: only the TITLE line changes */
  const t = title.replace(/"/g, "'");
  const lines = []; let s0 = 0;
  for (let i = 0; i < raw.length; i++) if (raw[i] === 0x0a) { lines.push(raw.subarray(s0, i)); s0 = i + 1; }
  lines.push(raw.subarray(s0));
  for (let i = 0; i < Math.min(lines.length, 4096); i++) {
    const ln = lines[i]; let a = 0;
    while (a < ln.length && (ln[a] === 0xef || ln[a] === 0xbb || ln[a] === 0xbf)) a++;   /* bytes.lstrip(b'\xef\xbb\xbf') */
    const s = bstrip(ln.subarray(a));
    const head = String.fromCharCode(...s.subarray(0, 5)).toUpperCase();
    if (head === "TITLE") {
      const eol = ln.length && ln[ln.length - 1] === 0x0d ? Uint8Array.of(0x0d) : new Uint8Array(0);
      const parts = []; for (let k = 0; k < lines.length; k++) { if (k) parts.push(Uint8Array.of(0x0a)); parts.push(k === i ? concat([utf8('TITLE "' + t + '"'), eol]) : lines[k]); }
      return concat(parts);
    }
    if (s.length && s[0] !== 0x23 && s[0] !== 0x54 && s[0] !== 0x4c && s[0] !== 0x44) break;   /* not '#', 'T', 'L', 'D' */
  }
  let crlf = false; for (let i = 0; i + 1 < Math.min(raw.length, 4096); i++) if (raw[i] === 0x0d && raw[i + 1] === 0x0a) { crlf = true; break; }
  return concat([utf8('TITLE "' + t + '"'), crlf ? Uint8Array.of(0x0d, 0x0a) : Uint8Array.of(0x0a), raw]);
}

/* ---------------------------------------------------------------- the converter ------------------------------------ */
export function checkCub(bytes, meta) {                        /* = s5l.py check_cub; returns the parsed cube */
  if (meta.size > CUB_MAX_BYTES) throw new ConvertError(meta.size + " bytes is over the 2 MiB camera limit");
  if (meta.oneD) throw new ConvertError("1D LUTs are not supported");
  if (meta.n === null) throw new ConvertError("no LUT_3D_SIZE line");
  if (!(meta.n >= 2 && meta.n <= CUB_MAX_N)) throw new ConvertError(meta.n + "-point LUT - use 33 points or bake it to S5L");
  return readCube(bytes);
}
/* convert(bytes, fileName, {format: "cub" | "s5l", size: 17 | 33, clip: false, title: optional full name, used: Set})
 * -> {name: "TEALFLAT.CUB", bytes, title, n, style, warnings[], cube, ycc}
 *    cube = the parsed source (readCube), ycc = the S5L's own table (null for .CUB): meter.js reads both, so nothing
 *    is parsed or built twice */
export function convert(bytes, fileName, opt = {}) {
  const format = opt.format || "cub", used = opt.used || new Set();
  const meta = cubeMeta(bytes);
  const title = (opt.title && opt.title.trim()) || displayTitle(meta.title, fileName);
  const warnings = [];
  if (/[^\x20-\x7e]/.test(title)) warnings.push("non-ascii");                 /* the camera shows these as '?' */
  if (utf8(title).length > 23) warnings.push("long-title");                     /* cut to 23 bytes on the camera */
  let out, ext, cube, ycc = null;
  if (format === "cub") {
    cube = checkCub(bytes, meta);
    out = title !== (meta.title || "").trim() ? retitleCube(bytes, title) : bytes;
    ext = ".CUB";
    if (cubeMeta(out.subarray(0, 512)).title !== title.replace(/"/g, "'")) warnings.push("title-not-in-first-512");
  } else {
    if (meta.oneD) throw new ConvertError("1D / shaper LUTs are not supported");
    const n = opt.size === 33 ? 33 : 17;
    cube = readCube(bytes); ycc = buildYccTable(cube, n, !!opt.clip);
    out = pack(ycc, buildLvBlock(cube, !!opt.clip), title, meta.style, n);
    ext = ".S5L";
  }
  return { name: name83(title, used) + ext, bytes: out, title, n: meta.n, style: meta.style, warnings, cube, ycc };
}
