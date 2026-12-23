/* NOVAX9 web converter - Lightroom / Camera Raw presets (.xmp, .lrtemplate) -> an APPROXIMATE .cube.
   A port of tools/novalut/lr.py (the reference; golden vectors keep the two in step). Adobe does not publish the
   maths behind its sliders, so this is a model of what each control is meant to do, not Lightroom itself: the
   result is close, never exact. Spatial tools (clarity, texture, dehaze, grain, vignette, sharpening, noise
   reduction, lens corrections) and embedded profile tables cannot be a colour LUT; they come back as warnings.
   The cube then goes through the normal .cube conversion (convert.js). Runs in the browser and in node. */

export class PresetError extends Error {}
export const CUBE_N = 33, MAX_PRESET_BYTES = 8 * 1024 * 1024;

const mod = (a, n) => ((a % n) + n) % n;                        /* Python % (floor) */
const clip = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const INT = /^[+-]?\d+$/, FLT = /^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/;

function scalar(s) {                                            /* = lr._scalar */
  if (typeof s !== "string") return s;
  const t = s.trim(), l = t.toLowerCase();
  if (l === "true" || l === "false") return l === "true";
  if (INT.test(t) || FLT.test(t)) return Number(t);
  return t;
}
const isNum = (v) => typeof v === "number";
function num(S, key, def = 0) {                                 /* = lr._num */
  let v = S.has(key) ? S.get(key) : def;
  if (typeof v === "boolean") return v ? 1 : 0;
  if (isNum(v)) return v;
  v = typeof v === "string" ? scalar(v) : v;
  if (typeof v === "boolean") return v ? 1 : 0;                 /* Python: bool is an int -> float(True) = 1.0 */
  return isNum(v) ? v : def;
}
function truthy(v) {                                            /* = lr._truthy */
  if (typeof v === "string") v = scalar(v);
  return !!v && v !== 0 && v !== "" && v !== "False" && v !== "false";
}
function curvePoints(v) {                                       /* = lr._curve_points -> [[x, y], ...] or null */
  if (v === undefined || v === null) return null;
  if (v instanceof Map) v = [...v.keys()].filter((k) => Number.isInteger(k)).sort((a, b) => a - b).map((k) => v.get(k));
  const flat = [];
  for (const item of Array.isArray(v) ? v : [v]) {
    if (typeof item === "string") { for (const x of item.trim().split(/[,\s]+/)) if (x) { if (!FLT.test(x) && !INT.test(x)) return null; flat.push(Number(x)); } }
    else if (isNum(item) || typeof item === "boolean") flat.push(+item);
    else return null;                                           /* a list of mask / gradient tables is not a curve */
  }
  if (flat.length < 4 || flat.length % 2) return null;
  const p = []; for (let i = 0; i < flat.length; i += 2) p.push([flat[i], flat[i + 1]]);
  return p;
}

/* ---------------------------------------------------------------- .lrtemplate (Lua table constructor) */
const LUA = /(\s+)|(--\[(=*)\[[\s\S]*?\]\3\]|--[^\n]*)|(\[(=*)\[[\s\S]*?\]\5\])|("(?:[^"\\\n]|\\[\s\S])*"|'(?:[^'\\\n]|\\[\s\S])*')|(0[xX][0-9a-fA-F]+|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|([{}=,;\[\]\-+])/y;
const ESC = { n: "\n", t: "\t", r: "\r", "\\": "\\", '"': '"', "'": "'", "\n": "\n", a: "\x07", b: "\b", f: "\f", v: "\v" };
function luaUnescape(body) {
  let out = "", i = 0;
  while (i < body.length) {
    const c = body[i];
    if (c === "\\" && i + 1 < body.length) {
      const n = body[i + 1];
      if (/[0-9]/.test(n)) { const m = /^\d{1,3}/.exec(body.slice(i + 1))[0]; out += String.fromCharCode(parseInt(m, 10) & 0xff); i += 1 + m.length; continue; }
      out += n in ESC ? ESC[n] : n; i += 2; continue;
    }
    out += c; i++;
  }
  return out;
}
function luaTokens(text) {
  const toks = []; let pos = 0;
  while (pos < text.length) {
    LUA.lastIndex = pos; const m = LUA.exec(text);
    if (!m) throw new PresetError(`lrtemplate: unexpected character ${JSON.stringify(text[pos])} at line ${text.slice(0, pos).split("\n").length}`);
    pos = LUA.lastIndex;
    if (m[1] !== undefined || m[2] !== undefined) continue;
    if (m[4] !== undefined) { const n = m[5].length + 2; let body = m[4].slice(n, -n); if (body.startsWith("\n")) body = body.slice(1); toks.push(["str", body]); }
    else if (m[6] !== undefined) toks.push(["str", luaUnescape(m[6].slice(1, -1))]);
    else if (m[7] !== undefined) toks.push(["num", /^0[xX]/.test(m[7]) ? parseInt(m[7], 16) : Number(m[7])]);
    else if (m[8] !== undefined) toks.push(["name", m[8]]);
    else toks.push(["op", m[9]]);
  }
  return toks;
}
class LuaParser {
  constructor(t) { this.t = t; this.i = 0; }
  peek(k = 0) { const j = this.i + k; return j < this.t.length ? this.t[j] : ["eof", null]; }
  take(kind, val) {
    const tok = this.peek();
    if ((kind && tok[0] !== kind) || (val !== undefined && tok[1] !== val)) throw new PresetError(`lrtemplate: expected ${val || kind}, got ${JSON.stringify(tok[1])}`);
    this.i++; return tok;
  }
  value() {
    const [k, v] = this.peek();
    if (k === "op" && v === "{") return this.table();
    if (k === "op" && (v === "-" || v === "+")) { this.i++; const [, v2] = this.take("num"); return v === "-" ? -v2 : v2; }
    if (k === "num" || k === "str") { this.i++; return v; }
    if (k === "name") {
      this.i++;
      if (v === "true") return true; if (v === "false") return false; if (v === "nil") return null;
      if (v === "ZSTR" || v === "LOC") { let s = this.value(); if (typeof s === "string" && s.startsWith("$$$/") && s.includes("=")) s = s.slice(s.indexOf("=") + 1); return s; }
      return v;
    }
    throw new PresetError(`lrtemplate: unexpected token ${JSON.stringify(v)}`);
  }
  table() {                                                    /* keyed -> Map (insertion order, as a Python dict); list -> Array */
    this.take("op", "{");
    const keyed = new Map(), pos = [];
    for (;;) {
      let [k, v] = this.peek();
      if (k === "op" && v === "}") { this.i++; break; }
      if (k === "eof") throw new PresetError("lrtemplate: unterminated table");
      const nx = this.peek(1);
      if (k === "name" && nx[0] === "op" && nx[1] === "=") { this.i += 2; keyed.set(v, this.value()); }
      else if (k === "op" && v === "[") { this.i++; const key = this.value(); this.take("op", "]"); this.take("op", "="); keyed.set(key, this.value()); }
      else pos.push(this.value());
      [k, v] = this.peek();
      if (k === "op" && (v === "," || v === ";")) this.i++;
      else if (!(k === "op" && v === "}")) throw new PresetError(`lrtemplate: expected "," or "}", got ${JSON.stringify(v)}`);
    }
    if (keyed.size && pos.length) { pos.forEach((x, n) => { if (!keyed.has(n + 1)) keyed.set(n + 1, x); }); return keyed; }
    return keyed.size ? keyed : pos;
  }
}
function findKey(obj, key) {
  if (obj instanceof Map) {
    if (obj.has(key)) return obj.get(key);
    for (const v of obj.values()) { const r = findKey(v, key); if (r !== null && r !== undefined) return r; }
  } else if (Array.isArray(obj)) {
    for (const v of obj) { const r = findKey(v, key); if (r !== null && r !== undefined) return r; }
  }
  return null;
}
export function parseLrtemplate(text) {                         /* = lr.parse_lrtemplate_text -> [settings Map, title|null] */
  const p = new LuaParser(luaTokens(text));
  while (p.peek()[0] !== "eof" && !(p.peek()[0] === "op" && p.peek()[1] === "{")) p.i++;
  if (p.peek()[0] === "eof") throw new PresetError("lrtemplate: no table found");
  const root = p.table();
  const settings = findKey(root, "settings");
  if (!(settings instanceof Map) || !settings.size) throw new PresetError('lrtemplate: no "settings = { ... }" block found');
  let title = root instanceof Map ? root.get("title") : null;
  if (typeof title !== "string") title = findKey(root, "title");
  if (typeof title === "string" && title.startsWith("$$$/") && title.includes("=")) title = title.slice(title.indexOf("=") + 1);
  const clean = new Map();
  for (const [k, v] of settings) if (typeof k === "string") clean.set(k, v);
  return [clean, typeof title === "string" && title.trim() ? title : null];
}

/* ---------------------------------------------------------------- .xmp (a small, strict XML reader; no DTD) */
const NS = { x: "adobe:ns:meta/", rdf: "http://www.w3.org/1999/02/22-rdf-syntax-ns#", crs: "http://ns.adobe.com/camera-raw-settings/1.0/",
  dc: "http://purl.org/dc/elements/1.1/", xmp: "http://ns.adobe.com/xap/1.0/", tiff: "http://ns.adobe.com/tiff/1.0/",
  exif: "http://ns.adobe.com/exif/1.0/", photoshop: "http://ns.adobe.com/photoshop/1.0/", xml: "http://www.w3.org/XML/1998/namespace" };
const RDF = NS.rdf, CRS = NS.crs;
const ENT = { lt: "<", gt: ">", amp: "&", quot: '"', apos: "'" };
function unent(s) {
  return s.replace(/&(#x[0-9a-fA-F]+|#[0-9]+|[A-Za-z]+);|&/g, (m, e) => {
    if (e === undefined) throw new PresetError("xmp: not well-formed XML (a bare &)");
    if (e[0] === "#") { const c = e[1] === "x" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10); return String.fromCodePoint(c); }
    if (!(e in ENT)) throw new PresetError(`xmp: not well-formed XML (undefined entity &${e};)`);
    return ENT[e];
  });
}
function parseXml(text) {                                       /* -> root {ns, local, attrs:[[ns, local, value]], kids, text} */
  const NAME = /[A-Za-z_][\w.:-]*/y;
  let i = 0, root = null; const stack = [], scopes = [{ ...NS }];
  const fail = (why) => { throw new PresetError(`xmp: not well-formed XML (${why})`); };
  const resolve = (qn, scope, isAttr) => {
    const c = qn.indexOf(":");
    if (c < 0) return [isAttr ? "" : scope[""] || "", qn];
    const pfx = qn.slice(0, c);
    if (!(pfx in scope)) fail(`unbound prefix ${pfx}`);
    return [scope[pfx], qn.slice(c + 1)];
  };
  while (i < text.length) {
    const lt = text.indexOf("<", i);
    const chunk = lt < 0 ? text.slice(i) : text.slice(i, lt);
    if (chunk) {
      if (stack.length) { const top = stack[stack.length - 1]; if (!top.kids.length) top.text += unent(chunk); }
      else if (chunk.trim()) fail("text outside the root element");
    }
    if (lt < 0) break;
    i = lt;
    if (text.startsWith("<?", i)) { const e = text.indexOf("?>", i); if (e < 0) fail("unclosed <?"); i = e + 2; continue; }
    if (text.startsWith("<!--", i)) { const e = text.indexOf("-->", i); if (e < 0) fail("unclosed comment"); i = e + 3; continue; }
    if (text.startsWith("<![CDATA[", i)) {
      const e = text.indexOf("]]>", i); if (e < 0 || !stack.length) fail("bad CDATA");
      const top = stack[stack.length - 1]; if (!top.kids.length) top.text += text.slice(i + 9, e); i = e + 3; continue;
    }
    if (text.startsWith("<!", i)) fail("declaration");
    if (text.startsWith("</", i)) {
      NAME.lastIndex = i + 2; const m = NAME.exec(text); if (!m) fail("bad end tag");
      i = NAME.lastIndex; while (/\s/.test(text[i] || "")) i++;
      if (text[i] !== ">") fail("bad end tag"); i++;
      const el = stack.pop(); scopes.pop();
      if (!el || el.qn !== m[0]) fail(`mismatched tag ${m[0]}`);
      continue;
    }
    NAME.lastIndex = i + 1; const m = NAME.exec(text); if (!m) fail("bad tag");
    i = NAME.lastIndex;
    const raw = [];
    for (;;) {
      const ws = /\s*/y; ws.lastIndex = i; ws.exec(text); const had = ws.lastIndex > i; i = ws.lastIndex;
      if (text.startsWith("/>", i) || text[i] === ">") break;
      if (!had) fail("attribute without a space");
      NAME.lastIndex = i; const a = NAME.exec(text); if (!a) fail("bad attribute");
      i = NAME.lastIndex; const eq = /\s*=\s*/y; eq.lastIndex = i; if (!eq.exec(text)) fail("attribute without a value"); i = eq.lastIndex;
      const q = text[i]; if (q !== '"' && q !== "'") fail("unquoted attribute");
      const e = text.indexOf(q, i + 1); if (e < 0) fail("unclosed attribute");
      const val = text.slice(i + 1, e); if (val.includes("<")) fail("< in an attribute");
      raw.push([a[0], unent(val)]); i = e + 1;
    }
    const selfClose = text.startsWith("/>", i); i += selfClose ? 2 : 1;
    const scope = { ...scopes[scopes.length - 1] };
    for (const [n, v] of raw) { if (n === "xmlns") scope[""] = v; else if (n.startsWith("xmlns:")) scope[n.slice(6)] = v; }
    const seen = new Set(), attrs = [];
    for (const [n, v] of raw) {
      if (n === "xmlns" || n.startsWith("xmlns:")) continue;
      const [ns, local] = resolve(n, scope, true);
      const id = ns + "}" + local; if (seen.has(id)) fail("duplicate attribute"); seen.add(id);
      attrs.push([ns, local, v]);
    }
    const [ns, local] = resolve(m[0], scope, false);
    const el = { qn: m[0], ns, local, attrs, kids: [], text: "" };
    if (stack.length) stack[stack.length - 1].kids.push(el);
    else if (root) fail("junk after the document element");
    else root = el;
    if (!selfClose) { stack.push(el); scopes.push(scope); }
  }
  if (stack.length) fail("unclosed element");
  if (!root) fail("no element found");
  return root;
}
const is = (el, ns, local) => el.ns === ns && el.local === local;
const attr = (el, ns, local) => { const a = el.attrs.find((x) => x[0] === ns && x[1] === local); return a ? a[2] : null; };
function* iter(el, ns, local) { if (is(el, ns, local)) yield el; for (const k of el.kids) yield* iter(k, ns, local); }
function xmpValue(el) {                                         /* = lr._xmp_value */
  for (const coll of ["Seq", "Bag"]) {
    const c = el.kids.find((k) => is(k, RDF, coll));
    if (c) return c.kids.filter((li) => is(li, RDF, "li")).map((li) => li.text.trim());
  }
  const a = el.kids.find((k) => is(k, RDF, "Alt"));
  if (a) {
    const lis = a.kids.filter((li) => is(li, RDF, "li"));
    for (const li of lis) if (attr(li, NS.xml, "lang") === "x-default") return li.text.trim();
    return lis.length ? lis[0].text.trim() : "";
  }
  const d = el.kids.find((k) => is(k, RDF, "Description"));
  if (d) return xmpDesc(d);
  if (attr(el, RDF, "parseType") === "Resource" || el.kids.length) return xmpDesc(el);
  return scalar(el.text);
}
function xmpDesc(desc) {
  const out = new Map();
  for (const [ns, local, v] of desc.attrs) if (ns === CRS) out.set(local, scalar(v));
  for (const ch of desc.kids) if (ch.ns === CRS) out.set(ch.local, xmpValue(ch));
  return out;
}
export function parseXmp(text) {                                /* = lr.parse_xmp_text -> [settings Map, name|null] */
  if (text.includes("<!ENTITY") || text.includes("<!DOCTYPE")) throw new PresetError("xmp: DOCTYPE / ENTITY declarations are not allowed in a preset");
  const root = parseXml(text);
  const settings = new Map(), descs = [];
  for (const rdf of [...(is(root, RDF, "RDF") ? [root] : []), ...iter(root, RDF, "RDF")])
    for (const d of rdf.kids) if (is(d, RDF, "Description") && !descs.includes(d)) descs.push(d);
  if (!descs.length) { const f = iter(root, RDF, "Description").next().value; if (f) descs.push(f); }
  for (const d of descs) for (const [k, v] of xmpDesc(d)) settings.set(k, v);   /* dict.update keeps a key's first place */
  if (!settings.size) throw new PresetError("xmp: no Camera Raw (crs:) settings found");
  let name = settings.has("Name") ? settings.get("Name") : null; settings.delete("Name");
  if (name instanceof Map) name = null;
  return [settings, typeof name === "string" && name.trim() ? name.trim() : null];
}

/* ---------------------------------------------------------------- the model (= lr.py, same order of operations) */
const LUMA = [0.299, 0.587, 0.114], LUMA709 = [0.2126, 0.7152, 0.0722];
const BANDS = ["Red", "Orange", "Yellow", "Green", "Aqua", "Blue", "Purple", "Magenta"];
const CEN = [0, 30, 60, 120, 180, 240, 270, 300, 360];
const TONE = ["Exposure2012", "Contrast2012", "Highlights2012", "Shadows2012", "Whites2012", "Blacks2012", "ParametricShadows",
  "ParametricDarks", "ParametricLights", "ParametricHighlights", "ParametricShadowSplit", "ParametricMidtoneSplit",
  "ParametricHighlightSplit", "ToneCurvePV2012", "ToneCurvePV2012Red", "ToneCurvePV2012Green", "ToneCurvePV2012Blue"];
const GRADE = ["SplitToningShadowHue", "SplitToningShadowSaturation", "SplitToningHighlightHue", "SplitToningHighlightSaturation",
  "SplitToningBalance", "ColorGradeBlending", "ColorGradeBalance",
  ...["Shadow", "Midtone", "Highlight", "Global"].flatMap((z) => ["Hue", "Sat", "Lum"].map((p) => `ColorGrade${z}${p}`))];
const SUPPORTED = new Set([...TONE, ...GRADE, "IncrementalTemperature", "IncrementalTint", "Saturation", "Vibrance", "ConvertToGrayscale",
  ...["Hue", "Saturation", "Luminance"].flatMap((p) => BANDS.map((b) => `${p}Adjustment${b}`)), ...BANDS.map((b) => `GrayMixer${b}`)]);
const META = new Set(`ProcessVersion Version PresetType UUID SupportsAmount SupportsAmount2 SupportsColor SupportsMonochrome
SupportsHighDynamicRange SupportsNormalDynamicRange SupportsSceneReferred SupportsOutputReferred CameraModelRestriction
Copyright ContactInfo Group Name ShortName SortName Description HasSettings ToneCurveName ToneCurveName2012
AlreadyApplied Cluster WhiteBalance RawFileName HasCrop OverrideLookVignette AutoTone AutoWhiteVersion
CompatibleVersion RequiresRGBTables Amount PresetType ToneMapStrength ConvertToGrayscaleSet LookTable
MaskGroupBasedCorrections GrainSeed CameraProfileDigest`.split(/\s+/));
const SPATIAL = ["Clarity", "Texture", "Dehaze", "Grain", "PostCropVignette", "VignetteAmount", "VignetteMidpoint", "Sharpness", "Sharpen",
  "LuminanceSmoothing", "LuminanceNoise", "ColorNoiseReduction", "Lens", "AutoLateralCA", "Defringe", "Perspective", "Upright", "Crop",
  "ChromaticAberration", "CircularGradient", "GradientBased", "PaintBased", "Retouch", "RedEye", "Enhance", "Vignette"];
const DEFAULTS = { ParametricShadowSplit: 25, ParametricMidtoneSplit: 50, ParametricHighlightSplit: 75, ColorGradeBlending: 50, SharpenRadius: 1,
  SharpenDetail: 25, SharpenEdgeMasking: 0, LuminanceNoiseReductionDetail: 50, LuminanceNoiseReductionContrast: 0, ColorNoiseReductionDetail: 50,
  ColorNoiseReductionSmoothness: 50, GrainSize: 25, GrainFrequency: 50, PostCropVignetteMidpoint: 50, PostCropVignetteFeather: 50,
  PostCropVignetteRoundness: 0, PostCropVignetteStyle: 1, PostCropVignetteHighlightContrast: 0, VignetteMidpoint: 50, CropRight: 1, CropBottom: 1,
  CropLeft: 0, CropTop: 0, PerspectiveScale: 100, PerspectiveUpright: 0, LensManualDistortionAmount: 0, DefringePurpleHueLo: 30,
  DefringePurpleHueHi: 70, DefringeGreenHueLo: 40, DefringeGreenHueHi: 60, LensProfileDistortionScale: 100, LensProfileVignettingScale: 100,
  LensProfileChromaticAberrationScale: 100, UprightCenterNormX: 0.5, UprightCenterNormY: 0.5, UprightFocalLength35mm: 35, UprightPreview: 0,
  UprightTransformCount: 6, UprightCenterMode: 0, UprightFocalMode: 0, UprightVersion: 151388160, PerspectiveAspect: 0, PerspectiveX: 0,
  PerspectiveY: 0, Sharpness: 0 };
function isDefault(key, v) {                                    /* = lr._is_default */
  if (v === null || v === undefined) return true;
  if (typeof v === "boolean") return !v;
  if (isNum(v)) return v === (key in DEFAULTS ? DEFAULTS[key] : 0);
  if (typeof v === "string") { const s = scalar(v); return isNum(s) || typeof s === "boolean" ? isDefault(key, s) : true; }
  if (Array.isArray(v)) {
    const p = v.length ? curvePoints(v) : null;
    if (p && p.length === 2 && p[0][0] === 0 && p[0][1] === 0 && p[1][0] === 255 && p[1][1] === 255) return true;
    return v.length === 0;
  }
  if (v instanceof Map) return v.size === 0;
  return false;
}
export function warningCodes(S) {                               /* = lr.warning_codes -> [[code, key], ...] */
  const out = [], unknown = [];
  const keys = [...S.keys()].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  for (const k of keys) {
    const v = S.get(k);
    if (SUPPORTED.has(k) || META.has(k)) continue;
    if (k === "Temperature" || k === "Tint") { if (!isDefault("", v)) out.push(["abs-wb", k]); continue; }
    if (["Look", "RGBTable", "RGBTables", "Table"].includes(k)) { out.push(["table", k]); continue; }
    if (k === "CameraProfile") { if (typeof v === "string" && v.trim() && !["Embedded", "Adobe Standard"].includes(v.trim())) out.push(["profile", k]); continue; }
    if (SPATIAL.some((p) => k.startsWith(p))) { if (!isDefault(k, v)) out.push(["spatial", k]); continue; }
    if (!isDefault(k, v)) unknown.push(["unknown", k]);
  }
  out.push(...unknown);
  if (truthy(S.get("ConvertToGrayscale")) && ["Hue", "Saturation", "Luminance"].some((p) => BANDS.some((b) => num(S, `${p}Adjustment${b}`))))
    out.push(["bw-hsl", ""]);
  return out;
}

function hermite(xs, ys) {                                      /* = lr.monotone_hermite */
  const o = xs.map((x, i) => [x, ys[i], i]).sort((a, b) => a[0] - b[0] || a[2] - b[2]);
  const x = [], y = [];
  o.forEach(([a, b], i) => { if (i === 0 || a - o[i - 1][0] > 1e-9) { x.push(a); y.push(b); } });
  const k = x.length;
  if (k < 2) return k ? () => y[0] : (v) => v;
  const d = []; for (let i = 0; i < k - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
  const m = new Array(k); m[0] = d[0]; m[k - 1] = d[k - 2];
  for (let i = 1; i < k - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < k - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], bb = m[i + 1] / d[i], t = a * a + bb * bb;
    if (t > 9) { const s = 3 / Math.sqrt(t); m[i] = s * a * d[i]; m[i + 1] = s * bb * d[i]; }
  }
  return (v) => {
    if (v < x[0]) return y[0]; if (v > x[k - 1]) return y[k - 1];
    let lo = 0, hi = k; while (lo < hi) { const mid = (lo + hi) >> 1; if (x[mid] <= v) lo = mid + 1; else hi = mid; }
    const i = clip(lo - 1, 0, k - 2), h = x[i + 1] - x[i], t = (v - x[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}
const smoothstep = (e0, e1, x) => { const t = clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t); };
const bump = (x, c, hw) => 0.5 + 0.5 * Math.cos(Math.PI * clip((x - c) / hw, -1, 1));

function toneCurves(S, n = 1024) {                              /* = lr.tone_curves -> [grid, [r, g, b]] */
  const step = 1 / (n - 1), x = new Float64Array(n), env = new Float64Array(n);
  for (let i = 0; i < n; i++) x[i] = i * step; x[n - 1] = 1;
  let y = Float64Array.from(x);
  for (let i = 0; i < n; i++) env[i] = smoothstep(0, 0.04, x[i]) * smoothstep(0, 0.04, 1 - x[i]);
  const c = num(S, "Contrast2012") / 100;
  for (let i = 0; i < n; i++) y[i] = y[i] - c * 0.06 * Math.sin(2 * Math.PI * y[i]);
  const zones = [["Blacks2012", 0.08, 0.10, 0.08], ["Shadows2012", 0.27, 0.25, 0.12], ["Highlights2012", 0.73, 0.25, 0.12], ["Whites2012", 0.92, 0.10, 0.08]];
  let d = new Float64Array(n);
  for (const [key, cen, hw, amp] of zones) { const a = num(S, key) / 100; if (a) for (let i = 0; i < n; i++) d[i] += a * amp * bump(y[i], cen, hw); }
  for (let i = 0; i < n; i++) y[i] = y[i] + d[i] * env[i];
  const sp = [num(S, "ParametricShadowSplit", 25) / 100, num(S, "ParametricMidtoneSplit", 50) / 100, num(S, "ParametricHighlightSplit", 75) / 100]
    .sort((a, b) => a - b).map((v) => clip(v, 0.02, 0.98));
  const edges = [0, sp[0], sp[1], sp[2], 1];
  d = new Float64Array(n);
  ["ParametricShadows", "ParametricDarks", "ParametricLights", "ParametricHighlights"].forEach((key, r) => {
    const a = num(S, key) / 100;
    if (a) { const lo = edges[r], hi = edges[r + 1], cc = (lo + hi) / 2, hw = Math.max(hi - lo, 0.05); for (let i = 0; i < n; i++) d[i] += a * 0.12 * bump(y[i], cc, hw); }
  });
  let run = -Infinity;
  for (let i = 0; i < n; i++) { const v = clip(y[i] + d[i] * env[i], 0, 1); run = Math.max(run, v); y[i] = run; }
  const p = curvePoints(S.get("ToneCurvePV2012"));
  if (p) { const f = hermite(p.map((q) => q[0] / 255), p.map((q) => q[1] / 255)); for (let i = 0; i < n; i++) y[i] = clip(f(y[i]), 0, 1); }
  const chans = ["Red", "Green", "Blue"].map((ch) => {
    const pc = curvePoints(S.get("ToneCurvePV2012" + ch));
    if (!pc) return y;
    const f = hermite(pc.map((q) => q[0] / 255), pc.map((q) => q[1] / 255));
    return y.map((v) => clip(f(v), 0, 1));
  });
  return [x, chans];
}
function interp(v, xp, fp) {                                    /* = np.interp on a sorted grid */
  const n = xp.length;
  if (v <= xp[0]) return fp[0]; if (v >= xp[n - 1]) return fp[n - 1];
  let lo = 0, hi = n; while (lo < hi) { const mid = (lo + hi) >> 1; if (xp[mid] <= v) lo = mid + 1; else hi = mid; }
  const j = lo - 1;
  return (fp[j + 1] - fp[j]) / (xp[j + 1] - xp[j]) * (v - xp[j]) + fp[j];
}
const luma = (r, g, b) => r * LUMA[0] + g * LUMA[1] + b * LUMA[2];
function hsvHueSat(r, g, b) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), c = mx - mn, safe = c > 1e-12 ? c : 1;
  let h = (mx === r ? mod((g - b) / safe, 6) : mx === g ? (b - r) / safe + 2 : (r - g) / safe + 4) * 60;
  if (!(c > 1e-12)) h = 0;
  return [mod(h, 360), mx > 1e-12 ? c / mx : 0];
}
function bandWeights(h) {                                       /* -> 8 weights */
  h = mod(h, 360);
  let lo = 0, hi = CEN.length; while (lo < hi) { const mid = (lo + hi) >> 1; if (CEN[mid] <= h) lo = mid + 1; else hi = mid; }
  const i = clip(lo - 1, 0, 7), t = (h - CEN[i]) / (CEN[i + 1] - CEN[i]), a = 0.5 + 0.5 * Math.cos(Math.PI * t);
  const w = [0, 0, 0, 0, 0, 0, 0, 0]; w[i] = a; w[(i + 1) % 8] += 1 - a;
  return w;
}
function chromaDir(hDeg) {
  const h = mod(hDeg, 360) / 60, x = 1 - Math.abs(mod(h, 2) - 1), i = Math.floor(h) % 6;
  const c = [[1, x, 0], [x, 1, 0], [0, 1, x], [0, x, 1], [x, 0, 1], [1, 0, x]][i];
  const l = luma(c[0], c[1], c[2]), d = c.map((v) => v - l), m = Math.max(Math.max(...d.map(Math.abs)), 1e-9);
  return d.map((v) => v / m);
}
const toLin = (c) => { c = clip(c, 0, 1); return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const toSrgb = (l) => { l = clip(l, 0, 1); return l <= 0.0031308 ? l * 12.92 : 1.055 * l ** (1 / 2.4) - 0.055; };

export function buildModel(S) {                                 /* = lr.build_model -> fn([r, g, b]) -> [r, g, b] */
  const temp = num(S, "IncrementalTemperature") / 100, tint = num(S, "IncrementalTint") / 100, ev = num(S, "Exposure2012");
  let gains = [2 ** (0.5 * temp), 2 ** (-0.4 * tint), 2 ** (-0.5 * temp)];
  const gl = gains[0] * LUMA709[0] + gains[1] * LUMA709[1] + gains[2] * LUMA709[2];
  gains = gains.map((v) => v / gl * 2 ** ev);
  const linStage = !!(temp || tint || ev);
  const [grid, chans] = toneCurves(S);
  const hsl = ["Hue", "Saturation", "Luminance"].map((p) => BANDS.map((b) => num(S, `${p}Adjustment${b}`) / 100));
  const gray = truthy(S.get("ConvertToGrayscale"));
  const mixer = BANDS.map((b) => num(S, `GrayMixer${b}`) / 100);
  const sat = num(S, "Saturation") / 100, vib = num(S, "Vibrance") / 100;
  const pick = (keys, def = 0) => { for (const k of keys) if (S.has(k)) return num(S, k, def); return def; };
  const zones = [];
  for (const [z, legacy] of [["Shadow", "SplitToningShadow"], ["Highlight", "SplitToningHighlight"], ["Midtone", null], ["Global", null]]) {
    const hue = pick([`ColorGrade${z}Hue`, ...(legacy ? [`${legacy}Hue`] : [])]);
    const sa = pick([`ColorGrade${z}Sat`, ...(legacy ? [`${legacy}Saturation`] : [])]) / 100;
    const lu = pick([`ColorGrade${z}Lum`]) / 100;
    zones.push([z, hue, sa, lu, sa ? chromaDir(hue) : null]);
  }
  const balance = pick(["ColorGradeBalance", "SplitToningBalance"]) / 100, blending = pick(["ColorGradeBlending"], 50) / 100;
  const grading = zones.some(([, , sa, lu]) => sa || lu);
  const anyHsl = hsl.some((r) => r.some((v) => v)), anyHue = hsl[0].some((v) => v), anyMix = mixer.some((v) => v);
  const SK = 0.8, SK1 = 1 - SK, U = 1 / Math.sqrt(3), P = clip(0.5 - 0.25 * balance, 0.1, 0.9), EXPO = Math.log(0.5) / Math.log(P), G = 1 + (0.5 - blending) * 1.6;
  return ([r, g, b]) => {
    r = clip(r, 0, 1); g = clip(g, 0, 1); b = clip(b, 0, 1);
    if (linStage) {
      const sh = (v) => (v > SK ? SK + SK1 * (1 - Math.exp(-(v - SK) / SK1)) : v);
      r = toSrgb(sh(toLin(r) * gains[0])); g = toSrgb(sh(toLin(g) * gains[1])); b = toSrgb(sh(toLin(b) * gains[2]));
    }
    r = interp(r, grid, chans[0]); g = interp(g, grid, chans[1]); b = interp(b, grid, chans[2]);
    if (!gray && anyHsl) {
      const [h, s] = hsvHueSat(r, g, b), w = bandWeights(h);
      let dh = 0, ks = 0, kl = 0;
      for (let i = 0; i < 8; i++) { dh += w[i] * hsl[0][i]; ks += w[i] * hsl[1][i]; kl += w[i] * hsl[2][i]; }
      dh *= 30; ks = clip(1 + ks, 0, 2); kl = 1 + kl * 0.5 * s;
      if (anyHue) {                                             /* rotate about the grey axis (Rodrigues) */
        const th = dh * Math.PI / 180, co = Math.cos(th), si = Math.sin(th);
        const cx = U * b - U * g, cy = U * r - U * b, cz = U * g - U * r, dot = r * U + g * U + b * U;
        const k = U * dot * (1 - co);
        [r, g, b] = [r * co + cx * si + k, g * co + cy * si + k, b * co + cz * si + k];
      }
      const y = luma(r, g, b);
      r = clip((y + (r - y) * ks) * kl, 0, 1); g = clip((y + (g - y) * ks) * kl, 0, 1); b = clip((y + (b - y) * ks) * kl, 0, 1);
    }
    if (gray) {
      const [h, s] = hsvHueSat(r, g, b);
      let y = luma(r, g, b);
      if (anyMix) { const w = bandWeights(h); let m = 0; for (let i = 0; i < 8; i++) m += w[i] * mixer[i]; y = y * (1 + m * 0.6 * s); }
      r = g = b = clip(y, 0, 1);
    }
    if (grading) {
      const L = luma(r, g, b);
      let t = clip(L, 1e-6, 1) ** EXPO; t = clip(0.5 + (t - 0.5) * G, 0, 1);
      const wz = { Shadow: (1 - t) ** 2, Midtone: 2 * t * (1 - t), Highlight: t ** 2, Global: 1 };
      const env = clip(L * (1 - L) * 6, 0, 1);
      let ar = 0, ag = 0, ab = 0;
      for (const [z, , sa, lu, dir] of zones) {
        if (sa) { const k = wz[z] * sa * 0.30 * env; ar += k * dir[0]; ag += k * dir[1]; ab += k * dir[2]; }
        if (lu) { const k = wz[z] * lu * 0.15 * env; ar += k; ag += k; ab += k; }
      }
      r = clip(r + ar, 0, 1); g = clip(g + ag, 0, 1); b = clip(b + ab, 0, 1);
    }
    if (sat || vib) {
      const y = luma(r, g, b);
      let k = 1 + sat;
      if (vib) {
        const [h, s] = hsvHueSat(r, g, b);
        const skin = Math.exp(-(((mod(h - 25 + 180, 360) - 180) / 20) ** 2));
        k = k * (1 + vib * (1 - s) ** 1.5 * (1 - 0.5 * skin));
      }
      r = y + (r - y) * k; g = y + (g - y) * k; b = y + (b - y) * k;
    }
    return [clip(r, 0, 1), clip(g, 0, 1), clip(b, 0, 1)];
  };
}

/* ---------------------------------------------------------------- preset file -> .cube */
export const isPreset = (name) => /\.(xmp|lrtemplate)$/i.test(name);
export function presetSettings(bytes, fileName) {               /* = lr.preset_settings */
  if (bytes.length > MAX_PRESET_BYTES) throw new PresetError("preset file is larger than 8 MB");
  let text = new TextDecoder("utf-8").decode(bytes);
  if (text.charCodeAt(0) === 0xfeff) text = text.slice(1);
  if (/\.lrtemplate$/i.test(fileName)) return parseLrtemplate(text);
  if (/\.xmp$/i.test(fileName)) return parseXmp(text);
  throw new PresetError("unknown preset format (expected .xmp or .lrtemplate)");
}
/* settingsCount(S) -> {applied, total, dropped}: the preset's look settings and how many of them the model applies
   (= meter.py settings_count). applied = SUPPORTED keys off their default; dropped = the keys the warning line
   names (warningCodes, so the count and that line never disagree). HSL keys in black and white count neither way:
   Lightroom ignores them there too (the page's wp-bw-hsl line). The page shows "applied of total" next to the
   colour match. */
export function settingsCount(S) {
  const bw = truthy(S.get("ConvertToGrayscale")), dropped = warningCodes(S).filter((w) => w[0] !== "bw-hsl").map((w) => w[1]);
  let applied = 0;
  for (const [k, v] of S) {
    if (!SUPPORTED.has(k) || (k === "ConvertToGrayscale" ? !truthy(v) : isDefault(k, v))) continue;
    if (bw && /^(Hue|Saturation|Luminance)Adjustment/.test(k)) continue;
    applied++;
  }
  return { applied, total: applied + dropped.length, dropped };
}
export function presetCube(bytes, fileName, n = CUBE_N) {       /* = lr.preset_cube -> {cube, title, warnings, fn, count} */
  const [settings, name] = presetSettings(bytes, fileName);
  const fn = buildModel(settings);
  let title = name || fileName.replace(/\\/g, "/").split("/").pop().replace(/\.(xmp|lrtemplate)$/i, "");
  title = title.replace(/"/g, "'").replace(/[\r\n]/g, " ").trim() || "Preset";
  const lines = [`TITLE "${title}"`, "# approximate: a Lightroom preset modelled by NOVAX9 (Adobe slider maths unpublished)", `LUT_3D_SIZE ${n}`];
  for (let bi = 0; bi < n; bi++) for (let gi = 0; gi < n; gi++) for (let ri = 0; ri < n; ri++) {
    const o = fn([ri / (n - 1), gi / (n - 1), bi / (n - 1)]);
    lines.push(`${o[0].toFixed(6)} ${o[1].toFixed(6)} ${o[2].toFixed(6)}`);
  }
  return { cube: new TextEncoder().encode(lines.join("\n") + "\n"), title, warnings: warningCodes(settings), fn, count: settingsCount(settings) };
}
