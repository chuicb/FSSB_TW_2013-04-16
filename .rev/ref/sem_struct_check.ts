// sem_struct_check.ts — independent structural cross-check of .rev/c2h_field_sem.json.
//
// The Python analyser (sem.py) maps every payload read of a handler onto an element of the
// entry's layout string and records the element's wire offset as a formula
//   offset = off + sum(coeff * product of loop labels / field lengths)
// This script repeats that work with layout.ts (the reader the layout tables were verified
// against) and compares, per entry:
//   rows     every field row must be an element of the layout: same offset formula, type,
//            size and loop path; a row without such an element is a phantom / mis-mapped row
//   cover    every layout element should have a row (something in the handler reads it)
//   events   every raw read event (ev_raw) is mapped again here — per-arm coordinate, arms
//            read one after the other, look-ahead inside an arm, reads that land on padding,
//            copies that span several fields — and the result must equal sem.py's
//   literal  a read whose statement gives its payload offset literally (pv + N) must land
//            on the element with that wire offset
//   count    a `count` row should be the bound of a group in the layout
// Usage: node --experimental-strip-types .rev/ref/sem_struct_check.ts [field_sem.json]
//                                                                  [report.txt] [anomalies.json]
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { parseLayout, type Node } from "./layout.ts";

type Mono = number[]; // [coefficient, symbol, ...]
type Elem = {
  cc: number; // collapsed offset (loops once, variable lengths 0) in the arm's own coordinate
  w: number; // constant part of the wire offset
  mono: Mono[]; // the rest of the formula
  k: string;
  n: number | string;
  loop: string | null;
  case: string | null;
  alt: string | null;
  armcc: number; // cc before the arm was shifted into the concatenated coordinate
  name?: string | null; // the word a scalar is followed by: `u8 subop`, `u16 count`
};
type Arm = { case: string | null; omap: Map<number, Elem[]>; strs: number[] };
type Variant = { alt: string | null; arms: Arm[]; cat: Elem[] };
type Ev = { cc: number | null; a: number | string | null; k: string; el: number | string | null; src: string };
// ev_raw row as sem.py writes it:
// [0] cc  [1] a  [2] kind  [3] size  [4] src  [5] loop  [6] fn  [7] origin  [8] wire offset  [9] case
// [10] literal offset  [11] flags  [12] statement  [13] index of the read event it maps
// [14] [15] kind and size of that event (a row that a copy span produced carries the kind
//         and size of the layout element it hit instead)
// [16] every payload offset the statement addresses by C semantics
// [17] name of the part (union member) the event belongs to, when the entry merges several
const CC = 0, A = 1, K = 2, EL = 3, SRC = 4, W = 8, CASE = 9, LIT = 10, FLAGS = 11, IDX = 13, OK = 14, OEL = 15, LITS = 16, PN = 17;
type Field = {
  off: number;
  coff: number | null;
  dyn: Mono[];
  size: number | string | null;
  type: string;
  loop: string | null;
  role: string;
  conf: string;
  dest: string | null;
  ev: string[];
  st: string;
  n: number;
  fn: string;
  case?: string | null;
  alt?: string | null;
  flags?: string[];
  via?: string;
  indirect?: boolean;
  part?: string | null; // union member the row belongs to (see Entry.parts)
};
type Entry = {
  cls: string;
  slot: string;
  op: string;
  layout: string;
  how: string;
  fields: Field[];
  // union entries whose parts disagree about the bytes at an offset: every part is mapped
  // against its own layout and its rows carry the part name
  parts?: { name: string; layout: string }[];
  // groups whose reader bound (the last scalar in front of the group) is not the field the
  // handler loops over
  bounds?: { label: string; path: string; reader: { off: number; type: string }[]; handler: { off: number; type: string; dest?: string | null; loop?: string | null } | null }[];
  ev_raw?: any[][];
  n_unmapped?: number;
  lit_bad?: any[];
  error?: string;
};

const path = process.argv[2] ?? fileURLToPath(new URL("../c2h_field_sem.json", import.meta.url));
const reportPath = process.argv[3] ?? "";
const jsonPath = process.argv[4] ?? "";
const entries: Entry[] = JSON.parse(readFileSync(path, "utf8"));

const SCALAR: Record<string, number> = { u8: 1, u16: 2, u32: 4, u64: 8, u128: 16, f32: 4 };
const SEP = "\u0001";

// ------------------------------------------------------------------ offset formulas
type X = { c: number; m: Map<string, number> };
const X0 = (): X => ({ c: 0, m: new Map() });
const xConst = (x: X, n: number): X => ({ c: x.c + n, m: new Map(x.m) });
const xSym = (x: X, s: string): X => {
  const m = new Map(x.m);
  m.set(s, (m.get(s) ?? 0) + 1);
  return { c: x.c, m };
};
const bump = (m: Map<string, number>, k: string, v: number): void => {
  const nv = (m.get(k) ?? 0) + v;
  if (nv) m.set(k, nv);
  else m.delete(k);
};
const xAdd = (a: X, b: X): X => {
  const m = new Map(a.m);
  for (const [k, v] of b.m) bump(m, k, v);
  return { c: a.c + b.c, m };
};
const xMul = (a: X, b: X): X => {
  const m = new Map<string, number>();
  for (const [k1, v1] of a.m)
    for (const [k2, v2] of b.m) bump(m, k1.split(SEP).concat(k2.split(SEP)).sort().join(SEP), v1 * v2);
  for (const [k, v] of b.m) bump(m, k, a.c * v);
  for (const [k, v] of a.m) bump(m, k, b.c * v);
  return { c: a.c * b.c, m };
};
const cmpArr = (a: string[], b: string[]): number => {
  for (let i = 0; i < Math.min(a.length, b.length); i++) {
    if (a[i]! < b[i]!) return -1;
    if (a[i]! > b[i]!) return 1;
  }
  return a.length - b.length;
};
const mono = (x: X): Mono[] =>
  [...x.m.entries()]
    .map(([k, v]) => ({ k: k.split(SEP), v }))
    .sort((p, q) => cmpArr(p.k, q.k))
    .map((p) => [p.v, ...p.k]);
const sameMono = (a: Mono[], b: Mono[]): boolean =>
  JSON.stringify(a ?? []) === JSON.stringify(b ?? []);

// ------------------------------------------------------------------ layout -> elements
const sizeOfNode = (n: Node): number | string =>
  n.k === "str" ? "nul" : n.k === "bytes" || n.k === "pad" ? n.n : (SCALAR[n.k] ?? 0);
const baseLabel = (l: string): string => l.replace(/#\d+$/, "");
type GNode = Node & { k: "group" };
type Size = { cc: number; x: X };

function sizeOf(g: GNode, memo: Map<Node, Size>): Size {
  const r = memo.get(g);
  if (r) return r;
  let cc = 0;
  let x = X0();
  for (const n of g.body) {
    if (n.k === "group") {
      const s = sizeOf(n, memo);
      cc += s.cc;
      const base = baseLabel(n.loop);
      if (n.fragment) x = xAdd(x, s.x);
      else if (/^\d+$/.test(base)) x = xAdd(x, xMul(s.x, xConst(X0(), parseInt(base, 10))));
      else x = xAdd(x, xMul(s.x, xSym(X0(), n.loop)));
    } else {
      const sz = sizeOfNode(n);
      if (typeof sz === "number") {
        cc += sz;
        x = xConst(x, sz);
      } else x = xSym(x, String(sz));
    }
  }
  const out = { cc, x };
  memo.set(g, out);
  return out;
}

function walkList(g: GNode, off: X, cc: number, p: string[], out: Elem[], memo: Map<Node, Size>): number {
  for (const n of g.body) {
    if (n.k === "group") {
      const s = sizeOf(n, memo);
      const base = baseLabel(n.loop);
      const p2 = n.fragment ? p : [...p, n.loop];
      if (/^\d+$/.test(base)) {
        walkList(n, off, cc, p2, out, memo);
        off = xAdd(off, xMul(s.x, xConst(X0(), parseInt(base, 10))));
      } else if (n.fragment) {
        walkList(n, off, cc, p2, out, memo);
        off = xAdd(off, s.x);
      } else {
        const idx = xSym(X0(), n.loop);
        walkList(n, xAdd(off, xMul(idx, s.x)), cc, p2, out, memo);
        off = xAdd(off, xMul(s.x, idx));
      }
      cc += s.cc;
    } else {
      const sz = sizeOfNode(n);
      out.push({ cc, w: off.c, mono: mono(off), k: n.k, n: sz, loop: p.length ? p.join("/") : null, case: null, alt: null, armcc: cc, name: (n as { name?: string }).name ?? null });
      if (typeof sz === "number") {
        cc += sz;
        off = xConst(off, sz);
      } else off = xSym(off, String(sz));
    }
  }
  return cc;
}

// layout.ts reads `u8 count` / `u16 count` as a scalar of that type named `count`; a bare `count`
// (no type in front of it) is the u32 that bounds the next group
const pre = (src: string): string => src.replace(/(?<![\w[])(?<!u8 )(?<!u16 )(?<!u32 )(?<!u64 )count(?![\w\]])/g, "u32");

function parseBase(src: string): Node[] | null {
  try {
    const p = parseLayout(pre(src));
    return p.alternatives ? null : p.base;
  } catch {
    return null;
  }
}

type Flat = { flat: Elem[]; strs: number[]; end: number };
function flatOfSrc(src: string): Flat | null {
  const nodes = parseBase(src);
  if (!nodes) return null;
  const root = { k: "group", loop: "", body: nodes, reconstructed: false } as GNode;
  const memo = new Map<Node, Size>();
  const flat: Elem[] = [];
  const strs: number[] = [];
  const end = walkList(root, X0(), 0, [], flat, memo);
  for (const e of flat) if (e.k === "str") strs.push(e.cc);
  return { flat, strs, end };
}
function omapOf(flat: Elem[]): Map<number, Elem[]> {
  const m = new Map<number, Elem[]>();
  for (const e of flat) {
    if (e.k === "pad") continue;
    const l = m.get(e.cc);
    if (l) l.push(e);
    else m.set(e.cc, [e]);
  }
  return m;
}

function splitTop(src: string, sep: string): string[] {
  const out: string[] = [];
  let depth = 0;
  let start = 0;
  for (let i = 0; i < src.length; i++) {
    const c = src[i]!;
    if (c === "{" || c === "[") depth++;
    else if (c === "}" || c === "]") depth--;
    else if (depth === 0 && src.startsWith(sep, i)) {
      out.push(src.slice(start, i));
      i += sep.length - 1;
      start = i + 1;
    }
  }
  out.push(src.slice(start));
  return out;
}

/** top-level items of a layout text (a scalar, bytes[n] / pad[n] or a {...}xLABEL group) */
function splitItems(src: string): string[] {
  const out: string[] = [];
  let i = 0;
  while (i < src.length) {
    if (/\s/.test(src[i]!)) {
      i++;
      continue;
    }
    if (src[i] === "{") {
      let depth = 0;
      let j = i;
      for (; j < src.length; j++) {
        if (src[j] === "{") depth++;
        else if (src[j] === "}" && --depth === 0) break;
      }
      const m = /^x([^\s{}]+)/.exec(src.slice(j + 1));
      j = j + 1 + (m ? m[0].length : 0);
      out.push(src.slice(i, j));
      i = j;
      continue;
    }
    let j = i;
    if (/^(bytes|pad)\[/.test(src.slice(i))) {
      j = src.indexOf("]", i) + 1;
      if (j <= 0) j = src.length;
    } else {
      while (j < src.length && !/\s/.test(src[j]!)) j++;
    }
    out.push(src.slice(i, j));
    i = j;
  }
  return out;
}

type ArmDef = { case: string; text: string };
function armDefs(text: string, prefix = ""): { head: string; arms: ArmDef[] } | null {
  const parts = splitTop(text, " | ");
  const head = parts[0]!;
  if (!parseBase(head)) return null;
  let arms: ArmDef[] = [];
  parts.slice(1).forEach((ann, ai) => {
    const m = /^([^:]+): \{(.*)\}$/.exec(ann.trim());
    if (!m) return;
    const nxt: ArmDef[] = [];
    for (const part of m[2]!.split("; ")) {
      const mm = /^(.*?): (.*)$/.exec(part);
      if (!mm) continue;
      const lab = (prefix ? prefix + " && " : "") + mm[1];
      const t2 = mm[2]!;
      if (t2.includes(" | ")) {
        const sub = armDefs(t2, lab);
        if (!sub) continue;
        for (const a of sub.arms) nxt.push({ case: a.case, text: a.text });
      } else {
        if (!parseBase(t2)) continue;
        nxt.push({ case: lab, text: t2 });
      }
    }
    if (!nxt.length) return;
    if (ai === 0) arms = nxt;
    else arms = arms.flatMap((a1) => nxt.map((a2) => ({ case: a1.case + " && " + a2.case, text: a1.text + " " + a2.text })));
  });
  return { head, arms };
}

/** how much of the head does an arm's layout repeat?  -> {flat, strs, end, hp, p} */
function bestMap(head: string, headItems: string[], arm: string, evs: Ev[]): { f: Flat; hp: number; p: number } | null {
  const an = splitItems(arm).length;
  if (!evs.length || !an) {
    const f = flatOfSrc(head + " " + arm);
    if (!f) return null;
    const h = flatOfSrc(head);
    return { f, hp: h ? h.end : 0, p: headItems.length };
  }
  let best: { sc: number[]; p: number; f: Flat; hp: number } | null = null;
  for (let p = headItems.length; p >= 0; p--) {
    const hsrc = headItems.slice(0, p).join(" ");
    const f = flatOfSrc(hsrc + " " + arm);
    if (!f) continue;
    const om = omapOf(f.flat);
    let n = 0;
    const els = new Set<string>();
    for (const e of evs) {
      if (typeof e.cc !== "number" || e.src === "read-back") continue;
      for (const c of om.get(e.cc) ?? []) {
        if (c.k === e.k && c.n === e.el) {
          n++;
          els.add(`${e.cc}|${c.w}|${c.k}|${c.n}`);
          break;
        }
      }
    }
    const sc = [n, els.size, -p];
    const h = flatOfSrc(hsrc);
    const hp = h ? h.end : 0;
    if (!best || sc[0]! > best.sc[0]! || (sc[0] === best.sc[0] && (sc[1]! > best.sc[1]! || (sc[1] === best.sc[1] && sc[2]! > best.sc[2]!))))
      best = { sc, p, f, hp };
  }
  return best ? { f: best.f, hp: best.hp, p: best.p } : null;
}

function buildVariant(alt: string | null, text: string, evs: Ev[]): Variant | null {
  const r = armDefs(text);
  if (!r) return null;
  const headItems = splitItems(r.head);
  const arms: Arm[] = [];
  const cat: Elem[] = [];
  if (!r.arms.length) {
    const f = flatOfSrc(r.head);
    if (!f) return null;
    for (const e of f.flat) cat.push({ ...e, case: null, alt });
    arms.push({ case: null, omap: omapOf(f.flat), strs: f.strs });
    return { alt, arms, cat };
  }
  const picked: { a: ArmDef; f: Flat; hp: number }[] = [];
  for (const a of r.arms) {
    const b = bestMap(r.head, headItems, a.text, evs);
    if (!b) return null;
    picked.push({ a, f: b.f, hp: b.hp });
  }
  const hpMin = Math.min(...picked.map((p) => p.hp));
  let offset = hpMin;
  for (const p of picked) {
    for (const e of p.f.flat) {
      if (e.cc < hpMin) continue;
      cat.push({ ...e, cc: e.cc - hpMin + offset, case: p.a.case, alt, armcc: e.cc });
    }
    offset += p.f.end - hpMin;
    arms.push({ case: p.a.case, omap: omapOf(p.f.flat), strs: p.f.strs });
  }
  return { alt, arms, cat };
}

const SCAL = new Set(["u8", "u16", "u32", "u64", "u128", "f32", "count"]);
const stripLabel = (s: string): string => s.replace(/(?:#\d+|~\d+)$/, "");
const elemKey = (x: Elem): string => `${x.w}|${x.k}|${JSON.stringify(x.mono)}|${x.loop ?? ""}`;
// the elements of a layout that are the bound of a repeating group: the scalar named after the
// label (`u16 v58 {...}xv58`, `u8 count {...}xcount`) or, without one, the last scalar read at
// that level in front of the group
// -> { group path (`outer/inner`, without a `#K` / `~N` suffix): the element the reader takes as
//    its bound }.  A later run of the same path continues the group and has no bound of its own.
function boundGroups(V: Variant): Map<string, Set<string>> {
  const out = new Map<string, Set<string>>();
  const add = (g: string, c: Elem): void => {
    let s = out.get(g);
    if (!s) {
      s = new Set();
      out.set(g, s);
    }
    s.add(elemKey(c));
  };
  const seen = new Set<string>();
  for (let i = 0; i < V.cat.length; i++) {
    const c = V.cat[i]!;
    const comps = c.loop ? c.loop.split("/") : [];
    if (!comps.length) continue;
    const lab = stripLabel(comps[comps.length - 1]!);
    if (!lab || /^\d+$/.test(lab) || lab === "?" || lab === "~" || lab === "!=-1") continue;
    const gkey = [...comps.slice(0, -1), lab].join("/");
    if (seen.has(gkey)) continue;
    seen.add(gkey);
    const depth = comps.length - 1;
    const parent = comps.slice(0, -1).join("/");
    let pick: Elem | null = null;
    for (let j = i - 1; j >= 0; j--) {
      const cj = V.cat[j]!;
      const pj = cj.loop ? cj.loop.split("/") : [];
      if (pj.length > depth) continue;
      if (pj.join("/") !== parent) break;
      if (cj.name === lab) {
        pick = cj;
        break;
      }
      if (!pick && SCAL.has(cj.k)) pick = cj;
    }
    if (pick) add(gkey, pick);
  }
  return out;
}
function boundElems(V: Variant): Set<string> {
  const o = new Set<string>();
  for (const s of boundGroups(V).values()) for (const k of s) o.add(k);
  return o;
}
function rowElem(f: Field, fvars: Variant[]): Elem | null {
  let first: Elem | null = null;
  for (const V of fvars) {
    if ((f.alt ?? null) !== V.alt) continue;
    for (const arm of V.arms) {
      if ((f.case ?? null) !== arm.case) continue;
      for (const c of arm.omap.values())
        for (const x of c) {
          if (x.w !== f.off || x.k !== f.type || szKey(x.k, x.n) !== szKey(f.type, f.size)) continue;
          if (!first) first = x;
          if (sameMono(x.mono, f.dyn) && (x.loop ?? null) === (f.loop ?? null)) return x;
        }
    }
  }
  return first;
}
function buildVariants(layout: string, evs: Ev[]): Variant[] {
  const out: Variant[] = [];
  const alts = splitTop(layout, " || ");
  if (alts.length > 1) alts.forEach((a, i) => {
    const v = buildVariant(`alt ${i + 1}`, a, evs);
    if (v) out.push(v);
  });
  else {
    const v = buildVariant(null, layout, evs);
    if (v) out.push(v);
  }
  return out;
}

// ------------------------------------------------------------------ event mapping
type Mapped = { w: number | null; mono: Mono[]; loop: string | null; case: string | null; k: string; el: number | string | null; flags: string; cc: number | null };

function mapEvent(e: Ev, variants: Variant[]): Mapped[] {
  const k = e.k;
  const el = e.el;
  const bywire = e.cc === null || e.src === "read-back";
  const a = bywire ? e.a : e.cc;
  const out: Mapped[] = [];
  if (bywire && typeof a === "number") {
    const n = typeof el === "number" ? el : 1;
    let hits: Elem[] = [];
    for (const V of variants) {
      hits = V.cat.filter((c) => typeof c.n === "number" && c.w < a + n && a < c.w + (c.n as number));
      if (hits.length) break;
    }
    for (const c of hits) {
      const exact = c.w === a && c.n === n && c.k === k;
      out.push({ w: c.w, mono: c.mono, loop: c.loop, case: c.case, k: c.k, el: c.n, flags: (exact ? "" : "p") + "k", cc: null });
    }
    if (hits.length) return out;
  }
  let best: { alt: string | null; case: string | null; w: number; mono: Mono[]; loop: string | null; flags: string } | null = null;
  if (typeof a === "number") {
    for (const V of variants) {
      // 1. the arm's own coordinate
      for (const arm of V.arms) {
        for (const c of arm.omap.get(a) ?? []) {
          if (c.k === k && c.n === el) {
            best = { alt: V.alt, case: arm.case, w: c.w, mono: c.mono, loop: c.loop, flags: "" };
            break;
          }
        }
        if (!best && k === "str") {
          for (const c of arm.omap.get(a) ?? []) {
            if (c.k === "str" || c.k === "bytes") {
              best = { alt: V.alt, case: arm.case, w: c.w, mono: c.mono, loop: c.loop, flags: c.k === "bytes" ? "s" : "" };
              break;
            }
          }
        }
        if (best) break;
      }
      if (best) break;
    }
    if (!best) {
      // 2. arms read one after the other
      for (const V of variants) {
        for (const c of V.cat) {
          if (c.cc === a && c.k === k && c.n === el) {
            best = { alt: V.alt, case: c.case, w: c.w, mono: c.mono, loop: c.loop, flags: "c" };
            break;
          }
        }
        if (!best && k === "str") {
          for (const c of V.cat) {
            if (c.cc === a && (c.k === "str" || c.k === "bytes")) {
              best = { alt: V.alt, case: c.case, w: c.w, mono: c.mono, loop: c.loop, flags: c.k === "bytes" ? "cs" : "c" };
              break;
            }
          }
        }
        if (best) break;
      }
    }
    if (!best) {
      // 3. the arm's layout lists a field in front of this one that this read sequence lacks
      for (const V of variants) {
        let i = -1;
        for (let j = 0; j < V.cat.length; j++) {
          if (V.cat[j]!.cc <= a) i = j;
          else break;
        }
        if (i < 0) continue;
        const cs = V.cat[i]!.case;
        for (const c of V.cat.slice(i + 1, i + 4)) {
          if (c.case !== cs) break;
          if ((c.k === k && c.n === el) || (k === "str" && (c.k === "str" || c.k === "bytes"))) {
            best = { alt: V.alt, case: c.case, w: c.w, mono: c.mono, loop: c.loop, flags: k === "str" && c.k === "bytes" ? "as" : "a" };
            break;
          }
        }
        if (best) break;
      }
    }
    if (!best) {
      // 4. the layout calls these bytes padding, the handler reads a value there
      for (const V of variants) {
        for (const c of V.cat) {
          if (c.cc !== a || c.k !== "pad" || typeof c.n !== "number") continue;
          if ((k === "str" && c.n >= 1) || (k !== "str" && typeof el === "number" && c.n === el)) {
            best = { alt: V.alt, case: c.case, w: c.w, mono: c.mono, loop: c.loop, flags: "o" };
            break;
          }
        }
        if (best) break;
      }
    }
  }
  if (!best && (e.src === "copy" || e.src === "read-back") && typeof a === "number" && typeof el === "number") {
    // a copy that spans several fields is evidence for each of them
    let hits: { c: Elem; cc: number }[] = [];
    for (const V of variants) {
      for (const arm of V.arms) {
        for (const cc of [...arm.omap.keys()].sort((x, y) => x - y)) {
          if (a <= cc && cc < a + el) for (const c of arm.omap.get(cc)!) hits.push({ c: { ...c, case: arm.case }, cc });
        }
      }
      if (hits.length) break;
    }
    if (!hits.length) {
      for (const V of variants) {
        for (const c of V.cat) if (a <= c.cc && c.cc < a + el) hits.push({ c, cc: c.armcc });
        if (hits.length) break;
      }
    }
    for (const h of hits)
      out.push({ w: h.c.w, mono: h.c.mono, loop: h.c.loop, case: h.c.case, k: h.c.k, el: h.c.n, flags: "p", cc: h.cc });
    if (hits.length) return out;
  }
  if (best) out.push({ w: best.w, mono: best.mono, loop: best.loop, case: best.case, k, el, flags: best.flags, cc: typeof a === "number" ? a : null });
  else out.push({ w: null, mono: [], loop: null, case: null, k, el, flags: "", cc: typeof a === "number" ? a : null });
  return out;
}

// ------------------------------------------------------------------ checks
const key = (e: Entry): string => `${e.cls} ${e.slot} ${e.op}`;
const szKey = (k: string, v: number | string | null | undefined): string => (k === "str" && (v === null || v === undefined) ? "nul" : String(v));

const T = {
  entries: 0,
  parseFail: 0,
  rows: 0,
  rowsVia: 0,
  rowsGuessed: 0,
  strOnBytes: 0,
  onPad: 0,
  phantom: 0,
  offDiff: 0,
  typeDiff: 0,
  loopDiff: 0,
  elems: 0,
  elemsArm: 0,
  uncovered: 0,
  uncoveredArm: 0,
  events: 0,
  evMapped: 0,
  evUnmapped: 0,
  evDiff: 0,
  evDiffOffset: 0,
  evDiffCase: 0,
  evDiffFlags: 0,
  evFlags: { p: 0, a: 0, c: 0, s: 0, o: 0, k: 0 },
  lit: 0,
  litBad: 0,
  litNoMap: 0,
  count: 0,
  countBound: 0,
  countOther: 0,
  countCallee: 0,
  countMismatch: 0,
  boundGroups: 0,
  boundListed: 0,
  boundMissing: 0,
  boundDiff: 0,
};
const anomalies: any[] = [];
const lines: string[] = [];
const note = (s: string): void => {
  lines.push(s);
};
const bumpN = (o: Record<string, number>, k: string): void => {
  o[k] = (o[k] ?? 0) + 1;
};

for (const e of entries) {
  if (!e.layout.trim()) continue;
  T.entries++;
  const raw = e.ev_raw ?? [];
  const allEvs: Ev[] = raw.map((r) => ({
    cc: r[CC] ?? null,
    a: r[A] ?? null,
    k: r[OK] ?? r[K],
    el: r[OEL] ?? r[EL] ?? null,
    src: r[SRC],
  }));
  const seenIdx = new Set<number>();
  const evs: Ev[] = allEvs.filter((_, i) => {
    const n = raw[i]![IDX];
    if (seenIdx.has(n)) return false;
    seenIdx.add(n);
    return true;
  });
  const partVars = new Map<string, Variant[]>();
  for (const p of e.parts ?? []) {
    const pe = evs.filter((x) => raw[allEvs.indexOf(x)]![PN] === p.name);
    const v = buildVariants(p.layout, pe);
    if (v.length) partVars.set(p.name, v);
  }
  const variants = buildVariants(e.layout, evs);
  if (!variants.length && !partVars.size) {
    T.parseFail++;
    anomalies.push({ key: key(e), kind: "parse-fail", layout: e.layout.slice(0, 200) });
    continue;
  }
  const anom: any = { key: key(e), rows: [], cover: [], events: [], lit: [], count: [], bounds: [] };

  // ---- rows
  const covered = new Set<string>();
  const coverKey = (part: string | null, alt: string | null, cs: string | null, x: Elem): string =>
    `${part ?? ""}|${alt ?? ""}|${cs ?? ""}|${x.w}|${JSON.stringify(x.mono)}|${x.k}|${szKey(x.k, x.n)}`;
  const varsFor = (part: string | null | undefined): Variant[] =>
    part && partVars.has(part) ? partVars.get(part)! : variants;
  for (const f of e.fields) {
    T.rows++;
    if (f.via) T.rowsVia++;
    const fl = f.flags ?? [];
    if (fl.includes("align") || fl.includes("part") || fl.includes("cat")) T.rowsGuessed++;
    const fvars = varsFor(f.part);
    const want = (alt: string | null, cs: string | null): Elem | null => {
      // several elements can share offset / type / size (a group and the fragment that continues it)
      let first: Elem | null = null;
      for (const V of fvars) {
        if ((f.alt ?? null) !== V.alt) continue;
        for (const arm of V.arms) {
          if ((f.case ?? null) !== arm.case) continue;
          for (const c of arm.omap.values())
            for (const x of c) {
              if (x.w !== f.off || x.k !== f.type || szKey(x.k, x.n) !== szKey(f.type, f.size)) continue;
              if (!first) first = x;
              if (sameMono(x.mono, f.dyn) && (x.loop ?? null) === (f.loop ?? null)) return x;
            }
        }
      }
      return first;
    };
    const any = (pred: (x: Elem) => boolean, alt: string | null = null): Elem | null => {
      for (const V of fvars) {
        if (alt !== null && V.alt !== alt) continue;
        for (const arm of V.arms)
          for (const c of arm.omap.values())
            for (const x of c) if (pred(x)) return x;
      }
      return null;
    };
    let x = want(f.alt ?? null, f.case ?? null);
    if (!x && fl.includes("str_on_bytes")) {
      // the handler reads a NUL-terminated string where the layout has fixed bytes
      const b = any((y) => y.w === f.off && y.k === "bytes", f.alt ?? null);
      if (b) {
        T.strOnBytes++;
        covered.add(coverKey(f.part ?? null, f.alt ?? null, f.case ?? null, b));
        continue;
      }
    }
    if (!x && fl.includes("on_pad")) {
      // the handler reads a value where the layout has padding
      let p: Elem | null = null;
      for (const V of fvars) for (const c of V.cat) if (c.k === "pad" && c.w === f.off && (f.alt ?? null) === V.alt) p = c;
      if (p) {
        T.onPad++;
        continue;
      }
    }
    if (!x) {
      T.phantom++;
      const near = any((y) => y.w === f.off && y.k === f.type) ?? any((y) => y.w === f.off);
      anom.rows.push({
        off: f.off,
        dyn: f.dyn,
        type: f.type,
        size: f.size,
        loop: f.loop,
        case: f.case ?? null,
        alt: f.alt ?? null,
        via: f.via ?? null,
        layoutHas: near ? { off: near.w, dyn: near.mono, type: near.k, size: near.n, loop: near.loop } : null,
      });
      continue;
    }
    covered.add(coverKey(f.part ?? null, f.alt ?? null, f.case ?? null, x));
    if (f.via) continue; // a forwarded row only promises offset / type / size
    if (!sameMono(x.mono, f.dyn)) {
      T.offDiff++;
      anom.rows.push({ off: f.off, dyn: f.dyn, type: f.type, size: f.size, loop: f.loop, case: f.case ?? null, kind: "dyn", expected: x.mono });
    }
    if (x.k !== f.type || szKey(x.k, x.n) !== szKey(f.type, f.size)) {
      T.typeDiff++;
      anom.rows.push({ off: f.off, type: f.type, size: f.size, kind: "type", expected: { type: x.k, size: x.n } });
    }
    if ((x.loop ?? null) !== (f.loop ?? null)) {
      T.loopDiff++;
      anom.rows.push({ off: f.off, type: f.type, loop: f.loop, kind: "loop", expected: x.loop });
    }
  }

  // ---- coverage
  // a union entry that is mapped part by part: its merged layout is not counted as elements
  for (const V of (e.parts?.length ? [...partVars.values()].flat() : variants)) {
    for (const arm of V.arms) {
      for (const c of arm.omap.values()) {
        for (const x of c) {
          T.elems++;
          if (arm.case !== null) T.elemsArm++;
          if (![...partVars.keys()].some((pn) => covered.has(coverKey(pn, V.alt, arm.case, x))) &&
              !(variants.length && covered.has(coverKey(null, V.alt, arm.case, x)))) {
            T.uncovered++;
            if (arm.case !== null) T.uncoveredArm++;
            if (anom.cover.length < 60) anom.cover.push({ off: x.w, dyn: x.mono, type: x.k, size: x.n, loop: x.loop, case: arm.case, alt: V.alt });
          }
        }
      }
    }
  }

  // ---- events
  const byIdx = new Map<number, any[][]>();
  raw.forEach((r) => {
    const l = byIdx.get(r[IDX]);
    if (l) l.push(r);
    else byIdx.set(r[IDX], [r]);
  });
  for (let i = 0; i < evs.length; i++) {
    T.events++;
    const srcRow = raw[allEvs.indexOf(evs[i]!)]!;
    const mine = mapEvent(evs[i]!, varsFor(srcRow[PN]));
    const theirs = (byIdx.get(srcRow[IDX]) ?? []).filter((t) => t[W] !== null && t[W] !== undefined);
    for (const m of mine) {
      if (m.w === null) T.evUnmapped++;
      else T.evMapped++;
      for (const ch of m.flags) bumpN(T.evFlags, ch);
    }
    // sem.py lists only the events it could map
    const mineMapped = mine.filter((m) => m.w !== null);
    let kind = "";
    if (mineMapped.length !== theirs.length) kind = "offset";
    else {
      for (let j = 0; j < mineMapped.length; j++) {
        const m = mineMapped[j]!;
        const t = theirs[j]!;
        if ((m.w ?? null) !== (t[W] ?? null)) {
          kind = "offset";
          break;
        }
        if ((m.case ?? "") !== (t[CASE] ?? "")) kind = kind || "case";
        else if (m.flags !== (t[FLAGS] ?? "")) kind = kind || "flags";
      }
    }
    if (kind) {
      T.evDiff++;
      if (kind === "offset") T.evDiffOffset++;
      else if (kind === "case") T.evDiffCase++;
      else T.evDiffFlags++;
      if (anom.events.length < 60 && (kind !== "flags" || anom.events.length < 20))
        anom.events.push({
          kind,
          ev: raw[i],
          mine: mine.map((m) => ({ w: m.w, case: m.case, flags: m.flags })),
          theirs: theirs.map((t) => ({ w: t[W] ?? null, case: t[CASE] ?? "", flags: t[FLAGS] ?? "" })),
        });
    }
    // ---- literal offsets: an event whose statement addresses the payload literally must land on
    // one of those offsets.  Skipped when this checker has no mapping at all for the event, and
    // when sem.py only guessed the row (part).
    const hasCol = srcRow.length > LITS;
    const lits = srcRow[LITS];
    const lit1 = srcRow[LIT];
    const hasLits = Array.isArray(lits) && lits.length > 0;
    if ((hasCol ? hasLits : lit1 !== null && lit1 !== undefined) && !(raw[i]![FLAGS] ?? "").includes("p")) {
      if (!mine.some((m) => m.w !== null)) T.litNoMap++;
      else {
        T.lit++;
        const ok = hasCol ? mine.some((m) => m.w !== null && lits.includes(m.w)) : mine.some((m) => m.w === lit1);
        if (!ok) {
          T.litBad++;
          if (anom.lit.length < 40)
            anom.lit.push({
              lit: hasCol ? lits : lit1,
              mine: mine.map((m) => m.w),
              guessed: /[ac]/.test(raw[i]![FLAGS] ?? ""),
              ev: raw[i],
            });
        }
      }
    }
  }

  // ---- count rows vs the bound of the layout's groups
  const bcache = new Map<Variant, Set<string>>();
  const boundsOf = (V: Variant): Set<string> => {
    let b = bcache.get(V);
    if (!b) {
      b = boundElems(V);
      bcache.set(V, b);
    }
    return b;
  };
  for (const f of e.fields) {
    if (!f.role.startsWith("count")) continue;
    T.count++;
    const fvars = varsFor(f.part);
    const x = rowElem(f, fvars);
    let isBound = false;
    if (x) for (const V of fvars) if (boundsOf(V).has(elemKey(x))) isBound = true;
    const bad = (kind: string): void => {
      T.countMismatch++;
      if (anom.count.length < 20)
        anom.count.push({ off: f.off, var: f.dest, loop: f.loop, role: f.role, kind, st: f.st.slice(0, 90) });
    };
    if (f.role === "count") {
      if (isBound) T.countBound++;
      else bad("count row is not the bound of a group");
    } else if (f.role.startsWith("count (a callee")) {
      T.countCallee++;
    } else if (!isBound) T.countOther++;
    else bad("row says `not a group bound` but the layout uses it as one");
  }
  // ---- the bound map: the element the layout reader takes as a group's bound vs the field the
  //      handler loops over (sem.py writes the groups where the two differ to `bounds`)
  const bmap = new Map<string, { label: string; path: string; reader: { off: number; type: string }[]; handler: { off: number; type: string; dest?: string | null } | null }>();
  for (const b of e.bounds ?? []) bmap.set(b.path, b);
  const bseen = new Set<string>();
  const rowKeyOf = (f: Field): string | null => {
    const x = rowElem(f, varsFor(f.part));
    return x ? elemKey(x) : null;
  };
  for (const V of (e.parts?.length ? [...partVars.values()].flat() : variants)) {
    for (const [lab, rk] of boundGroups(V)) {
      if (bseen.has(lab)) continue;
      bseen.add(lab);
      const atReader = e.fields.filter((f) => {
        const k = rowKeyOf(f);
        return k !== null && rk.has(k);
      });
      const b = bmap.get(lab);
      if (atReader.some((f) => f.role.startsWith("count"))) {
        if (b) anom.bounds.push({ label: lab, kind: "listed as a mismatch but the reader's element is a count row" });
        continue;
      }
      T.boundGroups++;
      if (!b) {
        T.boundMissing++;
        anom.bounds.push({ label: lab, kind: "reader bound is not a count row and not in `bounds`", reader: [...rk] });
        continue;
      }
      T.boundListed++;
      const mine = new Set([...rk].map((k) => k.split("|").slice(0, 2).join("|")));
      const theirs = new Set(b.reader.map((r) => `${r.off}|${r.type}`));
      if (mine.size !== theirs.size || [...mine].some((k) => !theirs.has(k))) {
        T.boundDiff++;
        anom.bounds.push({ label: lab, kind: "reader element differs", mine: [...mine], theirs: [...theirs] });
      }
      if (b.handler) {
        const h = e.fields.find((f) => f.off === b.handler!.off && f.type === b.handler!.type && f.role.startsWith("count"));
        if (!h) anom.bounds.push({ label: lab, kind: "handler bound is not a count row", handler: b.handler });
        else if ((h.dest ?? "") !== "local " + lab)
          anom.bounds.push({ label: lab, kind: "handler bound is a count row of another variable", dest: h.dest });
      }
    }
  }
  for (const lab of bmap.keys()) if (!bseen.has(lab)) anom.bounds.push({ label: lab, kind: "label not found in the layout" });

  if (anom.rows.length || anom.cover.length || anom.events.length || anom.lit.length || anom.count.length || anom.bounds.length) anomalies.push(anom);
}

const pct = (n: number, d: number): string => (d ? ((100 * n) / d).toFixed(1) + "%" : "-");
note(`entries with a layout            ${T.entries}   (layout could not be parsed here: ${T.parseFail})`);
note(`field rows                        ${T.rows}   (forwarded from another entry: ${T.rowsVia})`);
note(`  rows whose mapping is a guess   ${T.rowsGuessed}   (flags align / part / cat)`);
note(`  str read on a bytes[n] element  ${T.strOnBytes}`);
note(`  value read on a pad[n] element  ${T.onPad}`);
note(`  phantom / mis-mapped rows       ${T.phantom}`);
note(`  offset formula differs          ${T.offDiff}`);
note(`  type or size differs            ${T.typeDiff}`);
note(`  loop path differs               ${T.loopDiff}`);
note(`layout elements                   ${T.elems}   (in annotation arms: ${T.elemsArm})`);
note(`  without a row (never read)      ${T.uncovered}  ${pct(T.uncovered, T.elems)}   (in arms: ${T.uncoveredArm})`);
note(`raw read events                   ${T.events}   mapped ${T.evMapped}  unmapped ${T.evUnmapped}`);
note(`  flags  copy-span ${T.evFlags.p}  look-ahead ${T.evFlags.a}  arms-in-sequence ${T.evFlags.c}  str-on-bytes ${T.evFlags.s}  on-padding ${T.evFlags.o}  second-read ${T.evFlags.k}`);
note(`  mapping differs from sem.py     ${T.evDiff}   (offset or count ${T.evDiffOffset}, case ${T.evDiffCase}, flags only ${T.evDiffFlags})`);
note(`literal payload offsets           ${T.lit}   disagree with the layout: ${T.litBad}   (no mapping here: ${T.litNoMap})`);
note(`count rows                        ${T.count}   bound of a layout group ${T.countBound}  other loop bound ${T.countOther}  a callee loops over it ${T.countCallee}  role disagrees with the layout ${T.countMismatch}`);
note(`bound map (groups whose reader bound is not a count row)  ${T.boundGroups}  listed by sem.py ${T.boundListed}  not listed ${T.boundMissing}  differs ${T.boundDiff}`);
note(`entries with an anomaly           ${anomalies.length}`);
console.log(lines.join("\n"));
if (reportPath) writeFileSync(reportPath, lines.join("\n") + "\n");
if (jsonPath) writeFileSync(jsonPath, JSON.stringify(anomalies, null, 1));
