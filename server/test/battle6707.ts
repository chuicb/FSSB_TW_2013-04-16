// 6707：全體球員位置／速度快照 —— 4 + 104×N
//
// 這支本來被抽取器判成固定 108 bytes。反組譯 sub_A31A50 才發現它是
// 迴圈：u32 count，然後 count 次 (u32 playerId + u32 flag + 24×f32)。
// 每筆 4 + 4 + 96 = 104。
import { deepStrictEqual, strictEqual } from 'node:assert';
import { lookup, lengthWithValues } from '../src/schemas.ts';

const PER = 104;
const schema = lookup(6707);
strictEqual(!!schema, true, '6707 要有 schema');
const v = schema!.s2c![0];

strictEqual(!!v.repeat, true, '6707 要有 repeat（變長）');
strictEqual(v.repeat!.item.length, 26, '每筆 26 個欄位');
strictEqual(v.fixedLength, undefined, '有 repeat 就沒有固定長度');

// 每筆的位元組數
const itemBytes = v.repeat!.item.reduce((a, x) => {
  return a + ({ u32: 4, u8: 1, u16: 2, f32: 4 }[x.type] ?? 0);
}, 0);
strictEqual(itemBytes, PER, `每筆 ${PER} bytes`);

// 與反組譯的讀取次數對照：sub_C6F260 ×1 + sub_C6F1A0 ×1 + sub_C6F2C0 ×24
strictEqual(4 + 4 + 24 * 4, PER, '4(playerId) + 4(flag) + 24×4(f32) = 104');

for (const n of [1, 2, 3, 5, 10]) {
  strictEqual(lengthWithValues(v, { count: n }), 4 + PER * n,
              `N=${n} 的長度`);
}

strictEqual(lengthWithValues(v, { count: 0 }), 4, 'N=0 只剩 count');

console.log('battle6707: 14 PASS');
