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
import { fixedLength, fixedLengthWithTail, type Field, type Variant } from './schemas.ts';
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

/* ------------------------------------------------------------------ *
 * slot 制房間：對應原版 1300 的語意
 * ------------------------------------------------------------------ */

/** sid → 自己的 slot（= 房間號） */
const slotOfSid = new Map<string, number>();

/**
 * 加入 slot 編號 `slot` 的房間（不存在就建立）。
 *
 * 這是原版 1300 的伺服器行為：客戶端宣告「我在 slot N」，
 * 同一個 N 的玩家就在同一個房間裡。回傳房間與是否為新建立。
 */
export function joinSlot(slot: number, m: Member): { room: Room; created: boolean } {
  const created = !rooms.has(slot);
  let room = rooms.get(slot);
  if (!room) {
    room = { id: slot, members: new Map(), state: 0 };
    rooms.set(slot, room);
    if (slot >= nextRoomId) nextRoomId = slot + 1;
  }
  const prev = slotOfSid.get(m.sid);
  if (prev !== undefined && prev !== slot) {
    const old = rooms.get(prev);
    old?.members.delete(m.sid);
    if (old && old.members.size === 0) rooms.delete(prev);
  }
  room.members.set(m.sid, m);
  where.set(m.sid, slot);
  slotOfSid.set(m.sid, slot);
  return { room, created };
}

/** 這個 sid 宣告的 slot（還沒宣告就回 undefined）。 */
export function slotOf(sid: string): number | undefined {
  return slotOfSid.get(sid);
}

/** 房間內的成員數（原版 1300 的 `count` 欄位）。 */
export function memberCount(room: Room): number {
  return room.members.size;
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
  slotOfSid.delete(sid);
  if (!r) return undefined;
  r.members.delete(sid);
  where.delete(sid);
  if (r.members.size === 0) rooms.delete(r.id);
  return r;
}

/* ------------------------------------------------------------------ *
 * 房間生命週期：由 1300 驅動
 * ------------------------------------------------------------------ *
 *
 * 原版**沒有**獨立的「建立房間／加入房間」opcode。房間是這樣形成的：
 *
 *   1. 客戶端在大廳送出 **1300**（`sub_A1C920`）：
 *        u8 slot    ← 自己的 slot（`item+32`）
 *        u8 count   ← 清單筆數（`sub_580B80(...) >> 1`）
 *        (u8,u8)×count
 *   2. 伺服器把它**原樣換組**後廣播給同一個房間的其他玩家
 *      （`sub_A4D770`：讀完 → 組同一個 1300 → `sub_A57890(..., 1)`）
 *
 * 也就是說：**玩家是「宣告自己在哪個 slot」而進入同一個房間的**，
 * 沒有「開房」這個動作。這是 FreeStyle 這種「大廳即房間」的設計。
 *
 * 所以本模組的對應很直接：
 *
 *   - `joinSlot(n, member)`：加入 slot 編號 `n` 的房間（沒有的話就建）
 *   - 多人可以用**同一個 slot** ＝ 同一個房間
 *   - `server.ts` 的 `ROOM=<id>` 環境變數是**測試用**的捷徑，正式流程
 *     應該由 1300 觸發 `joinSlot()`（見 handlers.ts 的 1300 handler）
 *
 * 1301（u8，伺服器 `sub_A487C0` 把值寫進 `this+216` 並設 `this+218=1`）
 * 是「開始對戰」。5014/5015 是對戰層的放鬆／就緒握手。
 * 詳細語意見 `tools/lobby_ops.json`。
 */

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

/** 固定長度欄位的 byte 數；變長欄位（bytes:name）回 -1。 */
function sizeOf(type: string): number {
  const [kind, ref] = type.split(':');
  switch (kind) {
    case 'u8': case 'i8': return 1;
    case 'u16': case 'i16': case 'half': return 2;
    case 'u32': case 'i32': case 'f32': return 4;
    case 'bytes': return /^\d+$/.test(ref ?? '') ? Number(ref) : -1;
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
    // 尾端不足時補 0；fixed 型別補一個全 0 的緩衝區
    if (r.remaining < n) {
      out[f.name] = f.type.startsWith('bytes:') ? new Uint8Array(n) : 0;
      continue;
    }
    out[f.name] = r.readField(f);
  }
  // 變長陣列：count 欄位的值 = 重複幾次
  if (v.repeat) {
    const cnt = Number(out[v.repeat.countField] ?? 0);
    for (let i = 0; i < cnt; i++) {
      for (const f of v.repeat.item) {
        const n = sizeOf(f.type);
        const key = `${f.name}_${i}`;
        if (n < 0) {
          const got = r.struct([{ ...f, name: key }]);
          Object.assign(out, got);
          continue;
        }
        if (r.remaining < n) { out[key] = 0; continue; }
        out[key] = r.readField({ ...f, name: key });
      }
    }
  }

  // 條件式尾欄位：控制欄位等於指定值時才讀
  if (v.tailIf && Number(out[v.tailIf.field]) === v.tailIf.equals) {
    for (const f of v.tailIf.tail) {
      const n = sizeOf(f.type);
      if (n < 0) { Object.assign(out, r.struct([f])); continue; }
      if (r.remaining < n) {
        out[f.name] = f.type.startsWith('bytes:') ? new Uint8Array(n) : 0;
        continue;
      }
      out[f.name] = r.readField(f);
    }
  }
  return out;
}

/**
 * 原樣轉發（不做欄位重組）。
 *
 * 只有在「C2S 與 S2C 的欄位表完全相同」時才安全 —— 也就是沒有壓縮切換、
 * 沒有條件式尾欄位、沒有多個寫入端長度不同的情況。
 *
 * 呼叫端必須自己確認這件事；`relayAuto()` 會檢查並在 unsafe 時拒絕。
 */
export function passThrough(room: Room, from: string, op: number, payload: Uint8Array): number {
  return broadcast(room, from, op, payload);
}

/**
 * 依「C2S / S2C 的固定長度是否一致」自動決定要重組還是原樣轉發。
 *
 * 回傳 `{ mode, sent }`：`mode` 是 `'relay'` 或 `'pass'`，方便 log 與測試。
 * 若兩邊長度不一致就一定要重組；重組失敗（例如有變長欄位）則回傳
 * `{ mode: 'skip', sent: 0 }` 而不拋例外，讓呼叫端決定要不要記錄。
 */
export function relayAuto(
  room: Room, from: string, op: number, payload: Uint8Array,
  rx?: Variant, tx?: Variant,
  /** 該 opcode 兩個方向「所有變體」的長度集合；用來避免誤判同形 */
  shape?: { c2s?: Set<number>; s2c?: Set<number> },
): { mode: 'relay' | 'pass' | 'skip'; sent: number } {
  if (!rx || !tx) {
    // 沒有欄位表：只有在什麼都不確定的情況下才冒險原樣轉發是不安全的，
    // 所以一律 skip，交由呼叫端記錄。
    return { mode: 'skip', sent: 0 };
  }
  // 「同形」的判斷必須保守：只要 opcode 有多個寫入端導致 C2S 有兩種長度
  // （例如 1027 的練習版 3 座標 / 對戰版 4 座標），就不能原樣轉發。
  const rxSet = shape?.c2s ?? lengthSet(rx);
  const txSet = shape?.s2c ?? lengthSet(tx);
  const sameShape =
    (rx.compressed ?? false) === (tx.compressed ?? false) &&
    !rx.tailIf && !tx.tailIf &&
    rxSet !== undefined && txSet !== undefined &&
    rxSet.size === 1 && txSet.size === 1 && [...rxSet][0] === [...txSet][0];

  if (sameShape) {
    return { mode: 'pass', sent: passThrough(room, from, op, payload) };
  }
  try {
    const { sent } = relay(room, from, op, payload, rx, tx);
    return { mode: 'relay', sent };
  } catch {
    return { mode: 'skip', sent: 0 };
  }
}

/**
 * 這個 variant 所有可能的固定長度；有變長欄位就回 undefined。
 *
 * 有 `tailIf` 時把「不含尾巴」與「含尾巴」都算進去。
 */
export function lengthSet(v: Variant): Set<number> | undefined {
  const base = fixedLength(v);
  if (base === undefined) return undefined;
  const out = new Set<number>([base]);
  if (v.tailIf) {
    const withTail = fixedLengthWithTail(v);
    if (withTail === undefined) return undefined;
    out.add(withTail);
  }
  return out;
}

/** 依欄位表把值序列化（不經 Writer 的 struct，方便補預設值）。 */
function writeVariant(v: Variant, values: Record<string, any>): Uint8Array {
  const w = new Writer(v.compressed ?? settings.compressBattle);
  const emit = (list: Field[]) => {
    for (const f of list) {
      const val = values[f.name] ?? 0;
      const [kind, ref] = f.type.split(':');
      switch (kind) {
        case 'u8': w.u8(val); break;
        case 'i8': w.i8(val); break;
        case 'u16': w.u16(val); break;
        case 'i16': w.i16(val); break;
        case 'u32': w.u32(val); break;
        case 'i32': w.i32(val); break;
        case 'f32': w.f32(val); break;
        case 'half': w.half(val); break;
        case 'bytes':
          // 固定長度緩衝區（ref 是數字）原樣搬移；變長的走 relay 以外的方法
          if (!/^\d+$/.test(ref ?? '')) throw new Error(`relay: 變長欄位 ${f.type}`);
          w.bytes(val instanceof Uint8Array ? val : new Uint8Array(Number(ref)));
          break;
        default: throw new Error(`relay: 不支援的欄位型別 ${f.type}`);
      }
    }
  };
  emit(v.fields);
  // 變長陣列：依 count 重複寫
  if (v.repeat) {
    const cnt = Number(values[v.repeat.countField] ?? 0);
    for (let i = 0; i < cnt; i++) {
      for (const f of v.repeat.item) {
        emit([{ ...f, name: `${f.name}_${i}` }]);
      }
    }
  }
  // 條件式尾欄位：只有當控制欄位等於指定值時才寫尾巴
  if (v.tailIf) {
    const ctrl = values[v.tailIf.field];
    if (Number(ctrl) === v.tailIf.equals) emit(v.tailIf.tail);
  }
  return w.build();
}

