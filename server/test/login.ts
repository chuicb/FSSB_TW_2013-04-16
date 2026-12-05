/**
 * 登入鏈往返測試（1101 / 1103）。
 *   node --experimental-strip-types server/test/login.ts
 */
import { getAccount } from '../src/gamedata.ts';
import { buildLoginS2C, buildUserListS2C, parseLoginC2S, parseUserListS2C } from '../src/ops/login.ts';
import { Writer } from '../src/codec.ts';

let bad = 0;
const check = (ok: boolean, what: string) => { if (!ok) { console.log('FAIL:', what); bad++; } };

const acc = getAccount(1)!;
check(acc.characters.length === 2, '預設帳號應有 2 個角色');

// --- 1103：角色清單（兩種壓縮模式） ------------------------------------
for (const compressed of [false, true]) {
  const body = buildUserListS2C(acc.characters, compressed);
  const back = parseUserListS2C(body, compressed);
  check(back.length === acc.characters.length, `1103 角色數（compressed=${compressed}）`);
  check(back[0].name === acc.characters[0].name,
        `1103 名字 ${JSON.stringify(back[0].name)} ≠ ${JSON.stringify(acc.characters[0].name)}`);
  check(back[1].level === acc.characters[1].level, '1103 等級');
  if (!compressed) {
    check(back[0].x === acc.characters[0].x && back[0].y === acc.characters[0].y, '1103 座標 f32 精確');
  }
  // 壓縮模式每筆角色少 4 bytes（2 個座標各由 4 → 2）
  const full = buildUserListS2C(acc.characters, false).length;
  const diff = full - body.length;
  check(diff === (compressed ? acc.characters.length * 4 : 0),
        `1103 壓縮節省 ${diff} bytes（期望 ${compressed ? acc.characters.length * 4 : 0}）`);
}

// --- 1101 S2C 長度檢查 --------------------------------------------------
const loginBody = buildLoginS2C(acc.characters[0], 1, 2, false);
// 7 個 u32 + 名字 + 2 個座標 + 尾巴（2 個 u32 + 3 個 f32，其中座標型別隨壓縮變動）
const nameBytes = new TextEncoder().encode(acc.characters[0].name).length;
const expectLen = 7 * 4 + nameBytes + 1 + 2 * 4 + 5 * 4;
check(loginBody.length === expectLen, `1101 S2C 長度 ${loginBody.length}（期望 ${expectLen}）`);

// --- 1101 C2S：照原版格式組一包再解析 ---------------------------------
const name = new TextEncoder().encode('tester');
const w = new Writer()
  .i32(1).i32(name.length).bytes(name).i32(0).i32(0).i32(0).i32(0).f32(1.0)
  .i32(1).i32(3).bytes(new Uint8Array([1, 2, 3]))
  .i32(0);
const parsed = parseLoginC2S(w.build());
check(parsed.accountId === 1, '1101 accountId');
check(parsed.name === 'tester', `1101 name=${parsed.name}`);
check(parsed.pairs.length === 1 && parsed.pairs[0].length === 3, '1101 pairs');
check(parsed.f9 === 0, '1101 尾欄位');

console.log(bad === 0 ? 'PASS: 1101 / 1103 登入鏈往返正確' : `${bad} 項失敗`);
