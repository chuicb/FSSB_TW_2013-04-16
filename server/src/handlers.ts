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
import { fixedLength, lookup, pick, type Variant } from './schemas.ts';
import { getAccount, selected } from './gamedata.ts';
import { settings } from './settings.ts';
import { relay, roomOf } from './rooms.ts';
import { buildLoginS2C, buildUserListS2C, parseLoginC2S } from './ops/login.ts';

export { Reader, Writer };

export interface Ctx {
  conn: { sid: string; coder: Coder; sock: Socket };
  op: number;
  payload: Uint8Array;
  /** 直接送出一個 S2C 封包（已自動加密） */
  reply: (op: number, body: Uint8Array) => void;
}

export type Handler = (ctx: Ctx) => void;

export { settings };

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

// ---- 1101：UserLogin ---------------------------------------------------
// 原版 C2S 由客戶端把全域變數打包（帳號 id + 名字 + 通道 + 變長附掛資料），
// S2C 回「一筆角色資料」。真正的驗證（帳密）不在這個 opcode 裡，
// 客戶端登入時已經先跟 login server 換過 token。
dispatch.set(1101, (ctx) => {
  const info = parseLoginC2S(ctx.payload);
  console.log(`[1101] ${ctx.conn.sid} account=${info.accountId} name=${info.name} channel=${info.channel}`);
  const acc = getAccount(info.accountId);
  if (!acc) {
    // 找不到帳號：原版沒有專門的錯誤包，直接斷線最安全
    ctx.conn.sock.end();
    return;
  }
  const ch = acc.characters[0];
  if (!ch) { ctx.conn.sock.end(); return; }
  selected.set(ctx.conn.sid, ch);
  ctx.reply(1101, buildLoginS2C(ch, ch.id, ch.id, settings.compressBattle));
});

// ---- 1103：UserRequest（角色清單）--------------------------------------
dispatch.set(1103, (ctx) => {
  const channel = ctx.payload.length >= 4
    ? new Reader(ctx.payload).i32()
    : 0;
  const acc = getAccount(1)!;            // TODO: 由 token 對應帳號
  console.log(`[1103] ${ctx.conn.sid} 請求角色清單（channel=${channel}）`);
  ctx.reply(1103, buildUserListS2C(acc.characters, settings.compressBattle));
});

// ---- 1027–1034：球場物件同步（解析 → 重組 → 廣播）---------------------
// 原版對這組的處理模板（例如 1027 的 `sub_A5xxxx`）是：
//   解析欄位 → 用「同一個 opcode」重新組包 → sub_A57890 送給房間其他玩家。
// 這裡照做，但有一個關鍵差異要處理：
//
//   **1027 的 C2S 可能是 3 座標（練習版 9/15 bytes），S2C 一律 4 座標**
//   （11/19 bytes）。所以必須用「S2C 的欄位表」重組，不能原樣轉發。
const MOTION_OPS = [1027, 1028, 1029, 1030, 1031, 1032, 1033, 1034];
for (const op of MOTION_OPS) {
  dispatch.set(op, (ctx) => {
    const rx = schema(op, 'c2s')
      ?? (settings.compressBattle ? pick(lookup(op)?.s2c, true) : pick(lookup(op)?.s2c, false));
    const tx = schema(op, 's2c') ?? rx;
    const fixed = (v: Variant | undefined) => (v ? fixedLength(v) : undefined);

    if (process.env.LOG !== '0') {
      const note = fixed(rx);
      console.log(`[${op}] ${ctx.conn.sid} len=${ctx.payload.length}` +
        (note !== undefined ? ` (期望 ${note})` : '') +
        (note !== undefined && note !== ctx.payload.length ? ' <-- 長度不符！' : ''));
    }
    if (!rx || !tx) return;

    const room = roomOf(ctx.conn.sid);
    if (!room) {
      // 還沒加入房間：原版此時也不會轉發（沒有收件者）
      return;
    }
    try {
      const { sent } = relay(room, ctx.conn.sid, op, ctx.payload, rx, tx);
      if (process.env.LOG !== '0' && sent) console.log(`[${op}]   → 房間 ${room.id} 廣播 ${sent} 人`);
    } catch (e) {
      console.log(`! [${op}] 廣播失敗：${(e as Error).message}`);
    }
  });
}
