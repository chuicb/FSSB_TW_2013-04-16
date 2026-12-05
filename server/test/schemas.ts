/**
 * 欄位表 vs 反編譯碼的長度一致性檢查。
 *   node --experimental-strip-types server/test/schemas.ts
 */
import { fixedLength, lookup, pick } from '../src/schemas.ts';
import { schemas } from '../src/schemas.ts';
import { readFileSync } from 'node:fs';
import { Reader, Writer } from '../src/codec.ts';
import { encodeHalf, decodeHalf } from '../src/half.ts';

let bad = 0;
const check = (ok: boolean, what: string) => { if (!ok) { console.log('FAIL:', what); bad++; } };

// 1. 1001：兩種模式的固定長度必須是 spec 記載的 9 / 15 bytes
const p1001 = lookup(1001)!;
check(fixedLength(pick(p1001.c2s, true)) === 9, '1001 壓縮開應為 9 bytes');
check(fixedLength(pick(p1001.c2s, false)) === 15, '1001 壓縮關應為 15 bytes');
check(fixedLength(pick(p1001.s2c, true)) === 9, '1001 S2C 壓縮開應為 9 bytes');
check(fixedLength(pick(p1001.s2c, false)) === 15, '1001 S2C 壓縮關應為 15 bytes');

// 2. 1001 往返：壓縮模式下座標必須能還原到 half 精度
for (const compressed of [true, false]) {
  const v = pick(p1001.c2s, compressed)!;
  const w = new Writer(compressed).struct(v.fields, { a: 1, b: 2, c: 3, x: 12.5, y: -300.25, z: 0 });
  const body = w.build();
  check(body.length === (compressed ? 9 : 15), `1001 寫出長度 ${body.length}（compressed=${compressed}）`);
  const r = new Reader(body, compressed).struct(v.fields);
  check(r.a === 1 && r.b === 2 && r.c === 3, '1001 前三欄往返');
  if (compressed) {
    check(r.x === decodeHalf(encodeHalf(12.5)), `1001 x half 往返：${r.x}`);
    check(Math.abs(r.y - -300.25) < 1, `1001 y half 近似：${r.y}`);
  } else {
    check(r.x === 12.5 && r.y === -300.25, '1001 f32 往返');
  }
}

// 3. 1102：兩個方向都固定 4 bytes
check(fixedLength(pick(lookup(1102)!.c2s, false)) === 4, '1102 C2S 應為 4 bytes');
check(fixedLength(pick(lookup(1102)!.s2c, false)) === 4, '1102 S2C 應為 4 bytes');

// 4. 1103：C2S 固定 4 bytes；S2C 開頭是數量
check(fixedLength(pick(lookup(1103)!.c2s, false)) === 4, '1103 C2S 應為 4 bytes');

// 5. 1101 C2S：可變長（含 bytes），fixedLength 應回 undefined
check(fixedLength(pick(lookup(1101)!.c2s, false)) === undefined, '1101 C2S 應為變長');

// 6. 跨檔案一致性：TS 欄位表算出的固定長度，必須等於 Python 抽取結果
//    （tools/spec_fields.json）。這是唯一能保證兩邊不會各自走偏的方法。
type PyField = [string, string];
interface PyVariant { cond: string | null; fields: PyField[] }
interface PyEntry { op: number; c2s?: { func: string; variants: PyVariant[] }[] }
const SIZE: Record<string, number> = { i8: 1, u8: 1, i16: 2, u16: 2, i32: 4, u32: 4, f32: 4, bytes: 0 };
const py: Record<string, PyEntry> = JSON.parse(
  readFileSync(new URL('../../tools/spec_fields.json', import.meta.url), 'utf8'));

function pyFixed(fields: PyField[]): number | undefined {
  let n = 0;
  for (const [t] of fields) {
    if (SIZE[t] === undefined || SIZE[t] === 0) return undefined;
    n += SIZE[t];
  }
  return n;
}

let compared = 0;
for (const s of schemas) {
  const entry = py[String(s.op)];
  if (!entry?.c2s?.length) continue;
  // 同一個 op 可能有多個 C2S 寫入端（練習版／對戰版），長度可能不同；
  // 只要 TS 的長度命中其中任何一個就算一致。
  const accepted = new Set<number>();
  for (const site of entry.c2s) {
    for (const v of site.variants) {
      const n = pyFixed(v.fields);
      if (n !== undefined) accepted.add(n);
    }
  }
  if (accepted.size === 0) continue;             // 全是變長，跳過
  for (const c of [true, false]) {
    const mine = fixedLength(pick(s.c2s, c));
    if (mine === undefined) continue;
    compared++;
    if (!accepted.has(mine)) {
      console.log(`FAIL: op ${s.op} compressed=${c} TS=${mine} 允許=${[...accepted].join('/')}`);
      bad++;
    }
  }
}
console.log(`  跨檔案比對 ${compared} 組固定長度`);

console.log(bad === 0 ? 'PASS: 欄位表與 spec 長度一致' : `${bad} 項不符`);
