/**
 * 固定向量測試：把 Python 參考實作（已對原版驗證）算出的位元組硬編碼進來，
 * 確保 TypeScript 版與 Python 版永遠同步。
 *
 *   node --experimental-strip-types server/test/coder_vectors.ts
 *
 * 向量異動時要重跑：
 *   python3 tools/gen_vectors.py > /dev/null
 */
import { createCoder, decodeC2S, decodeS2C, encodeC2S, encodeS2C } from '../src/coder.ts';

interface Vector {
  /** 產生此向量前，同一連線上已先送出的封包數（用來驗證增量累加） */
  pre: number;
  skey: number; ckey: number;
  op: number;
  payload: string;      // hex
  c2s: string;          // 原版 sub_C78BA0 產生的 wire（同一連線連續第 n 包）
  s2c: string;          // 伺服器 encodeS2C 產生、客戶端讀得懂
}

// 用 node:fs 讀檔，Bun 與 Node 都能跑
import { readFileSync } from 'node:fs';
const vectors: Vector[] = JSON.parse(
  readFileSync(new URL('./vectors.json', import.meta.url), 'utf8'),
);

let fails = 0;
const hex = (b: Uint8Array) => Buffer.from(b).toString('hex');
const unhex = (s: string) => new Uint8Array(Buffer.from(s, 'hex'));

for (const [i, v] of vectors.entries()) {
  const payload = unhex(v.payload);
  // C2S：客戶端 encodeC2S 必須等於原版位元組；伺服器 decodeC2S 要還原
  const cli = createCoder(v.skey, v.ckey);
  for (let n = 0; n < v.pre; n++) encodeC2S(cli, 1001, new Uint8Array(0));  // 先送出 pre 包
  const srv = createCoder(v.skey, v.ckey);
  for (let n = 0; n < v.pre; n++) encodeC2S(srv, 1001, new Uint8Array(0));  // 解碼側同步累加
  const gotC2S = encodeC2S(cli, v.op, payload);
  if (hex(gotC2S) !== v.c2s) { console.log(`#${i} C2S 位元不符\n  期望 ${v.c2s}\n  實得 ${hex(gotC2S)}`); fails++; }
  const back = decodeC2S(srv, unhex(v.c2s), unhex(v.c2s).length - 8);
  if (back.kind !== v.op || hex(back.payload) !== v.payload) { console.log(`#${i} C2S 反解失敗`); fails++; }

  // S2C：伺服器 encodeS2C 必須等於向量；客戶端 decodeS2C 要還原
  const srv2 = createCoder(v.skey, v.ckey);
  const gotS2C = encodeS2C(srv2, v.op, payload);
  if (hex(gotS2C) !== v.s2c) { console.log(`#${i} S2C 位元不符\n  期望 ${v.s2c}\n  實得 ${hex(gotS2C)}`); fails++; }
  const cli2 = createCoder(v.skey, v.ckey);
  const back2 = decodeS2C(cli2, unhex(v.s2c));
  if (back2.op !== v.op || hex(back2.payload) !== v.payload) { console.log(`#${i} S2C 解碼失敗`); fails++; }
}

console.log(fails === 0 ? `PASS: ${vectors.length} 組固定向量` : `${fails} 項失敗`);
