/**
 * 連線狀態機：握手 → 正常封包。
 *
 * 原版流程（`sub_C72710` → `ProcessCoderPacket`）：
 *   1. 客戶端連上後立刻送 `kind=10`（本體 0 bytes），此時用的是**預設金鑰狀態**。
 *   2. 伺服器回 `kind=11`，本體 ≥ 16 bytes：`+3` 起 LE32 = serverKey、
 *      `+7` 起 LE32 = clientKey（都已與魔數 XOR 過）。
 *   3. 客戶端算出 (skey, ckey)、重建 coder，回 `kind=12`（本體 0）。
 *   4. 之後才進入一般 opcode 交換，每包都用更新後的 coder。
 */

import { createCoder, decodeC2S, encodeS2C, keysFromHandshake, MsgKind, type Coder } from './coder.ts';
import { peekFrameLength } from './framing.ts';

export type Phase = 'awaitKeyRequest' | 'awaitKeyAck' | 'ready';

export interface Session {
  coder: Coder;
  phase: Phase;
  queue: Uint8Array;
  /** 未加密的握手階段暫存（握手包本身用預設金鑰狀態加解密） */
  handshake: boolean;
  /** 最後一個解析出的 payload（供 webhook／DB 使用） */
  lastPayload?: Uint8Array;
}

export function newSession(): Session {
  return { coder: createCoder(0, 0), phase: 'awaitKeyRequest', queue: new Uint8Array(0), handshake: true };
}

function concat(a: Uint8Array, b: Uint8Array): Uint8Array {
  const out = new Uint8Array(a.length + b.length);
  out.set(a, 0); out.set(b, a.length);
  return out;
}

function le32(b: Uint8Array, o: number): number {
  return (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0;
}
function putle32(b: Uint8Array, o: number, v: number): void {
  b[o] = v & 0xff; b[o + 1] = (v >>> 8) & 0xff;
  b[o + 2] = (v >>> 16) & 0xff; b[o + 3] = (v >>> 24) & 0xff;
}

/** 收到資料 → 回傳要送出的封包（依序）與事件。 */
export function feed(s: Session, chunk: Uint8Array): { out: Uint8Array[]; events: string[] } {
  s.queue = concat(s.queue, chunk);
  const out: Uint8Array[] = [];
  const events: string[] = [];
  for (;;) {
    const total = peekFrameLength(s.coder, s.queue, 0);
    if (total === 0 || s.queue.length < total) break;
    const frame = s.queue.slice(0, total);
    s.queue = s.queue.slice(total);

    const { kind, payload } = decodeC2S(s.coder, frame, total - 8);

    if (kind === MsgKind.ClientKeyRequest) {
      events.push('key-request');
      // 產生 16 bytes 金鑰包：+3 serverKey、+7 clientKey（各與魔數 XOR）
      const body = new Uint8Array(16);
      const skey = (Math.random() * 0x100000000) >>> 0;
      const ckey = (Math.random() * 0x100000000) >>> 0;
      putle32(body, 3, (skey ^ 0x453ab2f9) >>> 0);
      putle32(body, 7, (ckey ^ 0x177eea12) >>> 0);
      // 金鑰包本身用「目前（預設）coder」送
      out.push(encodeS2C(s.coder, MsgKind.ServerKey, body));
      // 客戶端讀完金鑰包會立刻重建 coder 並用**新金鑰**送 kind=12
      //（原版 ProcessCoderPacket：InitializeInstance → sub_C72AF0(12)），
      // 所以伺服器這裡就要切換，不能等收到 ack 才換。
      s.coder = createCoder(skey, ckey);
      s.phase = 'awaitKeyAck';
      continue;
    }

    if (kind === MsgKind.KeyAck) {
      events.push('key-ack');
      s.phase = 'ready';
      s.handshake = false;
      continue;
    }

    if (s.phase !== 'ready') {
      events.push(`unexpected kind ${kind}`);
      continue;
    }
    s.lastPayload = payload;
    events.push(`op ${kind} len ${payload.length}`);
  }
  return { out, events };
}
