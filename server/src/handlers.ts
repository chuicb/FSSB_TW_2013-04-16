/**
 * opcode → handler 對照表。
 *
 * 寫 handler 的建議流程：
 *   1. 從 `schemas.ts`（或 PROTOCOL_SPEC.md §5）拿欄位表
 *   2. `new Reader(ctx.payload, settings.compressBattle).struct(v.fields)`
 *   3. 處理後用 `Writer` 組回覆，交給 `ctx.reply(op, body)`
 */
import type { Socket } from 'node:net';
import { encodeS2C, type Coder } from './coder.ts';
import { Reader, Writer } from './codec.ts';
import { fixedLength, lengthSetsOf, lookup, pick, type Variant } from './schemas.ts';
import { getAccount, selected } from './gamedata.ts';
import { settings } from './settings.ts';
import { broadcast, joinSlot, memberCount, passThrough, relayAuto, roomOf } from './rooms.ts';
import { buildLoginS2C, buildUserListS2C, parseLoginC2S } from './ops/login.ts';
import { readFileSync } from 'node:fs';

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

// ---- 位置／狀態同步：依原版派發表決定誰要轉發 ---------------------------
// `tools/relay_ops.json` 是由 `tools/gen_relay.py` 從反編譯碼算出來的：
// 走訪 `00A4BE60`（收包派發表）每個 case 的處理函式，看它有沒有呼叫
// `sub_A57890`（送給房間其他玩家）。
//
// 這份清單推翻了一個原本很容易犯的錯：**不是「有 handler 就轉發」**。
//   - 1029 / 1030 在派發表裡**完全沒有 case** → 原版直接丟棄
//   - 1000、1243–1245、1301、5014–5015、6613、6619、6627、6702–6705、
//     20005 有 handler 但不轉發（只改本機狀態或做判定）
//   - 1035 也是轉發的一員（與 1032 同型的兩位元組封包），先前漏掉了
const RELAY_TABLE: { relay: number[]; drop: number[]; remap: Record<string, number> } =
  JSON.parse(readFileSync(new URL('../../tools/relay_ops.json', import.meta.url), 'utf8'));
const RELAY_OPS: number[] = RELAY_TABLE.relay;

/**
 * 轉發時要換號的 opcode（原版 request / responder 配對）。
 *
 * 例：`sub_A4CEE0` 收到 1230，卻用 `CPacketComposer::ctor(v5, 1231)` 組包，
 * 所以房間裡其他人看到的是 **1231**。這不是「原樣轉發」。
 *
 * 目前 5 組：1230→1231、1240→1241、1304→1305、6628→6629、6660→6661。
 * 每組兩邊的欄位型別與數量都相同，所以只要換 opcode、payload 不變。
 */
const REMAP: Map<number, number> =
  new Map(Object.entries(RELAY_TABLE.remap).map(([k, v]) => [Number(k), v]));

/** 原版明確丟棄、或只改本機狀態不轉發的 opcode（用來避免「靜默丟棄」）。 */
const DROP_OPS: number[] = RELAY_TABLE.drop;

// 注意：1101/1102/1103 雖然也在原版的轉發清單裡（原版會把角色資料再丟給
// 房間），但本伺服器對這三個有專門的實作，所以不能覆蓋掉。
for (const op of RELAY_OPS) {
  if (dispatch.has(op)) continue;
  dispatch.set(op, (ctx) => {
    const s = lookup(op);
    if (!s) return;

    const rx = schema(op, 'c2s') ?? schema(op, 's2c');
    const tx = schema(op, 's2c') ?? rx;
    if (!rx || !tx) return;

    if (process.env.LOG !== '0') {
      const want = fixedLength(rx);
      console.log(`[${op}] ${ctx.conn.sid} len=${ctx.payload.length}` +
        (want !== undefined ? ` (期望 ${want})` : '') +
        (want !== undefined && want !== ctx.payload.length ? ' <-- 長度不符！' : ''));
    }

    const room = roomOf(ctx.conn.sid);
    // 沒有房間就沒有收件者：原版此時也只是改完本機狀態就結束
    if (!room) return;

    // 有欄位表就依 C2S/S2C 是否同形決定「重組」或「原樣轉發」；
    // 沒有欄位表（59 個 opcode 尚未建表）時 relayAuto 會回 skip，
    // 這裡把它記下來而不是靜默丟掉。
    // 轉發時用的 opcode 可能與收到的不一樣（1230 → 1231 等 request/responder 配對）
    const outOp = REMAP.get(op) ?? op;
    const outSchema = outOp === op ? s : lookup(outOp);

    const { mode, sent } = relayAuto(room, ctx.conn.sid, outOp, ctx.payload, rx, tx, {
      c2s: lengthSetsOf(outSchema ?? s, 'c2s'),
      s2c: lengthSetsOf(outSchema ?? s, 's2c'),
    });
    if (mode === 'skip') {
      if (process.env.LOG !== '0') console.log(`[${op}]   ⚠ 無欄位表，未轉發`);
      return;
    }
    if (process.env.LOG !== '0' && sent) {
      const tag = outOp === op ? `${op}` : `${op}→${outOp}`;
      console.log(`[${tag}]   → 房間 ${room.id} 廣播 ${sent} 人（${mode === 'pass' ? '原樣' : '重組'}）`);
    }
  });
}

// ---- 1300：房間玩家清單同步（= 「進入房間」） ---------------------------
//
// 原版 sub_A1C920（客戶端送）與 sub_A4D770（伺服器讀+轉發）：
//
//   u8 slot    ← 自己的 slot（item+32）
//   u8 count   ← 清單筆數
//   (u8,u8)×count
//
// 原版伺服器只是「讀完原樣換組、廣播給房間內其他人」，並沒有真的維護
// 成員表。但那樣的結果是：**房間完全由 host 客戶端記憶體決定**，伺服器
// 一旦重啟或 host 斷線，其他人就永遠收不到清單。
//
// 本伺服器多做一件事：把 slot 當成房間號真的記下來（`joinSlot`），
// 並用**伺服器自己算出來的成員數**覆寫 count，讓清單永遠是對的。
// 這對客戶端是相容的——它收到的仍然是一個合法的 1300。
dispatch.set(1300, (ctx) => {
  const v = schema(1300, 'c2s');
  if (!v) return;

  // 空封包 / 只有 1 byte 都是畸形的：不能拿去當房間號，
  // 否則會建出一個 id = undefined 的房間（曾經真的發生過）。
  if (ctx.payload.length < 2) {
    if (process.env.LOG !== '0') {
      console.log(`[1300] ${ctx.conn.sid} ⚠ 長度 ${ctx.payload.length} < 2，忽略`);
    }
    return;
  }

  const r = new Reader(ctx.payload, false);
  const slot = r.u8();
  const declared = r.u8();

  // 把後面的 (u8,u8) 清單讀出來（長度是變動的，剩多少讀多少）
  const list: Array<[number, number]> = [];
  while (r.remaining >= 2) list.push([r.u8(), r.u8()]);

  const member: { sid: string; send: (op: number, p: Uint8Array) => void } = {
    sid: ctx.conn.sid,
    send: (op, p) => ctx.conn.sock.write(encodeS2C(ctx.conn.coder, op, p)),
  };
  const { room, created } = joinSlot(slot, member);

  if (process.env.LOG !== '0') {
    console.log(`[1300] ${ctx.conn.sid} slot=${slot} 宣告 ${declared} 筆` +
      ` → 房間 ${room.id}${created ? '（新建立）' : ''}` +
      `，實際成員 ${memberCount(room)} 人`);
  }

  // 用伺服器算出的真實成員數重建清單再廣播（含自己，讓自己也更新）
  const actual = memberCount(room);
  const w = new Writer(false);
  w.u8(slot);
  w.u8(actual);
  for (const [a, b] of list.slice(0, actual)) {
    w.u8(a); w.u8(b);
  }
  const body = w.build();
  const sent = broadcast(room, null, 1300, body);
  if (process.env.LOG !== '0') {
    console.log(`[1300]   → 房間 ${room.id} 同步 ${sent} 人（清單 ${Math.min(list.length, actual)} 筆）`);
  }
});

// ---- 1301：開始對戰 ----------------------------------------------------
// 原版伺服器 sub_A487C0 讀一個 u8 寫進 this+216，並設 this+218 = 1
// （「已開始」旗標）。本伺服器把房間狀態標成進行中。
dispatch.set(1301, (ctx) => {
  const r = new Reader(ctx.payload, false);
  const mode = ctx.payload.length >= 1 ? r.u8() : 0;
  const room = roomOf(ctx.conn.sid);
  if (room) room.state = 1;
  if (process.env.LOG !== '0') {
    console.log(`[1301] ${ctx.conn.sid} mode=${mode}` +
      (room ? ` → 房間 ${room.id} 進入對戰` : '（不在房間）'));
  }
});

/**
 * #### 協定缺口：客戶端會送、但原版伺服器派發表沒有 case 的 7 個 opcode
 *
 * 原版的 `sub_A4BE60`（伺服器 C2S 派發表）只有 72 個 case，但客戶端
 * 實際會送出 **77 種** opcode（`tools/gen_c2s_map.py` 掃出來的）。
 * 差集就是這 7 個：
 *
 *   1029 1030 1036 1037 6623 6662 6708
 *
 * 這些都是**對戰層**（`CLogicLayer_Game` 系列）的訊息，走的是同一個
 * 轉送器 `sub_A1A8D0`，與伺服器確實在處理的 1230/1304 完全一樣的
 * 呼叫模式（`sub_A38CA0` 送 1230、`sub_A388F0` 送 6623，兩者結構相同）。
 * 所以它們不是「客戶端不會送出」的死程式碼。
 *
 * 原版伺服器沒有 case 有兩種可能：(a) 原版靠 P2P 直送不經伺服器、
 * (b) 原版就是漏了。無論哪一種，**本伺服器不該靜默丟棄** —— 客戶端
 * 送出後會停在等待狀態。這裡一律轉發給房間內其他人，並在沒有房間
 * 時明確記 log。
 *
 * 詳細分類見 `tools/gap_ops.json`。
 */
const GAP_OPS = [1029, 1030, 1036, 1037, 6623, 6662, 6708];

for (const op of GAP_OPS) {
  dispatch.set(op, (ctx) => {
    const room = roomOf(ctx.conn.sid);
    const s = lookup(op);

    if (process.env.LOG !== '0') {
      const want = s ? fixedLength(pick(s.c2s, settings.compressBattle) ?? {}) : undefined;
      console.log(`[${op} 缺口] ${ctx.conn.sid} len=${ctx.payload.length}` +
        (want !== undefined ? ` (期望 ${want})` : ' (變長)') +
        (room ? ` → 房間 ${room.id}` : ' ⚠ 不在房間，無收件者'));
    }

    if (!room) return;

    const rx = schema(op, 'c2s') ?? schema(op, 's2c');
    const tx = schema(op, 's2c') ?? rx;
    if (!rx || !tx) {
      // 沒有欄位表就只能原樣轉發
      const n = passThrough(room, ctx.conn.sid, op, ctx.payload);
      if (process.env.LOG !== '0') console.log(`[${op} 缺口]   → 原樣 ${n} 人`);
      return;
    }
    const { mode } = relayAuto(room, ctx.conn.sid, op, ctx.payload, rx, tx, {
      c2s: lengthSetsOf(s!, 'c2s'),
      s2c: lengthSetsOf(s!, 's2c'),
    });
    if (process.env.LOG !== '0') console.log(`[${op} 缺口]   → ${mode}`);
  });
}

// 只改本機狀態、不轉發的 opcode 也要掛 handler，否則會被記成「未實作」。
// 這批的 C2S 通常是要寫進房間狀態的（例如 1301 開始比賽），先記錄下來。
for (const op of DROP_OPS) {
  if (dispatch.has(op)) continue;
  dispatch.set(op, (ctx) => {
    if (process.env.LOG !== '0') {
      console.log(`[${op}] ${ctx.conn.sid} len=${ctx.payload.length}（原版不轉發，僅改本機狀態）`);
    }
  });
}
