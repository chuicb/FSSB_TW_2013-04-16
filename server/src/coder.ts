/**
 * FreeStyleU 封包密碼器（伺服器視角）。
 *
 * 客戶端 C2S 與 S2C 走兩套不同佈局，伺服器必須分別實作：
 *   - 收到 C2S：客戶端用 sub_C78BA0（佈局 A）加密 → 這裡 decodeC2S() 反解
 *   - 送出 S2C：這裡 encodeS2C() 產生佈局 B → 客戶端 sub_C78740 解得開
 *
 * 金鑰推導與位元佈局皆已對原版二進位逐位元驗證。
 */

export interface Coder {
  tagKey: number;
  sndB: number; sndW: number; sndB2: number; sndD: number;
  rcvB: number; rcvW: number; rcvB2: number; rcvD: number;
  seqS: number; seqR: number;
  inc: { sB: number; sW: number; sB2: number; sD: number;
         rB: number; rW: number; rB2: number; rD: number };
}

/** 握手常數（sub_5C8D60 寫入的兩個魔數）。 */
export const HANDSHAKE_MAGIC = { server: 0x453ab2f9, client: 0x177eea12 } as const;

/** 訊息種類（外層 +4 / 內層 +4）。 */
export const MsgKind = { ClientKeyRequest: 10, ServerKey: 11, KeyAck: 12 } as const;

/** 從握手包本體還原 (skey, ckey)。本體 16 bytes，第 3/7 byte 起各取 LE32。 */
export function keysFromHandshake(body: Uint8Array): { skey: number; ckey: number } {
  if (body.length < 11) throw new Error('handshake body too short');
  const rd = (o: number) =>
    (body[o] | (body[o + 1] << 8) | (body[o + 2] << 16) | (body[o + 3] << 24)) >>> 0;
  return {
    skey: (rd(3) ^ HANDSHAKE_MAGIC.server) >>> 0,
    ckey: (rd(7) ^ HANDSHAKE_MAGIC.client) >>> 0,
  };
}

/** 由 (skey, ckey) 產生金鑰（原版 InitializeInstance）。 */
export function createCoder(skey = 0, ckey = 0): Coder {
  const st: Coder = {
    tagKey: 0,
    sndB: 0, sndW: 0, sndB2: 0, sndD: 0,
    rcvB: 0, rcvW: 0, rcvB2: 0, rcvD: 0,
    seqS: 0, seqR: 0,
    inc: { sB: 5, sW: 1, sB2: 9, sD: 1023, rB: 31, rW: 12, rB2: 3, rD: 11 },
  };
  initKeys(st, skey >>> 0, ckey >>> 0);
  return st;
}

export function initKeys(st: Coder, skey: number, ckey: number): void {
  skey >>>= 0; ckey >>>= 0;
  st.tagKey = (ckey ^ skey) >>> 0;
  const t = (st.tagKey ^ 0xaaaaaaaa) >>> 0;   // 送出側
  const u = (st.tagKey ^ 0x55555555) >>> 0;   // 接收側
  st.sndB = (t >>> 5) & 0xff;
  st.sndW = (t >>> 9) & 0xffff;
  st.sndB2 = (t >>> 0x11) & 0xff;
  st.sndD = (((t << 0xb) | (ckey >>> 0x15)) >>> 0);
  st.rcvB = (u >>> 3) & 0xff;
  st.rcvW = (u >>> 7) & 0xffff;
  st.rcvB2 = (u >>> 2) & 0xff;
  st.rcvD = (((u << 0x1b) | (skey >>> 5)) >>> 0);
  st.seqR = st.tagKey & 0xfff;
  st.seqS = (st.seqR ^ 0xccc) >>> 0;
}

/** 金鑰流 XOR（原地）。每 8 bytes 用 D 兩次，餘數依序用 D / W+B2 / W / B。 */
function xorStream(buf: Uint8Array, off: number, len: number,
                   kb: number, kw: number, kb2: number, kd: number): void {
  const lo = kw & 0xff, hi = (kw >>> 8) & 0xff;
  let i = off, n = len;
  while (n >= 8) {
    for (let j = 0; j < 4; j++) {
      const k = (kd >>> (8 * j)) & 0xff;
      buf[i + j] ^= k;
      buf[i + 4 + j] ^= k;
    }
    i += 8; n -= 8;
  }
  if (n >= 4) { for (let j = 0; j < 4; j++) buf[i + j] ^= (kd >>> (8 * j)) & 0xff; i += 4; n -= 4; }
  if (n === 3) { buf[i] ^= lo; buf[i + 1] ^= hi; buf[i + 2] ^= kb2; }
  else if (n === 2) { buf[i] ^= lo; buf[i + 1] ^= hi; }
  else if (n === 1) { buf[i] ^= kb; }
}

function advance(st: Coder, dir: 'snd' | 'rcv'): void {
  if (dir === 'snd') {
    st.sndB = (st.sndB + st.inc.sB) & 0xff;  st.inc.sB = (st.inc.sB + 1) & 0xff;
    st.sndW = (st.sndW + st.inc.sW) & 0xffff; st.inc.sW = (st.inc.sW + 1) & 0xffff;
    st.sndB2 = (st.sndB2 + st.inc.sB2) & 0xff; st.inc.sB2 = (st.inc.sB2 + 1) & 0xff;
    st.sndD = (st.sndD + st.inc.sD) >>> 0;    st.inc.sD = (st.inc.sD + 1) >>> 0;
  } else {
    st.rcvB = (st.rcvB + st.inc.rB) & 0xff;  st.inc.rB = (st.inc.rB + 1) & 0xff;
    st.rcvW = (st.rcvW + st.inc.rW) & 0xffff; st.inc.rW = (st.inc.rW + 1) & 0xffff;
    st.rcvB2 = (st.rcvB2 + st.inc.rB2) & 0xff; st.inc.rB2 = (st.inc.rB2 + 1) & 0xff;
    st.rcvD = (st.rcvD + st.inc.rD) >>> 0;    st.inc.rD = (st.inc.rD + 1) >>> 0;
  }
}

export interface C2SFrame { kind: number; len: number; payload: Uint8Array }

/**
 * 反解客戶端送來的 C2S 封包（佈局 A 的逆）。
 * wire 必須是「外層總長 = 8 + bodyLen」的完整一段。
 */
export function decodeC2S(st: Coder, wire: Uint8Array, bodyLen = wire.length - 8): C2SFrame {
  const kw = st.sndW, lo = kw & 0xff, hi = (kw >>> 8) & 0xff;
  const kind = ((wire[1] ^ lo) | ((wire[6] ^ hi) << 8)) >>> 0;
  const len = ((wire[7] ^ lo) | ((wire[4] ^ hi) << 8)) >>> 0;
  const body = wire.slice(8, 8 + bodyLen);
  xorStream(body, 0, body.length, st.sndB, kw, st.sndB2, st.sndD);
  advance(st, 'snd');
  return { kind, len, payload: body.subarray(1) };
}

/** 產生 S2C 封包（佈局 B 的逆），客戶端 sub_C78740 解得開。 */
export function encodeS2C(st: Coder, op: number, payload: Uint8Array): Uint8Array {
  st.seqR = (st.seqR + 1) >>> 0;
  const tag = (st.seqR ^ st.tagKey) >>> 0;
  const kw = st.rcvW, lo = kw & 0xff, hi = (kw >>> 8) & 0xff;
  const bodyLen = payload.length + 1;
  const out = new Uint8Array(8 + bodyLen);
  out[0] = ((op >>> 8) ^ hi) & 0xff;
  out[1] = (tag >>> 16) & 0xff;
  out[2] = ((bodyLen & 0xff) ^ lo) & 0xff;
  out[3] = tag & 0xff;
  out[4] = (((bodyLen >>> 8) & 0xff) ^ hi) & 0xff;
  out[5] = (tag >>> 24) & 0xff;
  out[6] = ((op & 0xff) ^ lo) & 0xff;
  out[7] = (tag >>> 8) & 0xff;
  out[8] = 0;
  out.set(payload, 9);
  xorStream(out, 8, bodyLen, st.rcvB, kw, st.rcvB2, st.rcvD);
  advance(st, 'rcv');
  return out;
}

/* ------------------------------------------------------------------ *
 * 客戶端方向的輔助函式（錄製／重播、自測用）
 * 伺服器本身不需要這兩個，但有了它們就能在單一 process 內做端到端測試。
 * ------------------------------------------------------------------ */

/** 客戶端送出 C2S（佈局 A）：對應原版 `sub_C78BA0`。 */
export function encodeC2S(st: Coder, kind: number, payload: Uint8Array): Uint8Array {
  st.seqS = (st.seqS + 1) >>> 0;
  const tag = (st.seqS ^ st.tagKey) >>> 0;
  const kw = st.sndW, lo = kw & 0xff, hi = (kw >>> 8) & 0xff;
  const bodyLen = payload.length + 1;
  const out = new Uint8Array(8 + bodyLen);
  out[0] = tag & 0xff;
  out[1] = (kind & 0xff) ^ lo;
  out[2] = (tag >>> 16) & 0xff;
  out[3] = (tag >>> 8) & 0xff;
  out[4] = ((bodyLen >>> 8) & 0xff) ^ hi;
  out[5] = (tag >>> 24) & 0xff;
  out[6] = ((kind >>> 8) & 0xff) ^ hi;
  out[7] = (bodyLen & 0xff) ^ lo;
  out[8] = 0;
  out.set(payload, 9);
  xorStream(out, 8, bodyLen, st.sndB, kw, st.sndB2, st.sndD);
  advance(st, 'snd');
  return out;
}

/** 客戶端接收 S2C（佈局 B）：對應原版 `sub_C78740`，含 tag 檢查。 */
export function decodeS2C(st: Coder, wire: Uint8Array, bodyLen = wire.length - 8) {
  const tag = (wire[3] | (wire[7] << 8) | (wire[1] << 16) | (wire[5] << 24)) >>> 0;
  st.seqR = (st.seqR + 1) >>> 0;
  if (st.seqR !== ((st.tagKey ^ tag) >>> 0)) throw new Error('tag mismatch');
  const kw = st.rcvW, lo = kw & 0xff, hi = (kw >>> 8) & 0xff;
  const op = ((wire[6] ^ lo) | ((wire[0] ^ hi) << 8)) >>> 0;
  const body = wire.slice(8, 8 + bodyLen);
  xorStream(body, 0, body.length, st.rcvB, kw, st.rcvB2, st.rcvD);
  advance(st, 'rcv');
  return { op, payload: body.subarray(1) };
}
