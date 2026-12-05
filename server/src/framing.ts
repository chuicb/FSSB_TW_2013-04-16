/**
 * 外層 TCP 訊框（framing）。
 *
 * 原版 `sub_C72AF0` 先組內層封包，再對「長度 + 8」整段加密後 WSASend，
 * 因此 **TCP 上沒有明文標頭**：前 8 bytes 就是加密重排後的內層前 8 bytes。
 *
 * 收資料時必須「先知道長度才能解密」，但長度本身就在標頭裡、且只用
 * `kw` 一個 16-bit 遮罩兩個 byte 就解得開，所以可以「先取長度、再解密」。
 * 對應原版 `sub_C78660`（客戶端收 S2C 時用它），伺服器收 C2S 用的是
 * 同一組位置的鏡像（見下方 `peekFrameLength`）。
 */

import type { Coder } from './coder.ts';

/**
 * 從緩衝取出「外層總長」；資料不足回 0。
 *
 * 伺服器只接收 C2S，所以用**送出金鑰 `sndW`** 與佈局 A 的位置：
 * 長度低 byte 在 `wire[7] ^ kw.lo`、高 byte 在 `wire[4] ^ kw.hi`。
 * 長度欄位語意是「本體長度 = payload + 1」，外層總長再加 8。
 */
export function peekFrameLength(st: Coder, buf: Uint8Array, off: number): number {
  if (buf.length - off < 8) return 0;
  const lo = st.sndW & 0xff, hi = (st.sndW >>> 8) & 0xff;
  const bodyLen = ((buf[off + 7] ^ lo) | ((buf[off + 4] ^ hi) << 8)) >>> 0;
  return bodyLen + 8;
}

/** 客戶端視角的取長度（原版 `sub_C78660`，用接收金鑰與佈局 B 的位置）。 */
export function peekFrameLengthRx(st: Coder, buf: Uint8Array, off: number): number {
  if (buf.length - off < 8) return 0;
  const lo = st.rcvW & 0xff, hi = (st.rcvW >>> 8) & 0xff;
  const bodyLen = ((buf[off + 2] ^ lo) | ((buf[off + 4] ^ hi) << 8)) >>> 0;
  return bodyLen + 8;
}

/** 從 byte 佇列切出完整訊框；資料不足回 null。 */
export function takeFrame(st: Coder, queue: Uint8Array): { frame: Uint8Array; rest: Uint8Array } | null {
  const total = peekFrameLength(st, queue, 0);
  if (total === 0) return null;
  if (total > 0x4000 + 8) throw new Error(`frame too large: ${total}`);
  if (queue.length < total) return null;
  return { frame: queue.slice(0, total), rest: queue.slice(total) };
}

/** 內層封包：checksum 於 offset 4、opcode 於 5、len 於 7、payload 於 9。 */
export interface InnerPacket { op: number; payload: Uint8Array }

export function buildInner(op: number, payload: Uint8Array): Uint8Array {
  const bodyLen = payload.length + 1;          // body[0] = len 高位
  const total = 9 + payload.length;
  const pkt = new Uint8Array(total);
  pkt[5] = op & 0xff;
  pkt[6] = (op >>> 8) & 0xff;
  pkt[7] = bodyLen & 0xff;
  pkt[8] = (bodyLen >>> 8) & 0xff;
  pkt.set(payload, 9);
  let sum = 0;
  for (let i = 5; i < total; i++) sum = (sum + pkt[i]) & 0xff;
  pkt[4] = sum;
  return pkt;
}

export function parseInner(pkt: Uint8Array): InnerPacket | null {
  if (pkt.length < 9) return null;
  const op = pkt[5] | (pkt[6] << 8);
  const len = pkt[7] | (pkt[8] << 8);
  let sum = 0;
  for (let i = 5; i < 9 + len - 1; i++) sum = (sum + pkt[i]) & 0xff;
  if (sum !== pkt[4]) return null;             // checksum 不符
  return { op, payload: pkt.subarray(9, 8 + len) };
}
