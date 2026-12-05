/**
 * 登入鏈的封包組裝／解析：1101（UserLogin）、1103（UserRequest）。
 *
 * 欄位順序完全照 `PROTOCOL_SPEC.md` §5，兩者共用同一組「角色資料」前綴。
 * 座標欄位受壓縮開關影響：開 = half（2 bytes），關 = f32（4 bytes）。
 */

import { Reader, Writer } from '../codec.ts';
import type { Character } from '../gamedata.ts';

export interface LoginC2S {
  accountId: number;
  name: string;
  channel: number;
  f3: number;
  f4: number;
  f5: number;
  f6: number;
  pairs: Uint8Array[];
  f9: number;
}

export function parseLoginC2S(payload: Uint8Array): LoginC2S {
  const r = new Reader(payload);
  const accountId = r.i32();
  const nameLen = r.i32();
  const name = nameLen > 0 ? r.str(nameLen) : '';
  const channel = r.i32();
  const f3 = r.i32();
  const f4 = r.i32();
  const f5 = r.i32();
  const f6 = r.f32();
  const count = r.i32();
  const pairs: Uint8Array[] = [];
  for (let i = 0; i < count && r.remaining >= 4; i++) {
    const len = r.i32();
    pairs.push(r.bytes(len));
  }
  const f9 = r.remaining >= 4 ? r.i32() : 0;
  return { accountId, name, channel, f3, f4, f5, f6, pairs, f9 };
}

/** 角色資料前綴（1101 S2C 與 1103 S2C 的每一筆都一樣）。 */
export function writeCharacterPrefix(w: Writer, c: Character, handle: number, key: number): void {
  w.u32(handle);
  w.u32(key);
  const name = new TextEncoder().encode(c.name);
  w.u32(name.length + 1);          // nameLen 含結尾 0
  w.bytes(name);
  w.u8(0);
  w.u32(c.level);
  w.u32(c.exp);
  w.u32(c.klass);
  w.u32(c.look);
  w.f32(c.x);                      // 壓縮開時 Writer 自動換成 half
  w.f32(c.y);
}

/**
 * 1101 S2C：一筆角色 + 變長尾巴 + 三個 u32。
 *
 * 尾巴在原版是 `for (m < v37) { i32 len; bytes[len] }`，用來送道具／技能等
 * 附掛資料；伺服器目前留空（count = 0）。
 */
export function buildLoginS2C(c: Character, handle: number, key: number, compressed: boolean): Uint8Array {
  const w = new Writer(compressed);
  writeCharacterPrefix(w, c, handle, key);
  w.u32(0);                        // 附掛資料筆數（v37）
  w.u32(0);                        // v43
  w.u32(c.money);                  // v34
  w.u32(c.money);                  // v35
  w.u32(c.cash);                   // v36
  return w.build();
}

/** 1103 S2C：角色清單。 */
export function buildUserListS2C(chars: Character[], compressed: boolean): Uint8Array {
  const w = new Writer(compressed);
  w.u32(chars.length);
  for (const c of chars) writeCharacterPrefix(w, c, c.id, c.id);
  return w.build();
}

/** 測試用：把 1103 S2C 解回來，確認欄位順序正確。 */
export function parseUserListS2C(payload: Uint8Array, compressed: boolean) {
  const r = new Reader(payload, compressed);
  const count = r.u32();
  const out = [];
  for (let i = 0; i < count; i++) {
    const handle = r.u32();
    const key = r.u32();
    const nameLen = r.u32();
    const name = r.str(nameLen - 1);
    r.u8();                         // 結尾 0
    const level = r.u32();
    const exp = r.u32();
    const klass = r.u32();
    const look = r.u32();
    const x = r.f32();
    const y = r.f32();
    out.push({ handle, key, name, level, exp, klass, look, x, y });
  }
  return out;
}
