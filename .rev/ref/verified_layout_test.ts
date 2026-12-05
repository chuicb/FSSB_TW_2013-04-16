// 人工核對 layout 的合成封包測試；不是實機封包。
// node --experimental-strip-types .rev/ref/verified_layout_test.ts
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { parseLayout, readLayout, writeLayout } from "./layout.ts";
import { decodeLoginResult, encodeLoginResult } from "../../server/src/protocol/login.ts";

const data = JSON.parse(readFileSync(new URL("../verified_layouts.json", import.meta.url), "utf8"));
const rename = data.entries.find((e: any) => e.id === "popup-rename-confirm");
const pcbang = data.entries.find((e: any) => e.id === "createchar-pcbang");
let tests = 0;
function check(layout: string, bytes: Buffer) {
  const p = parseLayout(layout);
  const r = readLayout(bytes, p);
  assert.equal(r.complete, true);
  // The generic parser warns about the two sibling groups. Their separation was checked
  // against Src's position in this handler; retain the warning in the parser itself.
  assert.deepEqual(r.warnings, layout === pcbang.layout
    ? ["more than one group at one level: check the handler for nesting"] : []);
  assert.deepEqual(Buffer.from(writeLayout(r.values, p)), bytes);
  // Every truncated prefix must fail, not silently consume an unrelated branch.
  for (let n = 0; n < bytes.length; n++) {
    assert.equal(readLayout(bytes.subarray(0, n), p).complete, false, `truncated at ${n}: ${layout}`);
  }
  const extra = readLayout(Buffer.concat([bytes, Buffer.from([0xFE])]), p);
  assert.equal(extra.complete, true);
  assert.ok(extra.warnings.some(w => w.includes("1 trailing byte")));
  tests++;
  return r.values;
}

// Ground truth offsets below are independent of the JSON fields, from C pointer arithmetic.
for (let op = 0; op <= 5; op++) {
  const branch = rename.branches.find((b: any) => b.values.includes(op));
  const first = op < 2 ? 8 : 4;
  const second = op < 2 ? 23 : op < 4 ? 21 : 19;
  const width = op === 2 || op === 3 ? 17 : 15;
  const end = second + width;
  assert.equal(branch.minimum_bytes, end);
  assert.deepEqual(branch.fields.filter((f: any) => f.type === "bytes").map((f: any) => [f.offset, f.size]), [[first, width], [second, width]]);
  const b = Buffer.alloc(end);
  b.writeUInt32LE(op, 0);
  if (op < 2) b.writeUInt32LE(0x87654321, 4);
  b.fill(0xA5, first, first + width); // no NUL: copies are raw bytes
  b.fill(0x5A, second, end);
  const v = check(branch.layout, b);
  // Historical concatenation consumes mutually exclusive arms and overruns every fixture.
  const legacy = parseLayout("u32 u32 bytes[15] bytes[15] bytes[17] bytes[17] bytes[15] bytes[15]");
  assert.equal(readLayout(b, legacy).complete, false);
  assert.equal(v[0], op);
  if (op < 2) assert.equal(v[1], 0x87654321);
  assert.deepEqual(Buffer.from(v[v.length - 2] as Uint8Array), b.subarray(first, first + width));
  assert.deepEqual(Buffer.from(v[v.length - 1] as Uint8Array), b.subarray(second, end));
}
for (const op of [6, 255, 0xFFFFFFFF]) {
  assert.equal(rename.branches.find((b: any) => b.values.includes(op)), undefined);
}

// Direct byte builder follows Src += 4; deliberately does not use the layout writer.
// Vary outer and per-record inner counts, including zero. Distinct values expose wrong bounds.
for (const count of [0, 1, 3]) {
  for (const counts of [[], [0], [1], [0, 2], [2, 0, 3]]) {
    const words = [101, 102, 103, 104, count];
    for (let i = 0; i < count; i++) words.push(200 + i);
    const countOffset = words.length * 4;
    assert.equal(countOffset, 20 + 4 * count);
    words.push(counts.length);
    for (let j = 0; j < counts.length; j++) {
      words.push(300 + j, 400 + j, counts[j]!);
      for (let k = 0; k < counts[j]!; k++) words.push(500 + 10 * j + k);
    }
    const b = Buffer.alloc(words.length * 4);
    words.forEach((v, i) => b.writeUInt32LE(v, 4 * i));
    assert.equal(b.length, 24 + 4 * count + counts.reduce((s, n) => s + 12 + 4 * n, 0));
    const v = check(pcbang.layout, b);
    assert.equal(v[4], count);
    assert.deepEqual(v[5], Array.from({ length: count }, (_, i) => [200 + i]));
    assert.equal(v[6], counts.length);
    assert.deepEqual(v[7], counts.map((n, j) => [300 + j, 400 + j, n, Array.from({ length: n }, (_, k) => [500 + 10 * j + k])]));
  }
}
// Login 1004: independent byte fixtures, manual DSL, and the unregistered server codec.
const login = data.entries.find((e: any) => e.id === "login-result");
assert.deepEqual(login.selector, { offset: 0, type: "i32" });
assert.equal(login.branches[0].count_offset, 35);
for (const count of [0, 1, 3]) {
  const b = Buffer.alloc(77 + 8 * count);
  b.fill(0x41, 4, 24);
  b.writeInt32LE(-3, 25);
  b.writeUInt32LE(2, 29);
  b[33] = 17; b[34] = 2;
  b.writeInt32LE(count, 35);
  for (let i = 0; i < count; i++) {
    b.writeUInt32LE(i, 39 + 8 * i);
    b.writeInt32LE(-100 - i, 43 + 8 * i);
  }
  b.fill(0xa7, 39 + 8 * count, 76 + 8 * count);
  b[76 + 8 * count] = 1;
  const values = check(login.branches[0].layout, b);
  assert.equal(values[6], count);
  assert.deepEqual(Buffer.from(encodeLoginResult(decodeLoginResult(b))), b);
}
for (const [branch, status, length] of [[1, -50, 132], [2, -2, 4]]) {
  const b = Buffer.alloc(length!);
  b.writeInt32LE(status!);
  check(login.branches[branch!].layout, b);
  assert.deepEqual(Buffer.from(encodeLoginResult(decodeLoginResult(b))), b);
}
console.log(`OK: ${tests} synthetic payloads; all truncated prefixes rejected; trailing bytes reported; unknown rename selectors not matched`);
