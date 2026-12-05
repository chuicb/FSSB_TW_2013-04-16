// layout.ts — reader / writer for the payload-layout DSL used by the tables in .rev/
//
//   u8 u16 u32 u64 u128 f32 str     little-endian scalars, NUL-terminated string
//   bytes[n]                        n raw bytes (n may be a symbolic expression)
//   pad[n]                          n bytes that are consumed without a known field type
//   subop                           a named u8 (the sub-opcode of a payload-driven switch)
//   { ... }xN                       group repeated N times
//   { ... }x?                       group repeated until the payload is exhausted
//   { ... }xcount                   bound = the scalar named `count` (else the scalar read right
//                                   before the group); when there is none in front of the group,
//                                   the first scalar inside it is the count
//   { ... }xvNN / xnN               bound = the scalar read right before the group
//                                   (NN = the Hex-Rays local that holds it in the handler)
//   { ... }xvNN~M                   bound = min(that scalar, M)
//   { ... }x!=-1                    -1 terminated chain: the scalar in front of the group is the
//                                   first link, the last scalar of every record is the next link
//   { ... }x~ / x~N                 bound not derived (parse by hand): read until exhausted
//   ...xLABEL#K                     the K-th sibling group with that label (#K is ignored)
//   base | annotation               free-text annotation (value-dependent tails, sub-op variants)
//   a || b || c                     alternative whole layouts
//
// The extractor writes nested loops as consecutive sibling groups.  nestLevel() rebuilds the two
// shapes that were verified against the handlers and flags everything else:
//   R1  G2 directly follows G1, both bounds are variable, and the scalar G2 is bounded by is the
//       last element of G1's body  ->  G2 is the tail of G1's body.  The chain is followed to any
//       depth (the "previous group" is the group that was appended last, not the last top-level
//       node): ItemPopup 10 = x? > xcount > xv12.
//       (8367 xv28/xv17, 8602 x?/xcount, 7420 xv13/xv11, ItemPopup 10, MyCoachCard 6807)
//   R2  a group repeats the variable label of an earlier group at the same level with only
//       groups in between  ->  it continues that group's body after the nested groups.  Such a
//       group is a body fragment: it is read once per iteration of the group it continues, not
//       `bound` times.  (8367 {..}xv28 {..}xv17 {..}xv28, 6030 xv29/x14/xv29)
// Anything else that involves more than one group at one level is reported in `warnings`.

export type Node =
  | { k: "u8" | "u16" | "u32" | "u64" | "u128" | "f32" | "str"; name?: string }
  | { k: "bytes" | "pad"; n: number | string }
  | { k: "group"; loop: string; body: Node[]; reconstructed: boolean; fragment?: boolean };

export interface Parsed {
  base: Node[];
  annotation: string | null;
  alternatives: string[] | null;
  warnings: string[];
}

export type Value = number | bigint | string | Uint8Array | null | Value[];

const SCALAR = /^(u8|u16|u32|u64|u128|f32|str)(?![\w[])/;
const REPEAT = /^(u8|u16|u32|u64|u128|f32)x(\d+)(?![\w[])/;
const MAX_LOOP = 1 << 20;

type Raw =
  | { t: "scalar"; k: string; name?: string }
  | { t: "bytes" | "pad"; n: number | string }
  | { t: "group"; loop: string; body: Raw[] }
  | { t: "opaque"; text: string };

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

function tokenize(src: string, warnings: string[]): Raw[] {
  const out: Raw[] = [];
  let i = 0;
  while (i < src.length) {
    const c = src[i]!;
    if (/\s/.test(c)) {
      i++;
      continue;
    }
    if (c === "{") {
      let depth = 0;
      let j = i;
      for (; j < src.length; j++) {
        if (src[j] === "{") depth++;
        else if (src[j] === "}" && --depth === 0) break;
      }
      const m = /^x([^\s{}]+)/.exec(src.slice(j + 1));
      out.push({ t: "group", loop: m ? m[1]! : "?", body: tokenize(src.slice(i + 1, j), warnings) });
      i = j + 1 + (m ? m[0].length : 0);
      continue;
    }
    if (c === "[") {
      const j = src.indexOf("]", i);
      const text = src.slice(i, j < 0 ? src.length : j + 1);
      out.push({ t: "opaque", text });
      warnings.push(`conditional bracket syntax is not supported: ${text}`);
      i = j < 0 ? src.length : j + 1;
      continue;
    }
    let m = REPEAT.exec(src.slice(i));
    if (m) {
      for (let n = 0; n < Number(m[2]); n++) out.push({ t: "scalar", k: m[1]! });
      i += m[0].length;
      continue;
    }
    m = SCALAR.exec(src.slice(i));
    if (m) {
      out.push({ t: "scalar", k: m[1]! });
      i += m[0].length;
      continue;
    }
    m = /^(bytes|pad)\[([^\]]*)\]/.exec(src.slice(i));
    if (m) {
      const n = m[2]!;
      if (!/^\d+$/.test(n)) warnings.push(`symbolic size bytes[${n}] / pad[${n}]: read as "rest of payload"`);
      out.push({ t: m[1] as "bytes" | "pad", n: /^\d+$/.test(n) ? Number(n) : n });
      i += m[0].length;
      continue;
    }
    m = /^[A-Za-z_]\w*/.exec(src.slice(i));
    if (m) {
      const w = m[0];
      const last = out[out.length - 1];
      if (last && last.t === "scalar" && !last.name) last.name = w; // "u8 subop", "u16 flag", "u16 n1"
      else if (w === "subop") out.push({ t: "scalar", k: "u8", name: w });
      else {
        out.push({ t: "opaque", text: w });
        warnings.push(`unknown token "${w}"`);
      }
      i += m[0].length;
      continue;
    }
    const j = src.indexOf(" ", i);
    const text = src.slice(i, j < 0 ? src.length : j);
    out.push({ t: "opaque", text });
    warnings.push(`unknown token "${text}"`);
    i = j < 0 ? src.length : j;
  }
  return out;
}

const isVar = (loop: string): boolean => !/^\d+$/.test(loop);
const isScalar = (n: Node | undefined): boolean => !!n && n.k !== "group" && n.k !== "bytes" && n.k !== "pad";
/** the label without the `#K` sibling suffix */
const baseLabel = (loop: string): string => loop.replace(/#\d+$/, "");

function toNode(r: Raw): Node {
  if (r.t === "scalar") return r.name ? { k: r.k as "u8", name: r.name } : ({ k: r.k } as Node);
  if (r.t === "bytes" || r.t === "pad") return { k: r.t, n: r.n };
  if (r.t === "group") return { k: "group", loop: r.loop, body: nestLevel(r.body).nodes, reconstructed: false };
  return { k: "pad", n: 0 };
}

/** rebuild nested loops that the extractor wrote as sibling groups (R1 / R2) */
function nestLevel(items: Raw[]): { nodes: Node[]; warnings: string[] } {
  const nodes: Node[] = [];
  const warnings: string[] = [];
  const open = new Map<string, Node>();
  const topIdx = new Map<Node, number>(); // index in `nodes` of the top-level group a loop belongs to
  let tail: Node | null = null; // the group that was appended last (node, nested child or fragment)
  let tailParent: Node | null = null; // the group it continues when it is a fragment
  let sawScalarSinceGroup = false;
  let questionMarks = 0;
  for (const it of items) {
    if (it.t !== "group") {
      nodes.push(toNode(it));
      sawScalarSinceGroup = true;
      continue;
    }
    const g: Node = { k: "group", loop: it.loop, body: nestLevel(it.body).nodes, reconstructed: false };
    const base = baseLabel(g.loop);
    if (base === "?") questionMarks++;
    // R2: same variable label as an earlier group of this level, only groups in between.
    // The groups in between belong to the continued loop's body as well (6030: xv29 / x14 / xv29).
    const cont = isVar(base) && base !== "?" ? open.get(base) : undefined;
    if (cont && !sawScalarSinceGroup) {
      const start = topIdx.get(cont) ?? -1;
      let from = nodes.length;
      while (from > start + 1 && nodes[from - 1]!.k === "group") from--;
      const between = nodes.splice(from);
      for (const b of between) {
        cont.body.push(b);
        topIdx.set(b, start);
        b.reconstructed = true;
      }
      cont.body.push(g);
      cont.reconstructed = true;
      g.reconstructed = true;
      g.fragment = true;
      topIdx.set(g, start);
      tail = g;
      tailParent = cont;
      continue;
    }
    if (cont) warnings.push(`label x${g.loop} repeats after a non-group field: nesting not reconstructed`);
    // R1: the bound of g is the last scalar of the previous group's body -> g is its tail.
    // When the previous group is a fragment, its fields are siblings of the continued loop's
    // body, so g is appended to the continued loop after the fragment.
    const host = tail && tail.fragment && tailParent ? tailParent : tail;
    const lastOfTail = tail ? tail.body[tail.body.length - 1] : undefined;
    if (host && !sawScalarSinceGroup && isVar(baseLabel(host.loop)) && isVar(base) && base !== "?" &&
        isScalar(lastOfTail)) {
      host.body.push(g);
      host.reconstructed = true;
      g.reconstructed = true;
      open.set(base, g);
      topIdx.set(g, topIdx.get(host) ?? nodes.length - 1);
      tail = g;
      tailParent = null;
      sawScalarSinceGroup = false;
      continue;
    }
    if (tail && !tail.fragment && !isVar(baseLabel(tail.loop)) && isVar(base)) {
      warnings.push(`fixed group x${tail.loop} followed by x${base}: check the handler for an inner loop`);
    }
    topIdx.set(g, nodes.length);
    nodes.push(g);
    open.set(base, g);
    tail = g;
    tailParent = null;
    sawScalarSinceGroup = false;
  }
  if (questionMarks > 1) warnings.push(`${questionMarks} "x?" groups at one level: they are alternative branches or an upper bound`);
  if (nodes.filter((n) => n.k === "group").length > 1) warnings.push("more than one group at one level: check the handler for nesting");
  return { nodes, warnings };
}

/** the part before and after the first top-level occurrence of sep */
function splitOnce(src: string, sep: string): [string, string | null] {
  let depth = 0;
  for (let i = 0; i < src.length; i++) {
    const c = src[i]!;
    if (c === "{" || c === "[") depth++;
    else if (c === "}" || c === "]") depth--;
    else if (depth === 0 && src.startsWith(sep, i)) return [src.slice(0, i), src.slice(i + sep.length)];
  }
  return [src, null];
}

export function parseLayout(src: string): Parsed {
  const warnings: string[] = [];
  const alts = splitTop(src, " || ");
  if (alts.length > 1) {
    return { base: [], annotation: null, alternatives: alts, warnings: ["alternative layouts: pick one with the handler"] };
  }
  const [head, annotation] = splitTop(src, " | ");
  // "u32 subop; subop0: ...; subop1: ..." — the sub-opcode variants after the first `;`
  const [base, subNote] = splitOnce(head!, ";");
  const raw = tokenize(base, warnings);
  const nested = nestLevel(raw);
  const notes = [subNote?.trim(), annotation?.trim()].filter((x) => !!x);
  return { base: nested.nodes, annotation: notes.length ? notes.join(" | ") : null, warnings: warnings.concat(nested.warnings) };
}

// ------------------------------------------------------------------ reader / writer
export class Reader {
  readonly buf: Uint8Array;
  readonly dv: DataView;
  pos = 0;
  constructor(buf: Uint8Array) {
    this.buf = buf;
    this.dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  }
  remaining(): number {
    return this.buf.length - this.pos;
  }
  private need(n: number): void {
    if (n > this.remaining()) throw new RangeError(`layout overrun: need ${n}, have ${this.remaining()}`);
  }
  u8(): number {
    this.need(1);
    return this.dv.getUint8(this.pos++);
  }
  u16(): number {
    this.need(2);
    const v = this.dv.getUint16(this.pos, true);
    this.pos += 2;
    return v;
  }
  u32(): number {
    this.need(4);
    const v = this.dv.getUint32(this.pos, true);
    this.pos += 4;
    return v;
  }
  u64(): bigint {
    this.need(8);
    const v = this.dv.getBigUint64(this.pos, true);
    this.pos += 8;
    return v;
  }
  u128(): bigint {
    this.need(16);
    const lo = this.dv.getBigUint64(this.pos, true);
    const hi = this.dv.getBigUint64(this.pos + 8, true);
    this.pos += 16;
    return (hi << 64n) | lo;
  }
  f32(): number {
    this.need(4);
    const v = this.dv.getFloat32(this.pos, true);
    this.pos += 4;
    return v;
  }
  bytes(n: number): Uint8Array {
    this.need(n);
    const v = this.buf.subarray(this.pos, this.pos + n);
    this.pos += n;
    return v;
  }
  skip(n: number): void {
    this.need(n);
    this.pos += n;
  }
  str(): string {
    const end = this.buf.indexOf(0, this.pos);
    const stop = end < 0 ? this.buf.length : end;
    const s = new TextDecoder().decode(this.buf.subarray(this.pos, stop));
    this.pos = Math.min(stop + 1, this.buf.length);
    return s;
  }
}

export class Writer {
  private buf = new Uint8Array(256);
  private dv = new DataView(this.buf.buffer);
  private len = 0;
  private need(n: number): void {
    if (this.len + n <= this.buf.length) return;
    let cap = this.buf.length * 2;
    while (cap < this.len + n) cap *= 2;
    const nb = new Uint8Array(cap);
    nb.set(this.buf.subarray(0, this.len));
    this.buf = nb;
    this.dv = new DataView(nb.buffer);
  }
  u8(v: number): void {
    this.need(1);
    this.buf[this.len++] = v & 0xff;
  }
  u16(v: number): void {
    this.need(2);
    this.dv.setUint16(this.len, v & 0xffff, true);
    this.len += 2;
  }
  u32(v: number): void {
    this.need(4);
    this.dv.setUint32(this.len, v >>> 0, true);
    this.len += 4;
  }
  u64(v: bigint): void {
    this.need(8);
    this.dv.setBigUint64(this.len, v, true);
    this.len += 8;
  }
  u128(v: bigint): void {
    this.need(16);
    this.dv.setBigUint64(this.len, v & 0xffffffffffffffffn, true);
    this.dv.setBigUint64(this.len + 8, v >> 64n, true);
    this.len += 16;
  }
  f32(v: number): void {
    this.need(4);
    this.dv.setFloat32(this.len, v, true);
    this.len += 4;
  }
  bytes(b: Uint8Array): void {
    this.need(b.length);
    this.buf.set(b, this.len);
    this.len += b.length;
  }
  pad(n: number): void {
    this.need(n);
    this.buf.fill(0, this.len, this.len + n);
    this.len += n;
  }
  str(s: string): void {
    this.bytes(new TextEncoder().encode(s));
    this.u8(0);
  }
  done(): Uint8Array {
    return this.buf.slice(0, this.len);
  }
}

interface Level {
  last: number | bigint | null; // last scalar read at this level
  lastKind: string | null;
  named: Map<string, number | bigint>;
}

function sizeOf(n: number | string, r: Reader): number {
  return typeof n === "number" ? n : r.remaining();
}

function readScalar(r: Reader, k: string): Value {
  if (process.env.LAYOUT_TRACE) console.error(`  ${k} @${r.pos}`);
  switch (k) {
    case "u8": return r.u8();
    case "u16": return r.u16();
    case "u32": return r.u32();
    case "u64": return r.u64();
    case "u128": return r.u128();
    case "f32": return r.f32();
    default: return r.str();
  }
}

/** is v the all-ones value of a link field of type kind? */
function isSentinel(v: number | bigint | null, kind: string | null): boolean {
  if (v === null) return true;
  if (typeof v === "bigint") return kind === "u64" ? v === 0xffffffffffffffffn : false;
  switch (kind) {
    case "u8": return v === 0xff;
    case "u16": return v === 0xffff;
    case "u32": return v === 0xffffffff;
    case "u64": return v === -1;
    default: return false;
  }
}

function readNodes(r: Reader, nodes: Node[], lvl: Level): Value[] {
  const out: Value[] = [];
  for (let i = 0; i < nodes.length; i++) {
    const n = nodes[i]!;
    if (n.k !== "group" && n.k !== "bytes" && n.k !== "pad") {
      const v = readScalar(r, n.k);
      out.push(v);
      if (typeof v === "number" || typeof v === "bigint") {
        lvl.last = v;
        lvl.lastKind = n.k;
      }
      if (n.name && (typeof v === "number" || typeof v === "bigint")) lvl.named.set(n.name, v);
      continue;
    }
    if (n.k === "bytes") {
      if (process.env.LAYOUT_TRACE) console.error(`  bytes[${n.n}] @${r.pos}`);
      out.push(r.bytes(sizeOf(n.n, r)));
      continue;
    }
    if (n.k === "pad") {
      r.skip(sizeOf(n.n, r));
      out.push(null);
      continue;
    }
    // group
    const items: Value[] = [];
    const base = baseLabel(n.loop);
    if (n.fragment) {
      // the rest of an earlier loop's body: one pass per iteration of that loop, same level
      out.push(readNodes(r, n.body, lvl) as unknown as Value);
      continue;
    }
    const inner: Level = { last: null, lastKind: null, named: new Map() };
    let body = n.body;
    if (/^\d+$/.test(base)) {
      for (let c = 0; c < Number(base); c++) items.push(readNodes(r, body, inner) as unknown as Value);
    } else if (base === "?" || base === "~" || /^~\d+$/.test(base)) {
      for (let c = 0; r.remaining() > 0 && c < MAX_LOOP; c++) {
        const mark = r.pos;
        try {
          items.push(readNodes(r, body, inner) as unknown as Value);
        } catch (e) {
          if (e instanceof RangeError) {
            if (process.env.LAYOUT_DEBUG) console.error(`x? stop at ${r.pos}: ${(e as Error).message}`);
            r.pos = mark;
            break;
          }
          throw e;
        }
        if (r.pos === mark) break;
      }
    } else if (base === "!=-1") {
      // chain: the scalar in front of the group is the first link
      let link: number | bigint | null = lvl.last;
      let lk: string | null = lvl.lastKind;
      if (link === null) {
        const first = body[0];
        if (isScalar(first)) {
          const v = readScalar(r, (first as { k: string }).k);
          link = typeof v === "number" || typeof v === "bigint" ? v : null;
          lk = (first as { k: string }).k;
          items.push(v);
          body = body.slice(1);
        }
      }
      for (let c = 0; !isSentinel(link, lk) && c < MAX_LOOP; c++) {
        items.push(readNodes(r, body, inner) as unknown as Value);
        link = inner.last;
        lk = inner.lastKind;
      }
    } else {
      const capped = /^([A-Za-z_][\w.]*)~(\d+)$/.exec(base);
      const key = capped ? capped[1]! : base;
      let bound = lvl.named.get(key) ?? lvl.last;
      if (process.env.LAYOUT_TRACE) console.error(`  group x${n.loop} @${r.pos} bound=${bound}`);
      if (bound === null || bound === undefined) {
        // no scalar in front of the group: the first scalar inside it is the count
        const first = body[0];
        if (isScalar(first)) {
          const v = readScalar(r, (first as { k: string }).k);
          bound = typeof v === "number" || typeof v === "bigint" ? v : 0;
          items.push(v);
          body = body.slice(1);
        } else bound = 0;
      }
      let count = typeof bound === "bigint" ? Number(bound) : bound;
      if (capped) count = Math.min(count, Number(capped[2]));
      for (let c = 0; c < count && c < MAX_LOOP; c++) items.push(readNodes(r, body, inner) as unknown as Value);
    }
    out.push(items);
  }
  return out;
}

function writeNodes(w: Writer, nodes: Node[], vals: Value[]): void {
  let i = 0;
  for (const n of nodes) {
    const v = vals[i++];
    if (n.k === "group") {
      const base = baseLabel(n.loop);
      if (n.fragment) {
        writeNodes(w, n.body, (v ?? []) as Value[]);
        continue;
      }
      const items = (v ?? []) as Value[];
      let body = n.body;
      let head: Value | undefined;
      if (!/^\d+$/.test(base) && items.length > 0 && !Array.isArray(items[0]) && isScalar(body[0])) {
        // the count was read from inside the group
        head = items.shift() as Value;
        body = body.slice(1);
      }
      if (head !== undefined) writeNodes(w, body.slice(0, 1), [head]);
      const count = /^\d+$/.test(base) ? Number(base) : items.length;
      for (let c = 0; c < count; c++) writeNodes(w, body, (items[c] ?? []) as Value[]);
      continue;
    }
    if (n.k === "bytes") w.bytes((v ?? new Uint8Array(0)) as Uint8Array);
    else if (n.k === "pad") w.pad(typeof n.n === "number" ? n.n : ((v as Uint8Array)?.length ?? 0));
    else if (n.k === "str") w.str(v as string);
    else if (n.k === "u8") w.u8(v as number);
    else if (n.k === "u16") w.u16(v as number);
    else if (n.k === "u32") w.u32(v as number);
    else if (n.k === "u64") w.u64(v as bigint);
    else if (n.k === "u128") w.u128(v as bigint);
    else if (n.k === "f32") w.f32(v as number);
  }
}

export function readLayout(
  payload: Uint8Array,
  p: Parsed,
): { values: Value[]; warnings: string[]; complete: boolean } {
  const r = new Reader(payload);
  const warnings = p.warnings.slice();
  let values: Value[] = [];
  let complete = true;
  try {
    values = readNodes(r, p.base, { last: null, lastKind: null, named: new Map() });
    if (r.remaining() !== 0) warnings.push(`${r.remaining()} trailing byte(s) after the layout`);
  } catch (e) {
    if (!(e instanceof RangeError)) throw e;
    // the payload is shorter than the layout: report it instead of throwing
    complete = false;
    warnings.push(`payload is too short for the layout at offset ${r.pos}: ${(e as Error).message}`);
  }
  return { values, warnings, complete };
}

export function writeLayout(values: Value[], p: Parsed): Uint8Array {
  const w = new Writer();
  writeNodes(w, p.base, values);
  return w.done();
}

/** compact rendering of a parsed layout (used by the tests); fragments are shown inline */
export function renderNodes(nodes: Node[]): string {
  return nodes
    .map((n) => {
      if (n.k === "group") {
        const inner = renderNodes(n.body);
        return n.fragment ? inner : `{${inner}}x${n.loop}`;
      }
      if (n.k === "bytes" || n.k === "pad") return `${n.k}[${n.n}]`;
      return n.name ? `${n.k} ${n.name}` : n.k;
    })
    .join(" ");
}
