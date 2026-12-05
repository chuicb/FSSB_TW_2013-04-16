// 迴圈型變長：抽取器最容易誤判成「固定長度」的一類。
//
// 抽取器只看 handler 本體「有幾個讀取呼叫」，沒看迴圈次數，所以：
//   1300 被判成 4   （實際 2 + 2×N）
//   6601 被判成 32  （實際 12 + 18×N）
//   6621 被判成 8   （實際固定 48，for i<6）
//   1101 被判成 52  （實際 28 + nameLen）
//   1103 被判成 56  （實際 4 + count×(24+nameLen)）
//   6707 被判成 108 （實際 4 + 104×N）
import { strictEqual } from 'node:assert';
import { lookup, lengthWithValues } from '../src/schemas.ts';

const L = (op: number, dir: 'c2s' | 's2c', vals: any) => {
  const s = lookup(op);
  strictEqual(!!s, true, `${op} 要有 schema`);
  const v = (s as any)[dir][0];
  return lengthWithValues(v, vals);
};

// ---- 1300：u8 slot + u8 count + (u8,u8)×count ----
strictEqual(!!lookup(1300)!.s2c![0].repeat, true, '1300 要有 repeat');
for (const n of [0, 1, 2, 9, 50]) {
  strictEqual(L(1300, 's2c', { count: n }), 2 + 2 * n, `1300 N=${n}`);
}

// ---- 6601：u32×3 + (u16 + u32×4)×count ----
strictEqual(!!lookup(6601)!.s2c![0].repeat, true, '6601 要有 repeat');
for (const n of [0, 1, 5, 10]) {
  strictEqual(L(6601, 's2c', { count: n }), 12 + 18 * n, `6601 N=${n}`);
}

// ---- 6621：6 組 (u32,u32)，固定 48 ----
const s6621 = lookup(6621)!;
strictEqual(s6621.s2c![0].fields.length, 12, '6621 有 12 個欄位');
strictEqual(L(6621, 's2c', {}), 48, '6621 固定 48');

// ---- 6707：u32 count + count×104 ----
strictEqual(!!lookup(6707)!.s2c![0].repeat, true, '6707 要有 repeat');
for (const n of [0, 1, 3]) {
  strictEqual(L(6707, 's2c', { count: n }), 4 + 104 * n, `6707 N=${n}`);
}

// ---- 1101：28 + nameLen（變長字串）----
strictEqual(L(1101, 's2c', { nameLen: 0 }), 28, '1101 nameLen=0');
strictEqual(L(1101, 's2c', { nameLen: 10 }), 38, '1101 nameLen=10');
strictEqual(L(1101, 's2c', { nameLen: 20 }), 48, '1101 nameLen=20');

// ---- 1103：u32 count + count×(28+nameLen) ----
strictEqual(!!lookup(1103)!.s2c![0].repeat, true, '1103 要有 repeat');
// 每筆 = u16+u16+u32+nameLen+u32×4+f32 = 28 + nameLen
const PER1103 = (nameLen: number) => 28 + nameLen;
strictEqual(L(1103, 's2c', { count: 0, nameLen: 5 }), 4, '1103 count=0');
strictEqual(L(1103, 's2c', { count: 1, nameLen: 5 }), 4 + PER1103(5), '1103 count=1');
strictEqual(L(1103, 's2c', { count: 2, nameLen: 5 }), 4 + 2 * PER1103(5), '1103 count=2');

// ---- 6708 不能壞 ----
// 6708 = 102 + 48×N；f24 == 0xffffffff 時才多 8 bytes 尾段
strictEqual(L(6708, 's2c', { count: 1 }), 150, '6708 N=1（無尾段）');
strictEqual(L(6708, 's2c', { count: 2 }), 198, '6708 N=2（無尾段）');
strictEqual(L(6708, 's2c', { count: 1, f24: 0xffffffff }), 158, '6708 N=1 + 尾段');
strictEqual(L(6708, 's2c', { count: 2, f24: 0xffffffff }), 206, '6708 N=2 + 尾段');

console.log('varlen: 24 PASS');
