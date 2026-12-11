// Runs the build's checks in JavaScript's regex engine, the one Anki uses to grade typed answers.
// Reads a JSON list of jobs on stdin and writes a list of results to stdout.
// Loads card.js itself, so write drills are graded by exactly the code the cards run.

import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = dirname(fileURLToPath(import.meta.url));
vm.runInThisContext(readFileSync(join(here, "card.js"), "utf8"));
const RX = globalThis.RX;

function spans(p, f, text) {
  const re = new RegExp(p, f + "g");
  const out = [];
  let m;
  while ((m = re.exec(text)) !== null) {
    // [start, end, group 1, ...], with null for a group that took no part, as Python's None
    out.push([m.index, m.index + m[0].length, ...m.slice(1).map((g) => (g === undefined ? null : g))]);
    if (m[0] === "") re.lastIndex++;
  }
  return out;
}

const jobs = JSON.parse(readFileSync(0, "utf8"));
const results = jobs.map((j) => {
  try {
    switch (j.t) {
      case "spans":
        return spans(j.p, j.f, j.text);
      case "test":
        return new RegExp(j.full ? `^(?:${j.p})$` : j.p, j.f).test(j.s);
      case "sub":
        return j.text.replace(new RegExp(j.p, j.f + (j.count === 1 ? "" : "g")), j.r);
      case "write": {
        const r = RX.run(j.v, j.mode, j.flags, j.answer, j.cases);
        return { ok: !!r.ok, error: r.error || null, rows: r.rows || null, got: r.got || null };
      }
      default:
        return { error: `unknown job ${j.t}` };
    }
  } catch (e) {
    return { error: String(e.message || e) };
  }
});
process.stdout.write(JSON.stringify(results));
