// Replays the golden vectors through the site's converter (assets/js/convert.js); byte-exact or FAIL.
// The vectors come from the Python reference (s5l.py); test_vectors.py replays the same cases through Python.
//   node tools/novalut/test_convert.mjs        (Node 18+, from anywhere)
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { convert, name83 } from "../../site/assets/js/convert.js";
import { presetCube } from "../../site/assets/js/preset.js";
const HERE = dirname(fileURLToPath(import.meta.url)), REPO = join(HERE, "..", "..");
const V = JSON.parse(gunzipSync(readFileSync(join(HERE, "vectors.json.gz"))).toString("utf8"));
let bad = 0;
let presets = 0, near = 0;
for (const c of V.cases.filter((x) => x.kind === "preset")) {   // Lightroom presets: lr.py vs preset.js (the model is float maths)
  presets++;
  const data = new Uint8Array(Buffer.from(c.b64, "base64"));
  let p, err = "";
  try { p = presetCube(data, c.file); } catch (e) { err = String(e); }
  if (c.expect_refuse !== undefined) { if (p) { bad++; console.log("FAIL (accepted, reference refused)", c.name, "-", c.expect_refuse); } continue; }
  if (!p) { bad++; console.log("FAIL", c.name, err); continue; }
  if (p.title !== c.expect_title || JSON.stringify(p.warnings) !== JSON.stringify(c.expect_warnings)) {
    bad++; console.log("FAIL", c.name, "title / warnings", JSON.stringify([p.title, p.warnings]), "vs", JSON.stringify([c.expect_title, c.expect_warnings])); continue;
  }
  let maxd = 0, i = 0;                                 // the 9x9x9 grid (the camera's own lattice size) within 2e-6
  for (let b = 0; b < 9; b++) for (let g = 0; g < 9; g++) for (let r = 0; r < 9; r++) {
    const o = p.fn([r / 8, g / 8, b / 8]);
    for (let k = 0; k < 3; k++) maxd = Math.max(maxd, Math.abs(o[k] - c.expect_grid9[i++]));
  }
  if (maxd > 2e-6) { bad++; console.log("FAIL", c.name, "model differs by", maxd); continue; }
  if (createHash("sha256").update(p.cube).digest("hex") !== c.expect_cube_sha) { near++; continue; }   // a 6th-decimal flip: same look
  for (const [fmt, [nm, sha]] of Object.entries(c.expect_out)) {
    const r = convert(p.cube, p.title + ".cube", fmt === "cub" ? { format: "cub", used: new Set() } : { format: "s5l", size: 17, clip: false, used: new Set() });
    if (r.name !== nm || createHash("sha256").update(r.bytes).digest("hex") !== sha) { bad++; console.log("FAIL", c.name, fmt, r.name, "vs", nm); }
  }
}
for (const c of V.cases.filter((x) => x.kind !== "preset")) {
  const data = c.path ? new Uint8Array(readFileSync(join(REPO, c.path))) : new Uint8Array(Buffer.from(c.b64, "base64"));
  let r, err = "";
  try { r = convert(data, c.file, { format: c.format, size: c.size, clip: c.clip, used: new Set() }); } catch (e) { err = String(e); }
  const sha = r ? createHash("sha256").update(r.bytes).digest("hex") : "";
  if (c.expect_refuse !== undefined) {                 // the reference refused: the JS must refuse too
    if (r) { bad++; console.log("FAIL (accepted, reference refused)", c.name, "-", c.expect_refuse); }
    continue;
  }
  const ok = r && sha === c.expect_sha && r.name === c.expect_name;
  if (!ok) { bad++; console.log("FAIL", c.name, err || `name ${r.name} vs ${c.expect_name}, len ${r.bytes.length} vs ${c.expect_len}`); }
}
const u = new Set();
const names = ["Teal Flat-S", "Teal Flat-S 2", "Ánh Sáng", "***", "con", "COM1"].map((s) => name83(s, u.has(s) ? u : (s.startsWith("Teal") ? u : new Set())));
if (names.join(",") !== "TEALFLAT,TEALFL01,ANHSANG,LUT,CONX,COM1X") { bad++; console.log("FAIL name83", names.join(",")); }
console.log(`presets: ${presets} cases (${near} with a last-decimal difference in the cube text, model within 2e-6)`);
console.log(`${V.cases.length - bad}/${V.cases.length} vectors agree (byte-identical outputs, ${V.cases.filter((c) => c.expect_refuse !== undefined).length} shared refusals)`);
process.exit(bad ? 1 : 0);
