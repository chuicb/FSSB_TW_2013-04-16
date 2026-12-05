/**
 * opcode → handler 對照表。
 *
 * 寫 handler 的建議流程：
 *   1. 從 `schemas.ts`（或 PROTOCOL_SPEC.md §5）拿欄位表
 *   2. `new Reader(ctx.payload, settings.compressBattle).struct(v.fields)`
 *   3. 處理後用 `Writer` 組回覆，交給 `ctx.reply(op, body)`
 */
import type { Socket } from 'node:net';
import type { Coder } from './coder.ts';
import { Reader, Writer } from './codec.ts';
import { lookup, pick, type Variant } from './schemas.ts';

export { Reader, Writer };

export interface Ctx {
  conn: { sid: string; coder: Coder; sock: Socket };
  op: number;
  payload: Uint8Array;
  /** 直接送出一個 S2C 封包（已自動加密） */
  reply: (op: number, body: Uint8Array) => void;
}

export type Handler = (ctx: Ctx) => void;

/** 伺服器端的壓縮開關（原版全域 dword_11B6A68 / dword_11B696C）。 */
export const settings = {
  compressBattle: false,
  compressPractice: false,
};

export const dispatch = new Map<number, Handler>();

/** 依 opcode 取 C2S / S2C 的欄位 variant，順便套用壓縮設定。 */
export function schema(op: number, dir: 'c2s' | 's2c', practice = false): Variant | undefined {
  const s = lookup(op);
  return pick(s?.[dir], practice ? settings.compressPractice : settings.compressBattle);
}

// ---- 1001：位置同步 ----------------------------------------------------
// 原版 sub_A1B370 的讀取序是 u8, u8, u8, (half×3 | f32×3)。
// 這是最容易先打通的封包，客戶端進入遊戲後會持續送。
dispatch.set(1001, (ctx) => {
  const v = schema(1001, 'c2s');
  if (!v) return;
  const compressed = v.compressed ?? false;
  const r = new Reader(ctx.payload, compressed).struct(v.fields);
  if (process.env.LOG !== '0') {
    console.log(`[1001] ${ctx.conn.sid} a=${r.a} b=${r.b} c=${r.c} pos=(${r.x}, ${r.y}, ${r.z})`);
  }
});

// ---- 1102：登出 --------------------------------------------------------
dispatch.set(1102, (ctx) => {
  const v = schema(1102, 'c2s');
  const r = v ? new Reader(ctx.payload).struct(v.fields) : { handle: 0 };
  if (process.env.LOG !== '0') console.log(`[1102] ${ctx.conn.sid} logout handle=${r.handle}`);
  ctx.conn.sock.end();
});
