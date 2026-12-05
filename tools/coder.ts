/**
 * FreeStyleU 封包密碼器（TypeScript 版，Bun / Node 皆可）。
 *
 * 客戶端 `FreeStyleU_DEVM.exe` 對 C2S 與 S2C 使用兩套不同的標頭佈局：
 *
 *   C2S：客戶端用 `sub_C78BA0`（佈局 A）加密 → 伺服器用 `decodeC2S()` 反解
 *   S2C：伺服器用 `encodeS2C()`（佈局 B）產生 → 客戶端用 `sub_C78740` 解
 *
 * 兩者皆已對原版逐位元驗證（see tools/coder_difftest.py）。
 */

/** 密碼器狀態（對應原版 CTCPPacketCoder 物件，大小 0x184）。 */
export interface CoderState {
  /** 本包 tag（+0x24），除錯用 */
  tag: number;
  /** tag 金鑰（+0x54） */
  tagKey: number;
  /** 送出金鑰（+0x5C / +0x5E / +0x64 / +0x68） */
  sndB: number;
  sndW: number;
  sndB2: number;
  sndD: number;
  /** 接收金鑰（+0x74 / +0x76 / +0x78 / +0x84） */
  rcvB: number;
  rcvW: number;
  rcvB2: number;
  rcvD: number;
  /** 序號（+0x8C 送出 / +0x90 接收） */
  seqS: number;
  seqR: number;
  /** 增量（+0xF8..+0x10C） */
  inc: {
    sB: number; sW: number; sB2: number; sD: number;
    rB: number; rW: number; rB2: number; rD: number;
  };
}

/**
 * CTCPPacketCoder::InitializeInstance(skey, ckey) — 對應原版 `0xC73070`
 * 後接 `sub_C73420` / `sub_C73480`（`0xC73420`、`0xC73480`）。
 *
 * 原版把「旋轉位數」存在物件 +0x124 / +0x128 / +0x12C / +0x134 / +0x138 /
 * +0x158 / +0x160 / +0x164 / +0x16C / +0x170，值固定為
 *   +0x124=5  +0x128=9  +0x12C=0x11  +0x134=0xB  +0x138=0x15
 *   +0x158=3  +0x160=7  +0x164=2     +0x16C=0x1B +0x170=5
 * 下面直接內聯。
 */
export function createCoder(skey = 0, ckey = 0): CoderState {
  const st: CoderState = {
    tag: 0, tagKey: 0,
    sndB: 0, sndW: 0, sndB2: 0, sndD: 0,
    rcvB: 0, rcvW: 0, rcvB2: 0, rcvD: 0,
    seqS: 0, seqR: 0,
    inc: { sB: 5, sW: 1, sB2: 9, sD: 1023, rB: 31, rW: 12, rB2: 3, rD: 11 },
  };
  initKeys(st, skey >>> 0, ckey >>> 0);
  return st;
}

/** 依原版 `sub_C73420` / `sub_C73480` 推導金鑰（完全線性、僅旋轉與 XOR）。 */
export function initKeys(st: CoderState, skey: number, ckey: number): void {
  skey >>>= 0; ckey >>>= 0;
  // sub_C73420(skey)
  st.sndD = skey ^ 0x9e3779b9 ^ 0;          // +0x3C ^ +0x98，+0x98 = 0x9E3779B9
  st.sndD = ((st.sndD << 0xB) | (st.sndD >>> 0x15)) >>> 0;   // rol 11
  // sub_C73480(ckey)
  st.tagKey = (ckey ^ skey) >>> 0;                            // +0x54
  st.seqS = (st.tagKey ^ 0xAAAAAAAA) >>> 0;                   // +0x8C 暫存
  st.seqR = (st.tagKey ^ 0x55555555) >>> 0;                   // +0x90 暫存
  st.sndB = (st.seqS >>> 5) & 0xff;                           // +0x5C
  st.sndW = (st.seqS >>> 9) & 0xffff;                         // +0x5E
  st.sndB2 = (st.seqS >>> 0x11) & 0xff;                       // +0x64
  st.sndD = (((st.seqS << 0xB) >>> 0) | (ckey >>> 0x15)) >>> 0;   // +0x68（覆寫）
  st.rcvB = (st.seqR >>> 3) & 0xff;                           // +0x74
  st.rcvW = (st.seqR >>> 7) & 0xffff;                         // +0x76
  st.rcvB2 = (st.seqR >>> 2) & 0xff;                          // +0x78
  st.rcvD = (((st.seqR << 0x1B) >>> 0) | (skey >>> 5)) >>> 0; // +0x84
  st.seqR = st.tagKey & 0xfff;                                // +0x90 正式值
  st.seqS = (st.seqR ^ 0xccc) >>> 0;                          // +0x8C 正式值
}

/** 金鑰流 XOR（原地修改）。 */
function xorStream(
  buf: Uint8Array, off: number, len: number,
  kb: number, kw: number, kb2: number, kd: number,
): void {
  let i = off;
  let n = len;
  const kwLo = kw & 0xff;
  const kwHi = (kw >>> 8) & 0xff;
  while (n >= 8) {
    for (let j = 0; j < 4; j++) {
      const k = (kd >>> (8 * j)) & 0xff;
      buf[i + j] ^= k;
      buf[i + 4 + j] ^= k;
    }
    i += 8; n -= 8;
  }
  if (n >= 4) {
    for (let j = 0; j < 4; j++) buf[i + j] ^= (kd >>> (8 * j)) & 0xff;
    i += 4; n -= 4;
  }
  if (n === 3) { buf[i] ^= kwLo; buf[i + 1] ^= kwHi; buf[i + 2] ^= kb2; }
  else if (n === 2) { buf[i] ^= kwLo; buf[i + 1] ^= kwHi; }
  else if (n === 1) { buf[i] ^= kb; }
}

function advance(st: CoderState, dir: 'snd' | 'rcv'): void {
  if (dir === 'snd') {
    st.sndB = (st.sndB + st.inc.sB) & 0xff; st.inc.sB = (st.inc.sB + 1) & 0xff;
    st.sndW = (st.sndW + st.inc.sW) & 0xffff; st.inc.sW = (st.inc.sW + 1) & 0xffff;
    st.sndB2 = (st.sndB2 + st.inc.sB2) & 0xff; st.inc.sB2 = (st.inc.sB2 + 1) & 0xff;
    st.sndD = (st.sndD + st.inc.sD) >>> 0; st.inc.sD = (st.inc.sD + 1) >>> 0;
  } else {
    st.rcvB = (st.rcvB + st.inc.rB) & 0xff; st.inc.rB = (st.inc.rB + 1) & 0xff;
    st.rcvW = (st.rcvW + st.inc.rW) & 0xffff; st.inc.rW = (st.inc.rW + 1) & 0xffff;
    st.rcvB2 = (st.rcvB2 + st.inc.rB2) & 0xff; st.inc.rB2 = (st.inc.rB2 + 1) & 0xff;
    st.rcvD = (st.rcvD + st.inc.rD) >>> 0; st.inc.rD = (st.inc.rD + 1) >>> 0;
  }
}

/**
 * 反解客戶端送來的 C2S 封包（`sub_C78BA0` 的逆）。
 *
 * @param wire    收到的 TCP 位元組（8 bytes 標頭 + 本體）
 * @param bodyLen 本體長度（= wire.length - 8）
 * @returns       { kind, len, payload }
 */
export function decodeC2S(st: CoderState, wire: Uint8Array, bodyLen = wire.length - 8) {
  const kw = st.sndW;
  const kwLo = kw & 0xff;
  const kwHi = (kw >>> 8) & 0xff;

  const kind = ((wire[1] ^ kwLo) | ((wire[6] ^ kwHi) << 8)) >>> 0;
  const len = ((wire[7] ^ kwLo) | ((wire[4] ^ kwHi) << 8)) >>> 0;

  // tag 驗證（選用，原版 client 在送出時不檢查）
  const tag = (wire[0] | (wire[3] << 8) | (wire[2] << 16) | (wire[5] << 24)) >>> 0;

  const body = wire.slice(8, 8 + bodyLen);
  xorStream(body, 0, body.length, st.sndB, kw, st.sndB2, st.sndD);
  advance(st, 'snd');

  return { kind, len, payload: body.subarray(1), tag };
}

/**
 * 產生客戶端 `sub_C78740` 讀得懂的 S2C 封包（佈局 B 的逆）。
 *
 * @param op      內層 opcode
 * @param payload 內層 payload（不含 checksum／len 欄位）
 */
export function encodeS2C(st: CoderState, op: number, payload: Uint8Array): Uint8Array {
  st.seqR = (st.seqR + 1) >>> 0;
  const tag = (st.seqR ^ st.tagKey) >>> 0;
  const kw = st.rcvW;
  const kwLo = kw & 0xff;
  const kwHi = (kw >>> 8) & 0xff;
  const bodyLen = payload.length + 1;      // body[0] = len 高位（恆為 0）

  const out = new Uint8Array(8 + bodyLen);
  out[0] = ((op >>> 8) ^ kwHi) & 0xff;
  out[1] = (tag >>> 16) & 0xff;
  out[2] = ((bodyLen & 0xff) ^ kwLo) & 0xff;
  out[3] = tag & 0xff;
  out[4] = (((bodyLen >>> 8) & 0xff) ^ kwHi) & 0xff;
  out[5] = (tag >>> 24) & 0xff;
  out[6] = ((op & 0xff) ^ kwLo) & 0xff;
  out[7] = (tag >>> 8) & 0xff;

  out[8] = 0;
  out.set(payload, 9);
  xorStream(out, 8, bodyLen, st.rcvB, kw, st.rcvB2, st.rcvD);
  advance(st, 'rcv');
  return out;
}

/**
 * 客戶端視角的 S2C 解碼（供測試／錄製封包重播使用）。
 */
export function decodeS2C(st: CoderState, wire: Uint8Array, bodyLen = wire.length - 8) {
  const tag = (wire[3] | (wire[7] << 8) | (wire[1] << 16) | (wire[5] << 24)) >>> 0;
  st.seqR = (st.seqR + 1) >>> 0;
  if ((st.seqR >>> 0) !== ((st.tagKey ^ tag) >>> 0)) {
    throw new Error(`tag mismatch: seq=${st.seqR} tag=${tag.toString(16)}`);
  }
  const kw = st.rcvW;
  const op = ((wire[6] ^ (kw & 0xff)) | ((wire[0] ^ (kw >>> 8)) << 8)) >>> 0;
  const body = wire.slice(8, 8 + bodyLen);
  xorStream(body, 0, body.length, st.rcvB, kw, st.rcvB2, st.rcvD);
  advance(st, 'rcv');
  return { op, payload: body.subarray(1) };
}
