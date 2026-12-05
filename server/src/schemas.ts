/**
 * opcode 欄位表。
 *
 * 每筆都是從反編譯碼的讀寫序逐一抄下（見 `PROTOCOL_SPEC.md` §5），
 * 已能反推出語意的欄位就用真名，其餘保留 `f0`、`f1`…。
 *
 * `c2s` / `s2c` 各可有多個 *variant*：
 *   - `compressed`：該 variant 只在壓縮開／關時成立（位置欄位會變型別）
 *   - 沒有 variant 時代表兩種模式共用同一組欄位
 *
 * 用法：
 *   import { schemas, lookup } from './schemas.ts';
 *   const s = lookup(1001);                  // → { op, c2s: [...], s2c: ... }
 *   const r = new Reader(payload, compressed);
 *   r.struct(s.c2s[0].fields);
 */

import type { Field } from './codec.ts';

export interface Variant {
  /** 該 variant 適用的壓縮模式；undefined = 兩種都適用 */
  compressed?: boolean;
  fields: Field[];
  /** 反編譯碼中的額外資訊（條件、迴圈等） */
  note?: string;
}

export interface OpcodeSchema {
  op: number;
  /** 語意名稱（能從 handler 字串或呼叫端確認時才有） */
  name?: string;
  c2s?: Variant[];
  s2c?: Variant[];
}

const f = (name: string, type: Field['type'], note?: string): Field => ({ name, type, note });

/**
 * 共用的「角色基本資料」區塊。
 *
 * `sub_A30320`（1101 S2C）與 `sub_A30BF0`（1103 S2C）讀到的是同一個結構，
 * 成員順序完全一致，對應物件上的 `v25[8]`、`v25[10]`、`v25[13..26]` 等欄位。
 */
const CHARACTER_BLOCK: Field[] = [
  f('handle', 'u32', 'sub_579380 的執行緒/物件 handle（伺服器配發）'),
  f('key', 'u32', '同上，第二個 handle'),
  f('nameLen', 'u32', '名字長度（含結尾 0）'),
  f('name', 'bytes:nameLen', '角色名稱，UTF-8/CP949 混用'),
  f('level', 'u32', 'v25[8]：等級'),
  f('exp', 'u32', 'v42[4] 來源'),
  f('class', 'u32', 'v33：給 sub_579380 的職業/型別'),
  f('look', 'u32', 'v39：外觀 id'),
  f('posX', 'f32', '出生座標'),
  f('posY', 'f32', '出生座標（z 恆為 0）'),
  f('money', 'u32', 'v35'),
  f('cash', 'u32', 'v36'),
];

export const schemas: OpcodeSchema[] = [
  // ------------------------------------------------------------------
  {
    op: 1001,
    name: 'SyncPosition（練習模式 sub_990FD0／對戰 sub_A1B160 與其讀取端 sub_A1B370）',
    c2s: [
      {
        compressed: true,
        fields: [f('a', 'i8'), f('b', 'i8'), f('c', 'i8'), f('x', 'half'), f('y', 'half'), f('z', 'half')],
        note: '壓縮開：三個座標為 16-bit half-float（1-5-10，bias 7）',
      },
      {
        compressed: false,
        fields: [f('a', 'i8'), f('b', 'i8'), f('c', 'i8'), f('x', 'f32'), f('y', 'f32'), f('z', 'f32')],
        note: '壓縮關：座標直接是 f32',
      },
    ],
    s2c: [
      {
        compressed: true,
        fields: [f('a', 'u8'), f('b', 'u8'), f('c', 'u8'), f('x', 'half'), f('y', 'half'), f('z', 'half')],
      },
      {
        compressed: false,
        fields: [f('a', 'u8'), f('b', 'u8'), f('c', 'u8'), f('x', 'f32'), f('y', 'f32'), f('z', 'f32')],
      },
    ],
  },
  // ------------------------------------------------------------------
  {
    op: 1101,
    name: 'UserLogin（CLogicLayer_Game::ProcessPacket_UserLogin）',
    c2s: [
      {
        fields: [
          f('accountId', 'i32', 'dword_11B6D08：帳號 id'),
          f('nameLen', 'i32', 'dword_11B6CF0 - 1；0 代表沒名字'),
          f('name', 'bytes:nameLen', 'dword_11B6CEC'),
          f('channel', 'i32', 'dword_11B6CFC'),
          f('f3', 'i32', 'dword_11B6C7C'),
          f('f4', 'i32', 'dword_11B6D00'),
          f('f5', 'i32', 'dword_11B6D04'),
          f('f6', 'f32', 'flt_11B6D0C'),
          f('count', 'i32', 'dword_11B6E04：後續 (len, bytes) 組數'),
          f('pairs', 'bytes:count', 'for (i<count) { i32 len; bytes[len] }（dword_11B6D14，每組 3 個 dword）'),
          f('f9', 'i32', 'dword_11B6C80'),
        ],
        note: 'pairs 是變長陣列，每個元素先一個 i32 長度再該長度的 bytes',
      },
    ],
    s2c: [
      {
        fields: [
          ...CHARACTER_BLOCK.slice(0, 9),
          f('pairs', 'bytes:0', 'for (m < v37) { i32 len; bytes[len] }'),
          f('v43', 'u32', 'sub_5499F0 的旗標'),
          f('v34', 'u32'),
          f('v35', 'u32', '下方 vtable+268 的前三個參數'),
          f('v36', 'u32'),
        ],
      },
    ],
  },
  // ------------------------------------------------------------------
  {
    op: 1102,
    name: 'UserLogout',
    c2s: [{ fields: [f('handle', 'i32', 'ExecutingProxy（null → 由伺服器代入）')] }],
    s2c: [{ fields: [f('handle', 'u32')] }],
  },
  // ------------------------------------------------------------------
  {
    op: 1103,
    name: 'UserRequest（請求角色清單／選角；sub_A30BF0 是讀取端）',
    c2s: [{ fields: [f('channel', 'i32', 'dword_11B6CFC')] }],
    s2c: [
      {
        fields: [
          f('count', 'u32', 'v44：角色數量'),
          f('characters', 'bytes:0', '每筆 = CHARACTER_BLOCK 去掉最後兩個 u32'),
        ],
        note: '每筆角色：handle, key, nameLen, name, level, exp, class, look, x, y',
      },
    ],
  },
  // ------------------------------------------------------------------
  // 球場物件同步（1027–1034）：同一模式「3 bytes 狀態 + 座標 + 尾欄位」
  // ------------------------------------------------------------------
  {
    op: 1027,
    name: '物件位置同步（三／四軸）',
    // C2S：練習版 00993AA0 送 3 軸（9/15），對戰版 00A225E0 送 4 軸（11/19）。
    // S2C：sub_A22860 一律讀 4 軸（11/19）。w 為第 4 個座標。
    c2s: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('z','half'), f('w','half')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('z','f32'), f('w','f32')] },
    ],
    s2c: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('z','half'), f('w','half')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('z','f32'), f('w','f32')] },
    ],
  },
  {
    op: 1028,
    name: '物件位置同步（雙軸）',
    c2s: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32')] },
    ],
    s2c: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32')] },
    ],
  },
  {
    op: 1029,
    name: '物件速度／向量（不受壓縮影響）',
    c2s: [{ fields: [f('a','u32'), f('b','u32'), f('c','u32'), f('x','f32'), f('y','f32'), f('z','f32')] }],
    s2c: [{ fields: [f('a','u32'), f('b','u32'), f('c','u32'), f('x','f32'), f('y','f32'), f('z','f32')] }],
  },
  {
    op: 1030,
    name: '物件運動參數（不受壓縮影響）',
    c2s: [{ fields: [f('a','u32'), f('b','u32'), f('f0','f32'), f('f1','f32'), f('f2','f32'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }],
    s2c: [{ fields: [f('a','u32'), f('b','u32'), f('f0','f32'), f('f1','f32'), f('f2','f32'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }],
  },
  {
    op: 1031,
    name: '物件位置 + 旗標',
    // 注意：客戶端（00993C60）只寫到 n1，總長 13 / 17 bytes；
    // 對戰版 00A23920 多一個 n2，但那是伺服器→客戶端的方向（S2C 17 / 21）。
    c2s: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('f1','u8'), f('f2','u8'), f('n1','i32')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('f1','u8'), f('f2','u8'), f('n1','i32')] },
    ],
    s2c: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('f1','u8'), f('f2','u8'), f('n1','i32'), f('n2','i32')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('f1','u8'), f('f2','u8'), f('n1','i32'), f('n2','i32')] },
    ],
  },
  {
    op: 1032,
    name: '物件狀態切換（兩位元組）',
    c2s: [{ fields: [f('a','u8'), f('b','i8')] }],
    s2c: [{ fields: [f('a','u8'), f('b','i8')] }],
  },
  {
    op: 1033,
    name: '物件位置（單一位元組 + 三軸）',
    c2s: [
      { compressed: true, fields: [f('a','u8'), f('x','half'), f('y','half'), f('z','half')] },
      { compressed: false, fields: [f('a','u8'), f('x','f32'), f('y','f32'), f('z','f32')] },
    ],
    s2c: [
      { compressed: true, fields: [f('a','u8'), f('x','half'), f('y','half'), f('z','half')] },
      { compressed: false, fields: [f('a','u8'), f('x','f32'), f('y','f32'), f('z','f32')] },
    ],
  },
  {
    op: 1034,
    name: '物件位置 + 尾旗標',
    c2s: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('z','half'), f('tail','u8')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('z','f32'), f('tail','u8')] },
    ],
    s2c: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('z','half'), f('tail','u8')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('z','f32'), f('tail','u8')] },
    ],
  },  // 1035：兩個位元組（對戰切換系），與 1032 同型但數值語意不同
  {
    op: 1035,
    name: '物件狀態切換（兩位元組，1035）',
    c2s: [{ fields: [f('a','u8'), f('b','u8')] }],
    s2c: [{ fields: [f('a','u8'), f('b','u8')] }],
  },

];

/** 取某個 opcode 的欄位描述；找不到回 undefined。 */
export function lookup(op: number): OpcodeSchema | undefined {
  return schemas.find((s) => s.op === op);
}

/** 依壓縮模式挑 variant。 */
export function pick(variants: Variant[] | undefined, compressed: boolean): Variant | undefined {
  if (!variants) return undefined;
  return variants.find((v) => v.compressed === compressed) ?? variants.find((v) => v.compressed === undefined);
}

/** 該 opcode / 方向的固定長度（無變長欄位時才有值）。 */
export function fixedLength(v: Variant | undefined): number | undefined {
  if (!v) return undefined;
  const SIZE: Record<string, number> = { u8: 1, i8: 1, u16: 2, i16: 2, u32: 4, i32: 4, f32: 4, half: 2 };
  let n = 0;
  for (const fl of v.fields) {
    const kind = fl.type.split(':')[0];
    if (SIZE[kind] === undefined) return undefined;
    n += SIZE[kind];
  }
  return n;
}
