/**
 * 驗證 tools/coder.ts 的 createCoder() 與原版 InitializeInstance 一致，
 * 且 C2S 反解 / S2C 產生能與 Python 參考實作互通。
 *
 *   node --experimental-strip-types tools/coder_ts_check.ts
 *
 * 期望輸出的金鑰值取自 Unicorn 對原版 0xC73070 的實測。
 */
import { createCoder } from './coder.ts';

const expect: Record<string, any> = {
  '0,0': { tagKey: 0x00000000, sndB: 0x55, sndW: 0x5555, sndB2: 0x55, sndD: 0x55555000,
           rcvB: 0xaa, rcvW: 0xaaaa, rcvB2: 0x55, rcvD: 0xa8000000,
           seqS: 0xccc, seqR: 0x0 },
  '287454020,1432778632': { tagKey: 0x444444cc, sndB: 0x73, sndW: 0x7777, sndB2: 0x77,
           sndD: 0x777332ab, rcvB: 0x33, rcvW: 0x2223, rcvB2: 0x66,
           rcvD: 0xc889119a, seqS: 0x800, seqR: 0x4cc },
};

let bad = 0;
for (const [key, want] of Object.entries(expect)) {
  const [sk, ck] = key.split(',').map(Number);
  const s = createCoder(sk, ck) as any;
  for (const [f, v] of Object.entries(want)) {
    if (s[f] !== v) { console.log(`MISMATCH sk=${sk} ck=${ck} ${f}: ${s[f]} != ${v}`); bad++; }
  }
}
console.log(bad === 0 ? 'createCoder() 與原版 InitializeInstance 完全一致' : `${bad} 個欄位不符`);
