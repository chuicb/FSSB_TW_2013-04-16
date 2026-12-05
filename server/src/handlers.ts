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

// ---- 1027–1034：球場物件同步 -------------------------------------------
// 這組是「每幀級」的高頻封包，伺服器目前只解析並記錄，之後要做
// 廣播就把 payload 原樣轉給同房間的其他玩家（欄位不需重組）。
const MOTION_OPS = [1027, 1028, 1029, 1030, 1031, 1032, 1033, 1034];
for (const op of MOTION_OPS) {
  dispatch.set(op, (ctx) => {
    const v = schema(op, 'c2s');
    const compressed = v?.compressed ?? (v ? settings.compressBattle : false);
    const fixed = v ? fixedLength(v) : undefined;
    if (process.env.LOG !== '0') {
      console.log(`[${op}] ${ctx.conn.sid} len=${ctx.payload.length}` +
        (fixed !== undefined ? ` (期望 ${fixed})` : '') +
        (fixed !== undefined && fixed !== ctx.payload.length ? ' <-- 長度不符！' : ''));
    }
  });
}
