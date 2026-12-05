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
  /**
   * 條件式尾欄位：前面的 `fields` 都讀完後，只有當 `field` 這個欄位的值
   * 等於 `equals` 時，才繼續讀 `tail`。
   *
   * 目前只有 6633 用到（原版 `sub_9848B0` / `sub_A580D0` 都是
   * `if (a2 == 1)` 才帶 15 bytes 的 GUID）。這種封包長度由「資料內容」
   * 決定，不能只看欄位表。
   */
  tailIf?: { field: string; equals: number; tail: Field[] };
  /**
   * 變長陣列：`countField` 這個欄位的值 = 後面重複 `item` 幾次。
   *
   * 6708 用到（前段 102 bytes + u32 count + 每人 52 bytes）。
   * `fixedLength()` 在有 `repeat` 時回 undefined（長度取決於資料），
   * 需要精確長度時用 `lengthWithValues(v, values)`。
   */
  repeat?: { countField: string; item: Field[] };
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

/**
 * 6633：隊友／對手的 GUID 與名牌資料。
 *
 * 原版 `sub_9848B0`（寫）與 `sub_A580D0`（讀）都是 `if (a2 == 1)` 才帶
 * 15 bytes 的 GUID + 2 個 u8，否則只有前 2 個 u8（共 4 bytes）。
 * 同一 opcode 因此有 4 / 19 兩種長度，取決於第一個欄位的值。
 */
function mk6633(): OpcodeSchema {
  const head = [f('kind','u8'), f('slot','u8')];
  const tail = [f('guid','bytes:15'), f('f1','u8'), f('f2','u8')];
  const one: Variant = { fields: head, tailIf: { field: 'kind', equals: 1, tail } };
  return {
    op: 6633,
    name: '隊友 GUID／名牌（條件式尾欄位）',
    c2s: [one],
    s2c: [{ ...one, fields: [...head], tailIf: { field: 'kind', equals: 1, tail: [...tail] } }],
  };
}
const SCHEMA_6633: OpcodeSchema = mk6633();

/**
 * 6708 的欄位結構（C2S / S2C 共用）。
 *
 * 送出端 sub_A39B30 有 41 個 `sub_C6Fxxx` 寫入；讀取端 sub_A3A220 有 41 個
 * `sub_C6Fxxx` 讀取，順序完全一致 —— 所以同一個 variant 兩邊都能用。
 *
 * 長度：前段 102（27 欄位）+ 每玩家 48 × N。N=1 → 150；
 * `check_sizes` 給的候選 [102, 150, 158] 全部對得上
 * （158 = 102 + 48 + 條件尾段 8）。
 */
const SCHEMA_6708_VARIANTS: Variant[] = [{
  fields: [
    f('worldTick','u32'), f('frame','u32'),
    f('state','u8'), f('prevState','u8'),
    f('clock','u32'), f('clock2','u32'),
    f('homeScore','f32'), f('awayScore','f32'),
    f('shotClock','f32'), f('f4','f32'), f('injury','f32'),
    f('ballX','f32'), f('ballY','f32'), f('ballZ','f32'),
    f('ballVelX','f32'), f('ballVelY','f32'), f('ballVelZ','f32'),
    f('shotX','f32'), f('shotY','f32'), f('shotZ','f32'), f('f20','f32'),
    f('f21','u32'), f('clockZone','u32'), f('f22','u32'), f('f23','u32'),
    f('f24','u32'), f('count','u32'),
  ],
  repeat: {
    countField: 'count',
    item: [
      f('playerId','u32'),
      f('posX','f32'), f('posY','f32'), f('posZ','f32'),
      f('velX','f32'), f('velY','f32'), f('velZ','f32'),
      f('facing','f32'),
      f('anim','u32'), f('state','u32'), f('f31','u32'),
      f('f33','f32'),
    ],
  },
  tailIf: { field: 'f24', equals: 0xffffffff, tail: [f('t0','u32'), f('t1','u32')] },
}];

/**
 * 6707：「全體球員位置／速度快照」。
 *
 * 反組譯 `sub_A31A50` 發現它是**變長**的 —— 抽取器原本誤判成固定 108：
 *
 *     sub_C6F1A0(a2, &v7);              // u32 count（迴圈次數）
 *     for ( i = 0; i < v7; ++i ) {
 *       sub_C6F260(a2, &v5);            // u32 playerId
 *       sub_C6F1A0(a2, &v8);            // u32 flag（>0 → +937 = true）
 *       24 × sub_C6F2C0(a2, ...)        // f32 ×24（+840..+932）
 *     }
 *
 * 讀取端 `read_bytes` 回 [4, 104, 4, 108, 108, 104] 就是在提示這件事
 * （前綴 4 + 104×N）。長度 = 4 + 104×N。
 *
 * 那 24 個 f32 是 +840..+932 連續 24 個（步進 4），剛好 8 組三軸：
 *   840/844/848   852/856/860   864/868/872   876/880/884
 *   888/892/896   900/904/908   912/916/920   924/928/932
 * 每組三軸的語意未定（位置／速度／朝向／目標點…都有可能），但**分組是確定的**。
 */
const SCHEMA_6707_VARIANTS: Variant[] = [{
  fields: [f('count', 'u32')],
  repeat: {
    countField: 'count',
    item: [
      f('playerId', 'u32'),   // sub_C6F260
      f('flag', 'u32'),       // sub_C6F1A0（>0 時把該球員 +937 設成 true）
      // 以下 24 個 f32（sub_C6F2C0 ×24），來源 offset +840 起連續：
      f('q0', 'f32'), f('q1', 'f32'), f('q2', 'f32'),   // +840/844/848
      f('q3', 'f32'), f('q4', 'f32'), f('q5', 'f32'),   // +852/856/860
      f('q6', 'f32'), f('q7', 'f32'), f('q8', 'f32'),   // +864/868/872
      f('q9', 'f32'), f('q10', 'f32'), f('q11', 'f32'), // +876/880/884
      f('q12', 'f32'), f('q13', 'f32'), f('q14', 'f32'),// +888/892/896
      f('q15', 'f32'), f('q16', 'f32'), f('q17', 'f32'),// +900/904/908
      f('q18', 'f32'), f('q19', 'f32'), f('q20', 'f32'),// +912/916/920
      f('q21', 'f32'), f('q22', 'f32'), f('q23', 'f32'),// +924/928/932
    ],
  },
}];

/**
 * 1300：進入房間／成員清單同步。
 *
 * 反組譯 `sub_A4D770`（S2C）與 `sub_A1C920`（C2S）：
 *
 *     sub_C6F320(a2, &v18);   v16 = v18;   // u8 slot（宣告「我在 slot N」）
 *     sub_C6F0E0(a2, &v20);   v17 = v20;   // u8 count
 *     for ( i = 0; i < v17; ++i ) {
 *       sub_C6F320(a2, &v11);              // u8（slot）
 *       sub_C6F320(a2, &v12);              // u8（狀態）
 *     }
 *
 * 長度 = 2 + 2×N。抽取器把它判成固定 4 bytes —— 因為它只看「有幾個讀取
 * 呼叫」，沒有看迴圈的次數。
 *
 * 注意 `C6F320` 看起來像 4-byte（名字有 320），實際是 1 byte。
 */
const SCHEMA_1300_VARIANTS: Variant[] = [{
  fields: [f('slot', 'u8'), f('count', 'u8')],
  repeat: {
    countField: 'count',
    item: [f('memberSlot', 'u8'), f('memberState', 'u8')],
  },
}];

/**
 * 6601：全體球員狀態快照（變長）。
 *
 * 反組譯 `sub_A32A90`：
 *
 *     sub_C6F1A0(a2, &v53);        // u32 模式
 *     sub_C6F1A0(a2, v61);         // u32
 *     sub_C6F1A0(a2, &Src);        // u32 count ← 迴圈次數
 *     for ( i = 0; i < Src; ++i ) {
 *       sub_C6F260(a2, &v47);      // u16 playerId
 *       sub_C6F1A0(a2, &v63);      // u32
 *       sub_C6F1A0(a2, &v51);      // u32
 *       sub_C6F1A0(a2, &v43);      // u32
 *       sub_C6F1A0(a2, &v64);      // u32
 *     }
 *
 * 長度 = 12 + 18×N。抽取器原本判成固定 32 bytes（8 個 u32）—— 它把
 * 迴圈內那 5 個讀取當成只讀一次。
 */
const SCHEMA_6601_VARIANTS: Variant[] = [{
  fields: [f('mode', 'u32'), f('f1', 'u32'), f('count', 'u32')],
  repeat: {
    countField: 'count',
    item: [
      f('playerId', 'u16'),
      f('f0', 'u32'), f('f1', 'u32'), f('f2', 'u32'), f('f3', 'u32'),
    ],
  },
}];

/**
 * 6621：6 組 (u32, u32) 的固定封包 = 48 bytes。
 *
 * 反組譯 `sub_A58460`（送出端，`sub_C6F780` ×12 寫入）：
 *
 *     for ( i = 0; i < 6; ++i ) {
 *       sub_C6F1A0(a2, &v6);  sub_C6F780(v8, v6);
 *       sub_C6F1A0(a2, &v7);  sub_C6F780(v8, v7);
 *     }
 *     dword_11B6084 = 5;     // ← 送出後把狀態機設成 PAUSED
 *
 * 所以它是「6 組計時／比分」的固定封包，不是變長。抽取器判成 8 bytes。
 */
const SCHEMA_6621_VARIANTS: Variant[] = [{
  fields: (() => {
    const out: Field[] = [];
    for (let i = 0; i < 6; i++) {
      out.push(f(`a${i}`, 'u32'), f(`b${i}`, 'u32'));
    }
    return out;
  })(),
}];

/**
 * 1101 / 1103：使用者登入／請求（含**變長字串**）。
 *
 * 反組譯 `sub_A30320`（1101）與 `sub_A30BF0`（1103）：
 *
 *     sub_C6F260(a2, &v28);          // u16
 *     sub_C6F260(a2, &v30);          // u16
 *     sub_C6F1A0(a2, &Size);         // u32 字串長度
 *     sub_C6F080(a2, v31, Size);     // ← 讀 Size 個 bytes（可變）
 *     sub_C6F1A0(a2, v45);           // u32
 *     sub_C6F1A0(a2, &v46);          // u32
 *     sub_C6F1A0(a2, &v33);          // u32
 *     sub_C6F2C0(a2, &v39);          // f32
 *     sub_C6F1A0(a2, &v37);          // u32
 *
 * 那個字串最後叫 `sub_B333C0(..., "%s", v31)` 寫進角色名稱 —— 就是暱稱。
 * 長度是**執行期決定的**，所以整包長度不固定（抽取器原本判成固定 52/56）。
 *
 * 1103 是「一次多個」的形式：u32 count，然後 count 次同樣的區塊。
 */
const SCHEMA_1101_VARIANTS: Variant[] = [{
  fields: [
    f('f0', 'u16'),
    f('f1', 'u16'),
    f('nameLen', 'u32', '暱稱長度（含 NUL）'),
    f('name', 'bytes:nameLen', '暱稱字串，sub_B333C0("%s") 寫進角色名稱'),
    f('f4', 'u32'),
    f('f5', 'u32'),
    f('f6', 'u32'),
    f('f7', 'f32'),
    f('f8', 'u32'),
  ],
}];

const SCHEMA_1103_VARIANTS: Variant[] = [{
  fields: [f('count', 'u32')],
  repeat: {
    countField: 'count',
    item: [
      f('f0', 'u16'),
      f('f1', 'u16'),
      f('nameLen', 'u32'),
      f('name', 'bytes:nameLen'),
      f('f4', 'u32'),
      f('f5', 'u32'),
      f('f6', 'u32'),
      f('f7', 'f32'),
      f('f8', 'u32'),
    ],
  },
}];

const MANUAL_SCHEMAS: OpcodeSchema[] = [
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
    // S2C 反組譯 sub_A30320：9 個讀取，其中一個是變長字串。
    //   260:u16, 260:u16, 1A0:u32 Size, 080:bytes[Size], 1A0:u32,
    //   1A0:u32, 1A0:u32, 2C0:f32, 1A0:u32
    // 那個字串經 sub_B333C0("%s") 寫進角色名稱，就是暱稱。
    // 長度 = 22 + nameLen（不是固定 52）。
    s2c: [{
      fields: [
        f('handle', 'u16'),
        f('key', 'u16'),
        f('nameLen', 'u32', '暱稱長度'),
        f('name', 'bytes:nameLen', '暱稱（sub_B333C0 "%s"）'),
        f('level', 'u32'),
        f('f1', 'u32'),
        f('class', 'u32'),
        f('look', 'f32'),
        f('f2', 'u32'),
      ],
    }],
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
    s2c: SCHEMA_1103_VARIANTS,
  },
  // ------------------------------------------------------------------
  // 球場物件同步（1027–1034）：同一模式「3 bytes 狀態 + 座標 + 尾欄位」
  // ------------------------------------------------------------------
  {
    op: 1027,
    name: '物件位置同步（三／四軸）',
    // C2S：練習版 00993AA0 送 3 軸（9/15），對戰版 00A225E0 送 4 軸（11/19）。
    // S2C：sub_A22860 一律讀 4 軸（11/19）。w 為第 4 個座標。
    // 4 座標（對戰版 00A225E0 與所有 S2C 讀取端）
    c2s: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('z','half'), f('w','half')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('z','f32'), f('w','f32')] },
    ],
    s2c: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('z','half'), f('w','half')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('z','f32'), f('w','f32')] },
    ],
    /**
     * 練習版 00993AA0 只寫 3 座標（9 / 15 bytes）。
     * 這不是「另一個 variant」，而是同一方向的較短形態——放在 note 是為了
     * 不讓 `pick()` 誤選它去組包；`lengthSetsOf()` 會靠 `shortC2S` 得知
     * 這個 opcode 的 C2S 不只一種長度。
     */
    shortC2S: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('z','half')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('z','f32')] },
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
    // 三個 C2S 寫入端（長度 13 / 17 / 21）：
    //   00993C60（練習版，壓縮開）只寫到 n1 → 13
    //   00993C60（壓縮關）              → 17
    //   00A23920（對戰版，壓縮關）多一個 n2 → 21
    // 讀取端 sub_A23BE0 是兩個 i32（17 / 21）。
    //
    // `pick()` 會回傳**最長**的變體，所以伺服器收到 13 bytes 時靠
    // `relay()` 的寬容讀取（尾端不足補 0）處理。
    c2s: [
      { compressed: true, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','half'), f('y','half'), f('f1','u8'), f('f2','u8'), f('n1','i32')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('f1','u8'), f('f2','u8'), f('n1','i32')] },
      { compressed: false, fields: [f('a','u8'), f('b','u8'), f('c','u8'), f('x','f32'), f('y','f32'), f('f1','u8'), f('f2','u8'), f('n1','i32'), f('n2','i32')] },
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
  SCHEMA_6633,

  // ==== 協定缺口：客戶端會送、但伺服器派發表 00A4BE60 沒有 case ====
  // 來源 tools/gap_ops.json（由 tools/gen_c2s_map.py 掃出）。
  // 這些 op 一旦被靜默丟棄，客戶端會卡在等待狀態，所以伺服器必須明確處理。
  {
    op: 1029,
    name: '物件速度／朝向向量（練習模式）',
    note: '不走 half-float 壓縮，固定 24 bytes',
    c2s: [{ fields: [f('a','u32'), f('b','u32'), f('c','u32'), f('x','f32'), f('y','f32'), f('z','f32')] }],
    s2c: [{ fields: [f('a','u32'), f('b','u32'), f('c','u32'), f('x','f32'), f('y','f32'), f('z','f32')] }],
  },
  {
    op: 1030,
    name: '物件狀態陣列（練習模式）',
    note: '不走 half-float 壓縮，固定 32 bytes',
    c2s: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','u32'), f('f3','u32'), f('f4','u32'), f('f5','u32'), f('f6','u32'), f('f7','u32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','u32'), f('f3','u32'), f('f4','u32'), f('f5','u32'), f('f6','u32'), f('f7','u32')] }],
  },
  {
    // sub_A1AAD0：host 每 0.5 秒（flt_11B6058 > 0.5）對**每個玩家**各送一包。
    // 每包內容固定 28 bytes：
    //   u32 id
    //   f32 ×3  該玩家的座標
    //   f32 ×3  球的座標（this+136 的 vtable +140）
    // 組語驗證：tools/check_sizes.read_bytes(0xA1AAD0) = [28, 28]
    op: 1036,
    name: 'host 的玩家座標快照（每玩家一包）',
    note: '固定 28 bytes：u32 id + 3×f32 玩家座標 + 3×f32 球座標',
    c2s: [{ fields: [
      f('id','u32'),
      f('px','f32'), f('py','f32'), f('pz','f32'),
      f('bx','f32'), f('by','f32'), f('bz','f32'),
    ] }],
  },
  {
    op: 1037,
    name: '離場／結束對戰通知',
    note: '空封包；CLogicLayer_Game 在 this+879 != 0 時送出',
    c2s: [{ fields: [] }],
  },
  {
    op: 6623,
    name: '玩家入替／換人',
    note: '兩個欄位都是 dword（組語確認 sub_C6F800 與 sub_C6F780 都寫 4 bytes）→ 8 bytes',
    c2s: [{ fields: [f('index','u32'), f('mode','u32')] }],
  },
  {
    op: 6662,
    name: '對戰層無參數通知',
    note: '空封包（sub_A152F0）',
    c2s: [{ fields: [] }],
  },
  {
    op: 6708,
    name: '對戰狀態回報（全域 + 每玩家的陣列）',
    note: '102 + 48×N；N=人數。C2S / S2C 結構完全對稱（41 個寫入 vs 41 個讀取），共用長度 158 等於 102+48+8',
    c2s: SCHEMA_6708_VARIANTS,
    s2c: SCHEMA_6708_VARIANTS,
  },
  {
    op: 6601,
    name: '全體球員狀態快照（變長）',
    note: '12 + 18×N。sub_A32A90 是迴圈讀取，抽取器原本誤判成固定 32',
    s2c: SCHEMA_6601_VARIANTS,
  },
  {
    op: 6621,
    name: '6 組計時／比分（固定 48 bytes）',
    note: 'sub_A58460 用 for(i<6) 寫入 12 個 u32；送出後把狀態機設成 5（PAUSED）',
    s2c: SCHEMA_6621_VARIANTS,
  },
  {
    op: 1300,
    name: '進入房間／成員清單同步（宣告 slot + 名單）',
    note: '2 + 2×N。sub_A4D770 是迴圈讀取，抽取器原本誤判成固定 4 bytes',
    c2s: SCHEMA_1300_VARIANTS,
    s2c: SCHEMA_1300_VARIANTS,
  },
  {
    op: 6707,
    name: '全體球員位置／速度快照',
    note: '變長：4 + 104×N（N=人數）。反組譯 sub_A31A50 的 for 迴圈才有辦法確定，抽取器原本誤判成固定 108',
    s2c: SCHEMA_6707_VARIANTS,
  },
];


// ==== BEGIN AUTO-GENERATED（tools/gen_schemas_tail.py）====
// 以下由 tools/gen_schemas_tail.py 從 tools/spec_fields.json 產生。
// 欄位名稱一律是 f0, f1, …（語意未定）；note: 'auto' 表示未經人工確認。
const AUTO_SCHEMAS: OpcodeSchema[] = [
  {
    op: 1000,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32'), f('f2','f32'), f('f3','f32'), f('f4','f32')] }, { fields: [f('f0','i32'), f('f1','i32'), f('f2','f32'), f('f3','f32'), f('f4','f32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','f32'), f('f3','f32'), f('f4','f32')] }],
  },
  {
    op: 1001,
    name: '（自動抽取，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1003,
    name: '8 個座標（多點資料）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32'), f('f13','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32'), f('f13','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16'), f('f13','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16'), f('f13','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32'), f('f13','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16'), f('f13','u8')] }],
  },
  {
    op: 1004,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
  },
  {
    op: 1007,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','i32'), f('f7','u8'), f('f8','u8'), f('f9','u8'), f('f10','u8'), f('f11','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','i32'), f('f7','u8'), f('f8','u8'), f('f9','u8'), f('f10','u8'), f('f11','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','i32'), f('f7','u8'), f('f8','u8'), f('f9','u8'), f('f10','u8'), f('f11','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','i32'), f('f7','u8'), f('f8','u8'), f('f9','u8'), f('f10','u8'), f('f11','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','u32'), f('f7','u8'), f('f8','u8'), f('f9','u8'), f('f10','u8'), f('f11','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u32'), f('f7','u8'), f('f8','u8'), f('f9','u8'), f('f10','u8'), f('f11','u8')] }],
  },
  {
    op: 1008,
    name: '8 個座標（多點資料）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32'), f('f13','f32'), f('f14','f32'), f('f15','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32'), f('f13','f32'), f('f14','f32'), f('f15','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16'), f('f13','u16'), f('f14','u16'), f('f15','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16'), f('f13','u16'), f('f14','u16'), f('f15','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32'), f('f13','f32'), f('f14','f32'), f('f15','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16'), f('f13','u16'), f('f14','u16'), f('f15','u8')] }],
  },
  {
    op: 1009,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','f32'), f('f6','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u16'), f('f6','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u16'), f('f6','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u16'), f('f6','u16')] }],
  },
  {
    op: 1011,
    name: '5 個座標（多點資料）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16')] }],
  },
  {
    op: 1012,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }],
  },
  {
    op: 1013,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1015,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
  },
  {
    op: 1016,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','i32'), f('f8','u8'), f('f9','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','i32'), f('f8','u8'), f('f9','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','i32'), f('f8','u8'), f('f9','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','i32'), f('f8','u8'), f('f9','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','u32'), f('f8','u8'), f('f9','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u32'), f('f8','u8'), f('f9','u8')] }],
  },
  {
    op: 1017,
    name: '8 個座標（多點資料）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u8')] }],
  },
  {
    op: 1018,
    name: '9 個座標（多點資料）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32'), f('f10','f32'), f('f11','f32'), f('f12','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16'), f('f9','u16'), f('f10','u16'), f('f11','u16'), f('f12','u16')] }],
  },
  {
    op: 1019,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','u8'), f('f6','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','u8'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u8'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u8'), f('f6','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','u8'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u8'), f('f6','u8')] }],
  },
  {
    op: 1020,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }],
  },
  {
    op: 1021,
    name: '5 個座標（多點資料）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16'), f('f7','u16'), f('f8','u16')] }],
  },
  {
    op: 1022,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16')] }],
  },
  {
    op: 1023,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1024,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1025,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1026,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1027,
    name: '（自動抽取，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u16')] }],
  },
  {
    op: 1028,
    name: '（自動抽取，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
  },
  {
    op: 1031,
    name: '（自動抽取，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','u8'), f('f6','u8'), f('f7','i32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','u8'), f('f6','u8'), f('f7','i32'), f('f8','i32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u8'), f('f6','u8'), f('f7','i32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u8'), f('f6','u8'), f('f7','i32'), f('f8','i32')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','u8'), f('f6','u8'), f('f7','u32'), f('f8','u32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u8'), f('f6','u8'), f('f7','u32'), f('f8','u32')] }],
  },
  {
    op: 1032,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }, { fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 1033,
    name: '（自動抽取，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','f32'), f('f2','f32'), f('f3','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','f32'), f('f2','f32'), f('f3','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u16'), f('f2','u16'), f('f3','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u16'), f('f2','u16'), f('f3','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','f32'), f('f2','f32'), f('f3','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u16'), f('f2','u16'), f('f3','u16')] }],
  },
  {
    op: 1034,
    name: '（自動抽取，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16'), f('f6','u8')] }],
  },
  {
    op: 1035,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }, { fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 1038,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }],
  },
  {
    op: 1039,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }],
  },
  {
    op: 1040,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1041,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16')] }],
  },
  {
    op: 1042,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1043,
    name: '2D 位置（x, z；y 恆 0）（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1044,
    name: '2D 位置 + 1 個額外浮點（對戰動作，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16'), f('f6','u16')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','f32'), f('f5','f32'), f('f6','f32')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u16'), f('f5','u16')] }],
  },
  {
    op: 1045,
    name: '純事件（無座標）（對戰動作，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 1046,
    name: '純事件（無座標）（對戰動作，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 1047,
    name: '純事件（無座標）（對戰動作，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 1060,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32')] }],
  },
  {
    op: 1102,
    name: 'ProcessPacket_UserLogout — 使用者登出',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 1103,
    name: 'ProcessPacket_UserRequest — 使用者請求',
    c2s: [{ fields: [f('f0','i32')] }],
  },
  {
    op: 1200,
    name: '（自動抽取，語意未定）',
    s2c: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','u32'), f('f3','u32'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32'), f('f9','f32')] }],
  },
  {
    op: 1230,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8')] }],
    s2c: [{ fields: [f('f0','u8')] }],
  },
  {
    op: 1231,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8')] }],
    s2c: [{ fields: [f('f0','u8')] }],
  },
  {
    op: 1240,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8')] }],
  },
  {
    op: 1241,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8')] }],
  },
  {
    op: 1242,
    name: '（自動抽取，語意未定）',
    c2s: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','i32'), f('f6','u8'), f('f7','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','i32'), f('f6','u8'), f('f7','u8')] }],
    s2c: [{ compressed: false, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','f32'), f('f4','f32'), f('f5','u32'), f('f6','u8'), f('f7','u8')] }, { compressed: true, fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u16'), f('f4','u16'), f('f5','u32'), f('f6','u8'), f('f7','u8')] }],
  },
  {
    op: 1243,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8')] }],
  },
  {
    op: 1244,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }, { fields: [] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 1245,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 1300,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8')] }, { fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8')] }],
  },
  {
    op: 1301,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8')] }],
    s2c: [{ fields: [f('f0','u8')] }],
  },
  {
    op: 1304,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 1305,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 5011,
    name: 'call_relax — 放鬆／就緒',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 5013,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 5014,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 5015,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6500,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32'), f('f2','f32'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','f32'), f('f3','f32'), f('f4','f32'), f('f5','f32'), f('f6','f32'), f('f7','f32'), f('f8','f32')] }],
  },
  {
    op: 6501,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32'), f('f2','f32'), f('f3','f32'), f('f4','f32'), f('f5','i32'), f('f6','u8')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','f32'), f('f3','f32'), f('f4','f32'), f('f5','u8'), f('f6','u8')] }],
  },
  {
    op: 6600,
    name: '計時／回合事件（4×u32）',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32'), f('f2','i32'), f('f3','i32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','u32'), f('f3','u32')] }],
  },
  {
    op: 6602,
    name: 'call_start — 比賽開始',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32'), f('f2','i32'), f('f3','f32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32'), f('f2','u32'), f('f3','f32')] }],
  },
  {
    op: 6603,
    name: '8×u8 的事件（可能是球員名單狀態）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u8'), f('f5','u8'), f('f6','u8'), f('f7','u8')] }],
  },
  {
    op: 6604,
    name: '單一 u32 的規則事件',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6605,
    name: '單一 u32 的規則事件',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6606,
    name: 'call_violation — 一般違例',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6607,
    name: '單一 u32 的規則事件',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6608,
    name: '規則事件（空封包）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6609,
    name: '規則事件（空封包）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6610,
    name: '單一 u32 的規則事件',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6611,
    name: '單一 u32 的規則事件（sub_A47180 廣播）',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6612,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }, { fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6613,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6614,
    name: 'call_violation_8sec — 8 秒違例',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6615,
    name: 'call_violation_5sec — 5 秒違例',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6616,
    name: '2×u32 的規則事件',
    s2c: [{ fields: [f('f0','u32'), f('f1','u32')] }],
  },
  {
    op: 6617,
    name: '2×u32 的規則事件',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32')] }],
  },
  {
    op: 6618,
    name: 'call_violation_backcourt — 回場違例',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6619,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }, { fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6620,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6621,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32')] }],
  },
  {
    op: 6622,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [f('f0','i32'), f('f1','i32')] }],
    s2c: [{ fields: [f('f0','u32'), f('f1','u32')] }],
  },
  {
    op: 6625,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }, { fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6627,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6628,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6629,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }, { fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6630,
    name: 'call_violation_3sec — 3 秒違例（禁區）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6631,
    name: '單一 u32 的規則事件',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6632,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [f('f0','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
  {
    op: 6640,
    name: '規則事件（空封包）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6660,
    name: '（未分類的 66xx）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6661,
    name: '放棄比賽（T_MSG_GIVEUP）',
    c2s: [{ fields: [] }],
    s2c: [{ fields: [] }],
  },
  {
    op: 6702,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','i32')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8'), f('f3','u8'), f('f4','u32')] }],
  },
  {
    op: 6703,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8'), f('f1','u8')] }],
    s2c: [{ fields: [f('f0','u8'), f('f1','u8')] }],
  },
  {
    op: 6704,
    name: '（自動抽取，語意未定）',
    s2c: [{ fields: [f('f0','u8'), f('f1','u8'), f('f2','u8')] }],
  },
  {
    op: 6705,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','u8')] }],
    s2c: [{ fields: [f('f0','u8')] }],
  },
  {
    op: 6706,
    name: '（自動抽取，語意未定）',
    s2c: [{ fields: [] }],
  },
  {
    op: 20005,
    name: '（自動抽取，語意未定）',
    c2s: [{ fields: [f('f0','i32')] }, { fields: [f('f0','i32'), f('f1','i32')] }],
    s2c: [{ fields: [f('f0','u32')] }],
  },
];
// ==== END AUTO-GENERATED ====

export const schemas: OpcodeSchema[] = [...MANUAL_SCHEMAS, ...AUTO_SCHEMAS];













/**
 * 同一個方向所有變體的「可能長度集合」聯集。
 *
 * 用途：判斷能不能原樣轉發。1027 的 C2S 有兩種寫入端（練習版 3 座標、
 * 對戰版 4 座標），但 `pick()` 只會回傳其中一種，光看 pick 的結果會誤判
 * 成「跟 S2C 同形」。
 */
export function lengthSetsOf(s: OpcodeSchema | undefined, dir: 'c2s' | 's2c'): Set<number> | undefined {
  const list = dir === 'c2s' ? [...(s?.c2s ?? []), ...(s?.shortC2S ?? [])] : s?.[dir];
  if (!list?.length) return undefined;
  const out = new Set<number>();
  for (const v of list) {
    const base = fixedLength(v);
    if (base === undefined) return undefined;
    out.add(base);
    if (v.tailIf) {
      const w = fixedLengthWithTail(v);
      if (w === undefined) return undefined;
      out.add(w);
    }
  }
  return out;
}

/** 取某個 opcode 的欄位描述；找不到回 undefined。 */
export function lookup(op: number): OpcodeSchema | undefined {
  return schemas.find((s) => s.op === op);
}

/** 依壓縮模式挑 variant。 */
export function pick(variants: Variant[] | undefined, compressed: boolean): Variant | undefined {
  if (!variants) return undefined;
  // 同一個壓縮模式下可能有多個寫入端（長度不同，例如 1031 的 17 / 21）。
  // 取**最長**的那一個：伺服器組包時要用最完整的欄位，收到較短的封包
  // 則由 `relay()` 的寬容讀取（尾端補 0）處理。
  const same = variants.filter((v) => v.compressed === compressed);
  const pool = same.length ? same : variants.filter((v) => v.compressed === undefined);
  if (!pool.length) return undefined;
  return pool.reduce((a, b) => ((fixedLength(b) ?? 0) > (fixedLength(a) ?? 0) ? b : a));
}

/** 該 opcode / 方向的固定長度（無變長欄位時才有值）。 */
/** 單一欄位的固定 byte 數；變長欄位（bytes:name）回 undefined。 */
export function fieldSize(type: string): number | undefined {
  const [kind, ref] = type.split(':');
  switch (kind) {
    case 'u8': case 'i8': return 1;
    case 'u16': case 'i16': case 'half': return 2;
    case 'u32': case 'i32': case 'f32': return 4;
    case 'bytes': return /^\d+$/.test(ref ?? '') ? Number(ref) : undefined;
    default: return undefined;      // bytes:name 長度由前面的欄位決定
  }
}

/**
 * 這個 variant 的固定長度；變長就回 undefined。
 *
 * 有 `tailIf` 時回傳「最小長度」（不含條件式尾欄位），因為實際長度要看
 * 資料內容。要算含尾巴的長度請用 `fixedLengthWithTail()`。
 */
export function fixedLength(v: Variant | undefined): number | undefined {
  if (!v) return undefined;
  // 有 repeat（變長陣列）就沒有固定長度
  if (v.repeat) return undefined;
  let n = 0;
  for (const fl of v.fields) {
    const s = fieldSize(fl.type);
    if (s === undefined) return undefined;
    n += s;
  }
  return n;
}

/** 含條件式尾欄位的最大長度（用於「可能的長度集合」）。 */
/** 依「實際資料值」算長度（有 repeat 時需要）。 */
export function lengthWithValues(
  v: Variant | undefined, values: Record<string, any>,
): number | undefined {
  if (!v) return undefined;

  /**
   * 算一個欄位的長度，支援兩種「執行期才定」的形式：
   *   - `bytes:name`  → 長度取自 `values[name]`（例如暱稱長度欄位）
   *   - 有 repeat 時，`values` 只看得到共用欄位；item 內的 `bytes:name`
   *     一律當成「值來自同一筆 item」，用 `values[name]` 代入（同一結構
   *     的每一筆通常長度相同；不同時這裡回 undefined 讓呼叫端知道）。
   */
  const sizeOf = (type: string): number | undefined => {
    const [kind, ref] = type.split(':');
    if (kind === 'bytes' && ref !== undefined && !/^\d+$/.test(ref)) {
      const raw = values[ref];
      if (raw === undefined || raw === null) return undefined;
      const num = Number(raw);
      return Number.isFinite(num) ? num : undefined;
    }
    return fieldSize(type);
  };

  let n = 0;
  for (const fl of v.fields) {
    const sz = sizeOf(fl.type);
    if (sz === undefined) return undefined;
    n += sz;
  }
  if (v.repeat) {
    const cnt = Number(values[v.repeat.countField] ?? 0);
    let per = 0;
    for (const fl of v.repeat.item) {
      const sz = sizeOf(fl.type);
      if (sz === undefined) return undefined;
      per += sz;
    }
    n += per * cnt;
  }
  if (v.tailIf) {
    if (Number(values[v.tailIf.field] ?? 0) === v.tailIf.equals) {
      for (const fl of v.tailIf.tail) {
        const sz = sizeOf(fl.type);
        if (sz === undefined) return undefined;
        n += sz;
      }
    }
  }
  return n;
}

export function fixedLengthWithTail(v: Variant | undefined): number | undefined {
  const base = fixedLength(v);
  if (base === undefined || !v?.tailIf) return base;
  let n = base;
  for (const fl of v.tailIf.tail) {
    const s = fieldSize(fl.type);
    if (s === undefined) return undefined;
    n += s;
  }
  return n;
}
