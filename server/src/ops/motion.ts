/**
 * 球場物件的位置／狀態同步封包（1027–1034）。
 *
 * 這一組全部遵循同一個模式：
 *
 *   [3 bytes 狀態] + [座標] + [物件專屬欄位]
 *
 * - 前 3 bytes 是 `u8 a, u8 b, u8 c`（物件 handle 低 byte、狀態、旗標）
 * - 座標在壓縮開時是 1-5-10 half-float，壓縮關時是 f32
 * - **z 軸恆為 0**（原版每個 handler 結尾都寫 `a5[1] = 0.0`）
 *
 * 各 opcode 的座標數與尾欄位不同，整理如下（`x`/`y` 為座標）：
 *
 * | op | 座標數 | 尾欄位 | 來源寫入端 |
 * |---:|---:|---|---|
 * | 1027 | 3 或 4 | — | `00993AA0`（3）/ `00A225E0`（4） |
 * | 1028 | 2 | — | `00991160` / `00A1B470` |
 * | 1031 | 2 | u8×2 + i32（C2S）/ i32×2（S2C） | `00993C60` / `00A23920` |
 * | 1033 | 3 | — | `00993F20` / `00A23EE0` |
 * | 1034 | 3 | u8 | `00991800` / `00A1C570` |
 *
 * **1027 的座標數依模式而定**：`CLogicLayer_GamePractice` 的 `00993AA0` 送
 * 3 個座標（9 / 15 bytes），`CLogicLayer_Game` 的 `00A225E0` 送 4 個
 * （`a5,a7,a8,a9`，11 / 19 bytes）。讀取端 `sub_A22860` 一律讀 4 個，
 * 其中第 2 個寫進 `a5[2]`、第 3、4 個分別寫進 `a6`/`a7`，最後 `a5[1]=0`。
 * 因此 1027 以 `w`（第 4 座標）是否提供來決定送哪一種。
 *
 * 1032 只有兩個位元組（`u8, u8`，原版還原後是 `v79/v80`，沒有座標）。
 * 1029/1030 是純數值封包（沒有座標壓縮），見下方。
 */

import { Reader, Writer } from '../codec.ts';

/**
 * 1027：物件位置同步。
 *
 * `w` 有值 = 對戰版的 4 座標格式（11 / 19 bytes），
 * 沒給 = 練習版的 3 座標格式（9 / 15 bytes）。**兩種客戶端都讀 4 個**，
 * 短版只是少送一個，伺服器送給客戶端時請用 4 座標。
 */
export function build1027(p: {
  a: number; b: number; c: number; x: number; y: number; z: number; w?: number;
}, compressed: boolean): Uint8Array {
  const w = new Writer(compressed);
  w.u8(p.a).u8(p.b).u8(p.c);
  w.f32(p.x).f32(p.y).f32(p.z);
  if (p.w !== undefined) w.f32(p.w);
  return w.build();
}

export function parse1027(body: Uint8Array, compressed: boolean) {
  const r = new Reader(body, compressed);
  const out = {
    a: r.u8(), b: r.u8(), c: r.u8(),
    x: r.f32(), y: r.f32(), z: r.f32(), w: 0,
  };
  // 練習版只送 3 個座標，剩下的位元組留給第 4 個（不足時補 0）
  if (r.remaining >= (compressed ? 2 : 4)) out.w = r.f32();
  return out;
}

/** 1028：兩個座標（物件在地面上的位置）。 */
export function build1028(p: { a: number; b: number; c: number; x: number; y: number }, compressed: boolean) {
  const w = new Writer(compressed);
  w.u8(p.a).u8(p.b).u8(p.c);
  w.f32(p.x).f32(p.y);
  return w.build();
}

export function parse1028(body: Uint8Array, compressed: boolean) {
  const r = new Reader(body, compressed);
  return { a: r.u8(), b: r.u8(), c: r.u8(), x: r.f32(), y: r.f32() };
}

/**
 * 1029：三個 u32 + 三個 f32（純數值，**不受壓縮開關影響**）。
 *
 * 寫入端 `009919E0`：`u32 a`, `u32 b`, `u32 c`, `f32 ×3`。
 * 讀取端 `sub_A1D3A0` 讀成 3 個 u32 + 3 個 f32（座標軸用 u32 讀但存進 float 陣列）。
 */
export function build1029(p: { a: number; b: number; c: number; x: number; y: number; z: number }) {
  const w = new Writer();
  w.u32(p.a).u32(p.b).u32(p.c).f32(p.x).f32(p.y).f32(p.z);
  return w.build();
}

export function parse1029(body: Uint8Array) {
  const r = new Reader(body, false);
  return { a: r.u32(), b: r.u32(), c: r.u32(), x: r.rawF32(), y: r.rawF32(), z: r.rawF32() };
}

/** 1030：兩個 u32 + 六個 f32（速度／旋轉等向量），同樣不受壓縮影響。 */
export function build1030(p: {
  a: number; b: number; f: [number, number, number, number, number, number];
}) {
  const w = new Writer();
  w.u32(p.a).u32(p.b);
  for (const v of p.f) w.f32(v);
  return w.build();
}

export function parse1030(body: Uint8Array) {
  const r = new Reader(body, false);
  const a = r.u32(), b = r.u32();
  const f: number[] = [];
  for (let i = 0; i < 6; i++) f.push(r.rawF32());
  return { a, b, f };
}

/**
 * 1031：帶旗標的位置封包（玩家進出場／準備狀態）。
 *
 * **C2S 與 S2C 長度不同**：
 *   - C2S（`00993C60`）：`u8,u8,u8, x,y, u8,u8, i32` → 13 / 17 bytes
 *   - S2C（`00A23920` 一路到讀取端 `sub_A23BE0`）：再多一個 `i32` → 17 / 21 bytes
 *
 * 因此 `build1031` 可以帶 `n2`（送 S2C），`parse1031` 讀 C2S 時
 * `n2` 會是 0。
 */
export function build1031(p: {
  a: number; b: number; c: number; x: number; y: number;
  f1: number; f2: number; n1?: number; n2?: number;
}, compressed: boolean): Uint8Array {
  const w = new Writer(compressed);
  w.u8(p.a).u8(p.b).u8(p.c);
  w.f32(p.x).f32(p.y);
  w.u8(p.f1).u8(p.f2);
  w.i32(p.n1 ?? 0);
  // n2 只有 S2C 才有（C2S 13/17 bytes，S2C 17/21 bytes）
  if (p.n2 !== undefined) w.i32(p.n2);
  return w.build();
}

export function parse1031(body: Uint8Array, compressed: boolean) {
  const r = new Reader(body, compressed);
  const a = r.u8(), b = r.u8(), c = r.u8();
  const x = r.f32(), y = r.f32();
  const f1 = r.u8(), f2 = r.u8();
  const n1 = r.remaining >= 4 ? r.i32() : 0;
  const n2 = r.remaining >= 4 ? r.i32() : 0;
  return { a, b, c, x, y, f1, f2, n1, n2 };
}

/** 1032：只有兩個位元組（`sub_A23EA0` 讀 `u8` + `char`）。 */
export function build1032(a: number, b: number): Uint8Array {
  return new Writer().u8(a).i8(b).build();
}

export function parse1032(body: Uint8Array) {
  const r = new Reader(body);
  return { a: r.u8(), b: r.i8() };
}

/** 1033：單一位元組 + 三個座標。 */
export function build1033(p: { a: number; x: number; y: number; z: number }, compressed: boolean) {
  const w = new Writer(compressed);
  w.u8(p.a).f32(p.x).f32(p.y).f32(p.z);
  return w.build();
}

export function parse1033(body: Uint8Array, compressed: boolean) {
  const r = new Reader(body, compressed);
  return { a: r.u8(), x: r.f32(), y: r.f32(), z: r.f32() };
}

/** 1034：三個狀態位元組 + 三個座標 + 一個尾位元組（`00A1C7D0` 的 `v13`）。 */
export function build1034(p: {
  a: number; b: number; c: number; x: number; y: number; z: number; tail: number;
}, compressed: boolean) {
  const w = new Writer(compressed);
  w.u8(p.a).u8(p.b).u8(p.c);
  w.f32(p.x).f32(p.y).f32(p.z);
  w.u8(p.tail);
  return w.build();
}

export function parse1034(body: Uint8Array, compressed: boolean) {
  const r = new Reader(body, compressed);
  const a = r.u8(), b = r.u8(), c = r.u8();
  const x = r.f32(), y = r.f32(), z = r.f32();
  const tail = r.u8();
  return { a, b, c, x, y, z, tail };
}
