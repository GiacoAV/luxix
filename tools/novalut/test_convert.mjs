// Replays the golden vectors through the site's converter (assets/js/convert.js); byte-exact or FAIL.
// The vectors come from the Python reference (s5l.py); test_vectors.py replays the same cases through Python.
//   node tools/novalut/test_convert.mjs        (Node 18+, from anywhere)
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { convert, name83 } from "../../assets/js/convert.js";
const HERE = dirname(fileURLToPath(import.meta.url)), REPO = join(HERE, "..", "..");
const V = JSON.parse(gunzipSync(readFileSync(join(HERE, "vectors.json.gz"))).toString("utf8"));
let bad = 0;
for (const c of V.cases) {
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
console.log(`${V.cases.length - bad}/${V.cases.length} vectors agree (byte-identical outputs, ${V.cases.filter((c) => c.expect_refuse !== undefined).length} shared refusals)`);
process.exit(bad ? 1 : 0);
