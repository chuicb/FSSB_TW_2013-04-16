// layout_audit.ts — parse every layout string of the generated tables with layout.ts and
// report how many are covered by the DSL and what still needs a human.
// Run: node --experimental-strip-types .rev/ref/layout_audit.ts [path/to/c2h_opcodes.json]
//      > .rev/ref/layout_audit.txt      (make_doc.py embeds that file in PROTOCOL.md §6.5)
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { parseLayout } from "./layout.ts";

type Entry = { cls: string; slot: string; op: string; layout: string; total?: number | null };

const path = process.argv[2] ?? fileURLToPath(new URL("../c2h_opcodes.json", import.meta.url));
const entries: Entry[] = JSON.parse(readFileSync(path, "utf8"));

let withLayout = 0;
let clean = 0;
let alternatives = 0;
let annotated = 0;
const warn = new Map<string, number>();
const examples = new Map<string, string>();
const label = new Map<string, number>();
const depth = new Map<number, number>();

function norm(w: string): string {
  return w
    .replace(/"[^"]*"/g, '"…"')
    .replace(/\b(?:bytes|pad)\[[^\]]*\]/g, "$&")
    .replace(/x[^\s{}]+/g, (m) => m)
    .slice(0, 110);
}

function walk(nodes: ReturnType<typeof parseLayout>["base"], d: number): void {
  for (const n of nodes) {
    if (n.k !== "group") continue;
    const b = n.loop.replace(/#\d+$/, "");
    const key = /^\d+$/.test(b) ? "N" : b === "?" ? "?" : b === "!=-1" ? "!=-1" : b === "count" ? "count" : b === "~" || /^~\d+$/.test(b) ? "~" : /~\d+$/.test(b) ? "X~N" : /^v\d+\.\d+$/.test(b) ? "vN.idx" : /^v\d+$/.test(b) ? "vN" : /^n\d+$/.test(b) ? "nN" : b;
    label.set(key, (label.get(key) ?? 0) + 1);
    depth.set(d + 1, (depth.get(d + 1) ?? 0) + 1);
    walk(n.body, d + 1);
  }
}

for (const e of entries) {
  const src = e.layout ?? "";
  if (!src.trim()) continue;
  withLayout++;
  const p = parseLayout(src);
  if (p.alternatives) {
    alternatives++;
    for (const a of p.alternatives) {
      const q = parseLayout(a);
      walk(q.base, 0);
      for (const w of q.warnings) {
        const k = norm(w);
        warn.set(k, (warn.get(k) ?? 0) + 1);
        if (!examples.has(k)) examples.set(k, `${e.cls} ${e.slot} ${e.op}`);
      }
    }
    continue;
  }
  if (p.annotation) annotated++;
  walk(p.base, 0);
  if (p.warnings.length === 0) clean++;
  for (const w of p.warnings) {
    const k = norm(w);
    warn.set(k, (warn.get(k) ?? 0) + 1);
    if (!examples.has(k)) examples.set(k, `${e.cls} ${e.slot} ${e.op}`);
  }
}

console.log(`file            ${path}`);
console.log(`entries         ${entries.length}`);
console.log(`with layout     ${withLayout}`);
console.log(`parse clean     ${clean}`);
console.log(`annotated       ${annotated}  (base | note)`);
console.log(`alternatives    ${alternatives}  (a || b)`);
console.log(`group labels    ${JSON.stringify([...label.entries()].sort((a, b) => b[1] - a[1]))}`);
console.log(`nesting depth   ${JSON.stringify([...depth.entries()].sort((a, b) => a[0] - b[0]))}`);
console.log(`warnings:`);
for (const [k, n] of [...warn.entries()].sort((a, b) => b[1] - a[1])) {
  console.log(`  ${String(n).padStart(5)}  ${k}   e.g. ${examples.get(k)}`);
}
