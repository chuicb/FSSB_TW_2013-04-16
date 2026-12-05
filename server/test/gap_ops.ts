/**
 * 驗證「協定缺口」的 7 個 opcode。
 *
 * 這 7 個是客戶端會送、但原版伺服器派發表沒有的 opcode。重點驗三件事：
 *   1. 每一個都有 handler（不會被靜默丟棄）
 *   2. 欄位長度與組語一致
 *   3. 在房間裡會真的轉發給其他人
 */
import { dispatch, schema, Writer } from '../src/handlers.ts';
import { fixedLength, lengthSetsOf, lookup, pick } from '../src/schemas.ts';
import { settings } from '../src/settings.ts';
import { createRoom, join } from '../src/rooms.ts';

let pass = 0, fail = 0;
function check(ok: boolean, msg: string) {
  if (ok) { pass++; console.log('  ok  ' + msg); }
  else { fail++; console.log('  FAIL ' + msg); }
}

const GAP = [1029, 1030, 1036, 1037, 6623, 6662, 6708];

console.log('== 1. 每個缺口 op 都有 handler');
for (const op of GAP) {
  check(dispatch.has(op), `${op} 有註冊 handler`);
}

console.log('== 2. 欄位長度（組語確認過的值）');
const expect: Record<number, number | undefined> = {
  1029: 24,   // u32×3 + f32×3，不走壓縮
  1030: 32,   // u32×8
  1036: 28,   // u32 id + 3×f32 玩家座標 + 3×f32 球座標（組語確認）
  1037: 0,    // 空封包
  6623: 8,    // u32 + u32（兩個 dword！）
  6662: 0,    // 空封包
  6708: undefined,  // 102 + 48×N（N=人數）；158 只是 N=1 加尾段的特例
};
for (const op of GAP) {
  const s = lookup(op);
  check(!!s, `${op} 有 schema`);
  if (!s) continue;
  const v = pick(s.c2s, settings.compressBattle);
  const got = v ? fixedLength(v) : undefined;
  check(got === expect[op], `${op} C2S 長度 = ${got}（期望 ${expect[op]}）`);
}

console.log('== 3. 1029/1030 不套用 half-float 壓縮');
for (const op of [1029, 1030]) {
  const s = lookup(op)!;
  const a = fixedLength(pick(s.c2s, true)!)!;
  const b = fixedLength(pick(s.c2s, false)!)!;
  check(a === b, `${op} 壓縮開/關長度相同（${a}）`);
}

console.log('== 4. 不在房間時不丟例外、也不會亂送');
{
  let called = 0;
  const ctx: any = {
    conn: { sid: 'ghost', coder: null, sock: { write() { called++; }, end() {} } },
    op: 6623,
    payload: new Uint8Array(8),
    reply() { called++; },
  };
  let threw = false;
  try { dispatch.get(6623)!(ctx); } catch { threw = true; }
  check(!threw, '6623 在無房間時不丟例外');
  check(called === 0, '6623 在無房間時沒有亂送');
}

console.log('== 5. 在房間裡會轉發給其他人（而且不會回給自己）');
{
  const got: { op: number; sid: string }[] = [];
  const room = createRoom();
  const mkMember = (sid: string) => ({
    sid,
    send: (op: number, _p: Uint8Array) => got.push({ op, sid }),
  });
  join(room.id, mkMember('a'));
  join(room.id, mkMember('b'));

  // 6623 是固定 8 bytes：u32 index + u32 mode
  const payload = new Uint8Array(8);
  new DataView(payload.buffer).setUint32(0, 7, true);

  let selfSent = 0;
  const ctx: any = {
    conn: { sid: 'a', coder: null, sock: { write() { selfSent++; }, end() {} } },
    op: 6623,
    payload,
    reply() { selfSent++; },
  };
  dispatch.get(6623)!(ctx);

  check(got.length === 1, `6623 只轉發給 1 個人（實際 ${got.length}）`);
  check(got[0]?.sid === 'b', `收件者是 b（實際 ${got[0]?.sid}）`);
  check(got[0]?.op === 6623, `轉發的 opcode 是 6623（實際 ${got[0]?.op}）`);
  check(selfSent === 0, '沒有回送回自己');
}

console.log('== 6. 空封包（1037 / 6662）在房間裡也能正常轉發');
for (const op of [1037, 6662]) {
  const got: number[] = [];
  const room = createRoom();
  join(room.id, { sid: 'x', send: (o) => got.push(o) });
  join(room.id, { sid: 'y', send: (o) => got.push(o) });
  dispatch.get(op)!({
    conn: { sid: 'x', coder: null, sock: { write() {}, end() {} } },
    op, payload: new Uint8Array(0), reply() {},
  } as any);
  check(got.length === 1 && got[0] === op, `${op} 空封包轉發 1 次`);
}

console.log(`\n${fail ? 'FAIL' : 'PASS'}: 缺口 opcode（${pass} 項通過、${fail} 項失敗）`);
process.exit(fail ? 1 : 0);
