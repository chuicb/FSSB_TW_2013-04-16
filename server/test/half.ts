/**
 * half-float 位元一致性測試（對照原版 `sub_9A7F70` 的實測輸出）。
 *   node --experimental-strip-types server/test/half.ts
 * 向量重生：python3 tools/gen_half_vectors.py
 */
import { readFileSync } from 'node:fs';
import { decodeHalf, encodeHalf } from '../src/half.ts';

interface V { f: number; bits: number; half: number }
const vecs: V[] = JSON.parse(readFileSync(new URL('./half_vectors.json', import.meta.url), 'utf8'));

let bad = 0;
for (const v of vecs) {
  const h = encodeHalf(v.f);
  if (h !== v.half) { console.log(`編碼不符 ${v.f}: 得 ${h.toString(16)} 期望 ${v.half.toString(16)}`); bad++; continue; }
  // 解碼期望值：照原版組語重算（half==0 是特例，直接回 0.0）
  const back = decodeHalf(h);
  const want = h === 0 ? 0 : (() => {
    const sign = (h & 0x8000) >>> 15;
    const exp = ((h & 0x7fff) >>> 11) - 7 + 127;
    const bits = ((sign << 31) | (exp << 23) | ((h & 0x7ff) << 12)) >>> 0;
    const dv = new DataView(new ArrayBuffer(4));
    dv.setUint32(0, bits, true);
    return dv.getFloat32(0, true);
  })();
  if (bytesOf(back) !== bytesOf(want)) {
    console.log(`解碼不符 half=${h.toString(16)} 得 ${back} 期望 ${want}`); bad++;
  }
}
function bytesOf(f: number) {
  const b = new DataView(new ArrayBuffer(4)); b.setFloat32(0, f, true);
  return b.getUint32(0, true);
}
console.log(bad === 0 ? `PASS: ${vecs.length} 組 half-float 位元一致` : `${bad} 項不符`);
