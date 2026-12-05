/**
 * 端到端握手 + 多封包往返（單一 process，不連網）。
 *   node --experimental-strip-types server/test/handshake.ts
 *
 * 客戶端模型 = `createCoder` + `encodeC2S` + `decodeS2C`（原版方向）
 * 伺服器     = `session.feed` + `decodeC2S` + `encodeS2C`
 */
import { createCoder, decodeS2C, encodeC2S, keysFromHandshake, MsgKind, type Coder } from '../src/coder.ts';
import { parseInner } from '../src/framing.ts';
import { feed, newSession } from '../src/session.ts';

let fails = 0;
const check = (ok: boolean, what: string) => { if (!ok) { console.log('FAIL:', what); fails++; } };
const eq = (a: Uint8Array, b: Uint8Array) => a.length === b.length && a.every((v, i) => v === b[i]);

// --- 1. kind=10 → 伺服器回 kind=11 ------------------------------------
const cli = createCoder(0, 0);
const s = newSession();
let r = feed(s, encodeC2S(cli, MsgKind.ClientKeyRequest, new Uint8Array(0)));
check(r.out.length === 1, '伺服器應回 1 個封包');
const keyPkt = decodeS2C(createCoder(0, 0), r.out[0]);
check(keyPkt.op === MsgKind.ServerKey, `回包種類應為 11，實得 ${keyPkt.op}`);
check(keyPkt.payload.length >= 11, '金鑰包本體需 ≥ 11 bytes');
const { skey, ckey } = keysFromHandshake(keyPkt.payload);
console.log(`握手金鑰 skey=${skey.toString(16)} ckey=${ckey.toString(16)}`);
check(s.phase === 'awaitKeyAck', `收到 kind=10 後應為 awaitKeyAck，實得 ${s.phase}`);

// --- 2. 客戶端重建 coder，用新金鑰送 kind=12 ----------------------------
const cli2: Coder = createCoder(skey, ckey);
r = feed(s, encodeC2S(cli2, MsgKind.KeyAck, new Uint8Array(0)));
check(r.events.includes('key-ack'), `kind=12 應被認出，事件=${r.events}`);
check(s.phase === 'ready', `換金鑰後應為 ready，實得 ${s.phase}`);

// --- 3. 正常封包往返（含 opcode > 0xFF 與變長 payload）-----------------
const ops = [1001, 1103, 6600, 20005, 6501, 6704, 1305];
const payloads = [
  new Uint8Array([1, 2, 3]), new Uint8Array(0), new Uint8Array(9).fill(7),
  new Uint8Array(2), new Uint8Array(20).fill(0xab), new Uint8Array(1),
  new Uint8Array(33).fill(0x5a),
];
const cliTx: Coder = createCoder(skey, ckey);
encodeC2S(cliTx, MsgKind.KeyAck, new Uint8Array(0));   // 客戶端送過 kind=12 後 seqS 已前進
for (let i = 0; i < ops.length; i++) {
  r = feed(s, encodeC2S(cliTx, ops[i], payloads[i]));
  // 注意：session 把 C2S 的內層 kind 當 opcode 回報（伺服器本身不解析 opcode）
  check(r.events.some((e) => e === `op ${ops[i]} len ${payloads[i].length}`),
        `C2S #${i} op ${ops[i]} 未正確解析：${JSON.stringify(r.events)}`);
}

const srvRx: Coder = createCoder(skey, ckey);
const cliRx: Coder = createCoder(skey, ckey);
const { encodeS2C } = await import('../src/coder.ts');
for (let i = 0; i < ops.length; i++) {
  const w = encodeS2C(srvRx, ops[i], payloads[i]);
  const got = decodeS2C(cliRx, w);
  check(got.op === ops[i] && eq(got.payload, payloads[i]), `S2C #${i} op=${ops[i]} 往返失敗（得 ${got.op}）`);
}

// --- 4. 交錯（真實連線是同一個 socket 兩方向交錯）---------------------
const cliMix = createCoder(skey, ckey);
const srvMix = createCoder(skey, ckey);
for (let i = 0; i < 6; i++) {
  const p = new Uint8Array(i * 3).fill(i);
  feed(s, encodeC2S(cliMix, 1001, p));
  const w = encodeS2C(srvMix, 1001 + i, p);
  const got = decodeS2C(cliMix, w);
  check(got.op === 1001 + i && eq(got.payload, p), `交錯 #${i} 失敗`);
}

// --- 5. checksum 驗證 ---------------------------------------------------
const bad = new Uint8Array(9 + 3);
bad.set([0, 0, 0, 0, 0], 0);
bad[5] = 0xe9; bad[6] = 0x03; bad[7] = 4; bad[8] = 0; bad[4] = 0;
check(parseInner(bad) === null, 'checksum 錯誤應被拒絕');

console.log(fails === 0 ? 'PASS: 握手 + 多封包 + 交錯往返全部正確' : `${fails} 項失敗`);
