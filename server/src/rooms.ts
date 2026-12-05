/**
 * 房間與廣播層。
 *
 * ## 原版怎麼做
 *
 * 反組譯裡有一整排 `sub_A5xxxx`（`00A4D190`、`00A572F0`、…），每個都是
 * 同一套模板：
 *
 * ```c
 * v2 = sub_C6EFF0(a2);              // 取 opcode
 * CPacketComposer::ctor(v8, v2);    // 用「同一個 opcode」重建
 * sub_C6F260(a2, &v5);              // 逐欄位解客戶端封包
 * sub_C6F2C0(a2, &v9);
 * ...
 * sub_C6F800(v8, v5);               // 逐欄位寫回新封包
 * sub_C6F880(v8, v9);
 * ...
 * sub_A57890(this, v8, 1);          // 送給房間其他玩家
 * ```
 *
 * `sub_A57890` 有三條路徑：一般情況直接把內層封包丟給 `sub_AEEE60`（依
 * 玩家清單逐一送），特定場合（`dword_11B69B0 == 1`）改走 channel 3。
 *
 * ## 為什麼不是「原樣轉發」
 *
 * 轉發前原版**一定會先解析再重建**。這件事對 1027 特別重要：
 *
 * - 練習版客戶端（`00993AA0`）送 3 個座標 → 9 / 15 bytes
 * - 對戰版客戶端（`00A225E0`）與**所有**讀取端（`sub_A22860`）都是 4 個
 *   → 11 / 19 bytes
 *
 * 所以收到 9 bytes 的 1027 若原樣丟出去，房間裡其他玩家會少讀一個座標而
 * 錯位。本模組的做法是：解析成物件 → 用接收端的欄位表重新組包 → 廣播。
 *
 * ## 為什麼要重組而不是共享同一個 buffer
 *
 * 每個收件者的 coder 狀態不同（各自的 `rcvD`／`seqR`），S2C 必須逐人編碼；
 * 只有「明文 payload」可以共用。
 */

import { Reader, Writer } from './codec.ts';
import type { Variant } from './schemas.ts';
import { settings } from './settings.ts';

/** 房間裡的一個玩家（由 server.ts 提供實作）。 */
export interface Member {
  sid: string;
  /** 送一個已編碼好的 S2C 封包（內部各自加解密、各自推進序號）。 */
  send: (op: number, payload: Uint8Array) => void;
}

export interface Room {
  id: number;
  members: Map<string, Member>;
  /** 房間狀態：0 = 等待、1 = 進行中（對應原版 `this + 1552`）。 */
  state: number;
}

const rooms = new Map<number, Room>();
/** sid → 目前所在房間 */
const where = new Map<string, number>();
let nextRoomId = 1;

export function createRoom(): Room {
  const r: Room = { id: nextRoomId++, members: new Map(), state: 0 };
  rooms.set(r.id, r);
  return r;
}

export function getRoom(id: number): Room | undefined {
  return rooms.get(id);
}

export function roomOf(sid: string): Room | undefined {
  const id = where.get(sid);
  return id === undefined ? undefined : rooms.get(id);
}

export function join(roomId: number, m: Member): Room {
  let r = rooms.get(roomId);
  if (!r) { r = createRoom(); }
  // 先離開原本的房間
  const prev = where.get(m.sid);
  if (prev !== undefined && prev !== roomId) rooms.get(prev)?.members.delete(m.sid);
  r.members.set(m.sid, m);
  where.set(m.sid, roomId);
  return r;
}

export function leave(sid: string): Room | undefined {
  const r = roomOf(sid);
  if (!r) return undefined;
  r.members.delete(sid);
  where.delete(sid);
  if (r.members.size === 0) rooms.delete(r.id);
  return r;
}

/**
 * 把 payload 廣播給房間裡除 `from` 以外的所有玩家。
 *
 * 呼叫端負責決定要用哪個 variant 重組（通常是「接收端的欄位表」），本函式
 * 只做分送。`encode` 讓每個收件者用自己的 coder 編碼。
 */
export function broadcast(room: Room, from: string | null, op: number, payload: Uint8Array): number {
  let n = 0;
  for (const [sid, m] of room.members) {
    if (sid === from) continue;
    m.send(op, payload);
    n++;
  }
  return n;
}

/**
 * 解析 → 重新組包 → 廣播。
 *
 * `rx` 是客戶端送來的欄位表（用了哪一種壓縮），`tx` 是伺服器要送出的欄位表。
 * 兩者不同時（1027 的 3 軸 → 4 軸）就是「格式升級」發生的地方。
 *
 * 回傳廣播出去的 payload，方便測試與 log。
 */
export function relay(
  room: Room,
  from: string,
  op: number,
  payload: Uint8Array,
  rx: Variant,
  tx: Variant,
  fill: Record<string, unknown> = {},
): { payload: Uint8Array; sent: number } {
  const values = { ...readVariant(payload, rx), ...fill };
  // 缺的欄位補 0：1027 練習版沒送第 4 個座標，接收端卻一定要讀
  const out = writeVariant(tx, values);
  return { payload: out, sent: broadcast(room, from, op, out) };
}

/** 固定長度欄位的 byte 數；變長欄位回 -1。 */
function sizeOf(type: string): number {
  switch (type) {
    case 'u8': case 'i8': return 1;
    case 'u16': case 'i16': case 'half': return 2;
    case 'u32': case 'i32': case 'f32': return 4;
    default: return -1;
  }
}

/**
 * 寬容讀取：欄位表宣告的欄位比實際 payload 多時，**尾端不足的部分補 0**，
 * 不丟例外。
 *
 * 這是必要的，因為同一個 opcode 的 C2S 可能不只一種長度：
 * 1027 的練習版客戶端送 3 個座標（9/15 bytes），對戰版送 4 個
 * （11/19 bytes），但讀取端只有一份「4 個座標」的實作。原版
 * `sub_A22860` 也是這樣 —— 封包短的時候它讀到的就是殘值／0。
 */
function readVariant(payload: Uint8Array, v: Variant): Record<string, any> {
  const r = new Reader(payload, v.compressed ?? settings.compressBattle);
  const out: Record<string, any> = {};
  for (const f of v.fields) {
    const n = sizeOf(f.type);
    if (n < 0) {
      // 變長欄位（bytes/str）長度由前面欄位決定，交給 Reader 自己處理
      Object.assign(out, r.struct([f]));
      continue;
    }
    if (r.remaining < n) { out[f.name] = 0; continue; }
    out[f.name] = r.readField(f);
  }
  return out;
}

/** 依欄位表把值序列化（不經 Writer 的 struct，方便補預設值）。 */
function writeVariant(v: Variant, values: Record<string, any>): Uint8Array {
  const w = new Writer(v.compressed ?? settings.compressBattle);
  for (const f of v.fields) {
    const val = values[f.name] ?? 0;
    switch (f.type) {
      case 'u8': w.u8(val); break;
      case 'i8': w.i8(val); break;
      case 'u16': w.u16(val); break;
      case 'i16': w.i16(val); break;
      case 'u32': w.u32(val); break;
      case 'i32': w.i32(val); break;
      case 'f32': w.f32(val); break;
      case 'half': w.half(val); break;
      // 變長欄位（bytes/str）不適合走這條路：長度要由前面的欄位決定，
      // 直接原樣轉發明文會更安全。
      default: throw new Error(`relay: 不支援的欄位型別 ${f.type}`);
    }
  }
  return w.build();
}

