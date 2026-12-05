/**
 * 房間與廣播層測試。
 *   node --experimental-strip-types server/test/rooms.ts
 *
 * 重點：`relay()` 必須把「練習版 3 座標的 1027」升級成「對戰版 4 座標」，
 * 否則房間裡其他客戶端會少讀一個座標而整包錯位。這是原版
 * `00A572F0` → `sub_A57890` 那套「解析後重建」流程存在的理由。
 */
import assert from 'node:assert';
import { broadcast, createRoom, getRoom, join, leave, relay, relayAuto, roomOf } from '../src/rooms.ts';
import { lookup, pick } from '../src/schemas.ts';
import { Reader } from '../src/codec.ts';
import { build1027, parse1027 } from '../src/ops/motion.ts';
import { settings } from '../src/settings.ts';
import { readFileSync } from 'node:fs';

let bad = 0;
const check = (ok: boolean, what: string) => { if (!ok) { console.log('FAIL:', what); bad++; } };

// ---- 假的收件者：記錄收到的 (op, payload) -----------------------------
interface Got { op: number; payload: Uint8Array }
function fakeMember(sid: string, box: Got[]) {
  return { sid, send: (op: number, payload: Uint8Array) => box.push({ op, payload }) };
}

// ---- 1. 房間的基本操作 ------------------------------------------------
{
  const room = createRoom();
  const a: Got[] = [], b: Got[] = [];
  join(room.id, fakeMember('A', a));
  join(room.id, fakeMember('B', b));
  check(room.members.size === 2, `房間人數 ${room.members.size}`);
  check(roomOf('A')?.id === room.id, 'roomOf(A)');
  check(getRoom(room.id)?.id === room.id, 'getRoom');

  // 廣播不應回送給自己
  const n = broadcast(room, 'A', 1028, new Uint8Array([1, 2, 3]));
  check(n === 1, `廣播只送 1 人（實得 ${n}）`);
  check(a.length === 0, 'A 不應收到自己的廣播');
  check(b.length === 1 && b[0].op === 1028, 'B 收到 1028');

  leave('A');
  check(roomOf('A') === undefined, '離開後 roomOf 為 undefined');
  check(room.members.size === 1, '離開後人數 1');
  leave('B');
  check(getRoom(room.id) === undefined, '空房間應被回收');
}

// ---- 2. 1027：練習版 3 座標 → 對戰版 4 座標 -----------------------------
{
  const room = createRoom();
  const got: Got[] = [];
  join(room.id, fakeMember('TX', got));

  const c2s3 = build1027({ a: 1, b: 2, c: 3, x: 8, y: -2, z: 0 }, false);
  check(c2s3.length === 15, `練習版 1027 應 15 bytes（實得 ${c2s3.length}）`);

  const rx = pick(lookup(1027)!.c2s, false)!;   // 客戶端送 3 座標
  const tx = pick(lookup(1027)!.s2c, false)!;   // 伺服器送 4 座標
  const { payload, sent } = relay(room, 'RX', 1027, c2s3, rx, tx);

  check(sent === 1, `1027 廣播 1 人（實得 ${sent}）`);
  check(payload.length === 19, `升級後應 19 bytes（實得 ${payload.length}）`);
  const back = parse1027(payload, false);
  check(back.a === 1 && back.b === 2 && back.c === 3, '1027 狀態 bytes 保留');
  check(back.x === 8 && back.y === -2, '1027 座標保留');
  check(back.w === 0, `1027 補上的第 4 座標應為 0（實得 ${back.w}）`);
  check(got.length === 1 && got[0].payload.length === 19, '收件者拿到 19 bytes');
}

// ---- 3. 1027 壓縮開時也一樣要升級（9 → 11）----------------------------
{
  const room = createRoom();
  const got: Got[] = [];
  join(room.id, fakeMember('TX', got));

  const c2s3 = build1027({ a: 9, b: 8, c: 7, x: 4, y: 5, z: 0 }, true);
  check(c2s3.length === 9, `練習版 1027 壓縮開應 9 bytes（實得 ${c2s3.length}）`);

  const rx = pick(lookup(1027)!.c2s, true)!;
  const tx = pick(lookup(1027)!.s2c, true)!;
  const { payload } = relay(room, 'RX', 1027, c2s3, rx, tx);
  check(payload.length === 11, `壓縮開升級後應 11 bytes（實得 ${payload.length}）`);
  const back = parse1027(payload, true);
  check(back.a === 9 && back.x === 4 && back.w === 0, '1027 壓縮開升級後內容正確');
}

// ---- 4. 同欄位數的 op 只是原值重組（不應變動語意）---------------------
{
  const room = createRoom();
  join(room.id, fakeMember('TX', []));
  const op = 1028;
  const rx = pick(lookup(op)!.c2s, false)!;
  const tx = pick(lookup(op)!.s2c, false)!;
  const body = new Uint8Array(11);
  body[0] = 4; body[1] = 5; body[2] = 6;
  new DataView(body.buffer).setFloat32(3, 1.5, true);
  new DataView(body.buffer).setFloat32(7, -2.25, true);
  const { payload } = relay(room, 'RX', op, body, rx, tx);
  const r = new Reader(payload, false);
  check(r.u8() === 4 && r.u8() === 5 && r.u8() === 6, '1028 狀態 bytes');
  check(r.rawF32() === 1.5 && r.rawF32() === -2.25, '1028 座標');
  check(payload.length === 11, `1028 長度不變（實得 ${payload.length}）`);
}

// ---- 5. 派發表：哪些 opcode 該轉發、哪些該丟棄 -------------------------
{
  const py = JSON.parse(
    readFileSync(new URL('../../tools/relay_ops.json', import.meta.url), 'utf8'));
  const d = await import('../src/handlers.ts');

  // 1029/1030 原版 00A4BE60 沒有 case，但客戶端確實會送出（見下方 5c）
  // → 伺服器**必須**有 handler，否則封包被靜默丟棄。
  check(d.dispatch.has(1029), '1029 客戶端會送，必須有 handler');
  check(d.dispatch.has(1030), '1030 客戶端會送，必須有 handler');
  check(!py.relay.includes(1029) && !py.drop.includes(1029), '1029 不在派發表裡');

  // 1035 是轉發的一員（與 1032 同型），先前漏掉
  check(py.relay.includes(1035), '1035 應在轉發清單');
  check(d.dispatch.has(1035), '1035 應註冊 handler');

  // 有 handler 但不轉發的那批也要有 handler，不能落到「未實作」
  for (const op of py.drop) {
    check(d.dispatch.has(op), `不轉發的 ${op} 仍應有 handler`);
  }

  // 轉發清單裡的每個 op（除了 1101–1103 的特製實作）都應有 handler
  for (const op of py.relay) {
    check(d.dispatch.has(op), `轉發的 ${op} 應有 handler`);
  }

  check(py.relay.length + py.drop.length === 72, `派發表應 72 項（實得 ${py.relay.length + py.drop.length}）`);

  const sc0 = await import('../src/schemas.ts');

  // 轉發時會換號的 request/responder 配對
  const remap = py.remap as Record<string, number>;
  const expectRemap: Record<string, number> = {
    1230: 1231, 1240: 1241, 1304: 1305, 6628: 6629, 6660: 6661,
  };
  for (const [k, v] of Object.entries(expectRemap)) {
    check(remap[k] === v, `remap ${k} 應為 ${v}（實得 ${remap[k]}）`);
    // 兩邊欄位型別必須相同，否則「只換 opcode」不成立
    const a = sc0.lookup(Number(k)), b2 = sc0.lookup(v);
    if (a && b2) {
      const ca = sc0.lengthSetsOf(a, 'c2s'), cb = sc0.lengthSetsOf(b2, 'c2s');
      check(
        ca && cb && [...ca].sort().join() === [...cb].sort().join(),
        `${k}→${v} 的 C2S 長度集合應相同`,
      );
    }
  }
  check(Object.keys(remap).length === 5, `remap 應 5 組（實得 ${Object.keys(remap).length}）`);

  // 110 個 opcode 的完整分類必須對得上（長期懸而未決的覆蓋率問題）
  {
    const un = JSON.parse(
      readFileSync(new URL('../../tools/unrouted_ops.json', import.meta.url), 'utf8'));
    const total = py.relay.length + py.drop.length
      + un.remap_targets.length
      + un.s2c_only_in_client_dispatch.length
      + un.no_case_anywhere.length;
    check(total === 110, `110 個 opcode 分類總和應為 110（實得 ${total}）`);

    // 「不在伺服器派發表」不等於「不該處理」。
    //
    // 判準要改成兩步：
    //   1. 客戶端**會不會送**（tools/c2s_map.json，由 sub_A1A8D0 的
    //      呼叫點掃出）——會送就必須有 handler，否則靜默丟棄。
    //   2. 客戶端**不會送**、且只在客戶端 S2C 表裡出現的（5011/5013/6500），
    //      伺服器不該主動處理 → 不該有 handler。
    const cm = JSON.parse(
      readFileSync(new URL('../../tools/c2s_map.json', import.meta.url), 'utf8'));
    const clientSends = new Set(
      Object.keys(cm).filter((k) => cm[k].to_server).map(Number));
    const gap = JSON.parse(
      readFileSync(new URL('../../tools/gap_ops.json', import.meta.url), 'utf8'));

    // (1) 會送但原版沒 case 的，每一個都必須有 handler
    for (const k of Object.keys(gap.gap)) {
      const op = Number(k);
      check(d.dispatch.has(op), `${op}（缺口 op）必須有 handler`);
    }

    // (2) 只在客戶端 S2C、客戶端不會送的 opcode，伺服器不該有 handler
    const notSent = (un.remap_targets as number[])
      .concat(un.s2c_only_in_client_dispatch)
      .filter((o) => !clientSends.has(o));
    const wrongly = notSent.filter((o) => d.dispatch.has(o));
    check(wrongly.length === 0, `客戶端不送卻有 handler：${wrongly.join(',')}`);

    // 1029/1030 是最早被誤實作的一組，特別確認
    check(un.no_case_anywhere.includes(1029), '1029 應歸類為「伺服器派發表無 case」');
    check(un.no_case_anywhere.includes(1030), '1030 應歸類為「伺服器派發表無 case」');
    check(un.s2c_only_in_client_dispatch.includes(6500), '6500 應歸類為「只在客戶端 S2C」');
  }

  // 每個有 handler 的 opcode 都應該有 schema，否則 relayAuto() 只能 skip
  const noSchema = py.relay.filter((o: number) => !sc0.lookup(o) && ![1101, 1102, 1103].includes(o));
  check(noSchema.length === 0, `轉發 op 缺 schema：${noSchema.join(',')}`);
}

// ---- 5b. relayAuto 的模式判斷 ----------------------------------------
{
  const room = createRoom();
  const got: Got[] = [];
  join(room.id, fakeMember('TX', got));
  const sc = await import('../src/schemas.ts');

  // 1028：C2S 與 S2C 都有 7/11 兩種，必須重組（座標 i16→u16 也不同）
  {
    const sh = sc.lookup(1028)!;
    const r = relayAuto(room, 'RX', 1028,
      build1028ForTest(), sc.pick(sh.c2s, false), sc.pick(sh.s2c, false),
      { c2s: sc.lengthSetsOf(sh, 'c2s'), s2c: sc.lengthSetsOf(sh, 's2c') });
    check(r.mode === 'relay', `1028 應重組（實得 ${r.mode}）`);
  }

  // 1032：兩邊都只有 2 bytes、無條件分支 → 可原樣轉發
  {
    const sh = sc.lookup(1032)!;
    const body = new Uint8Array([3, 4]);
    const r = relayAuto(room, 'RX', 1032, body,
      sc.pick(sh.c2s, false), sc.pick(sh.s2c, false),
      { c2s: sc.lengthSetsOf(sh, 'c2s'), s2c: sc.lengthSetsOf(sh, 's2c') });
    check(r.mode === 'pass', `1032 應原樣轉發（實得 ${r.mode}）`);
    const last = got[got.length - 1];
    check(last.op === 1032 && last.payload.length === 2, '1032 收件者拿到原樣 2 bytes');
    check(last.payload[0] === 3 && last.payload[1] === 4, '1032 內容未被改動');
  }

  // 6633：有條件式尾欄位，一定要重組（不能靠長度猜）
  {
    const sh = sc.lookup(6633)!;
    const body = new Uint8Array([1, 9, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 7, 8]);
    const r = relayAuto(room, 'RX', 6633, body,
      sc.pick(sh.c2s, false), sc.pick(sh.s2c, false),
      { c2s: sc.lengthSetsOf(sh, 'c2s'), s2c: sc.lengthSetsOf(sh, 's2c') });
    check(r.mode === 'relay', `6633 應重組（實得 ${r.mode}）`);
    const last = got[got.length - 1];
    check(last.payload.length === 19, `6633 重組後應 19 bytes（實得 ${last.payload.length}）`);
    check(last.payload[0] === 1, '6633 kind 保留');
    // 19 bytes = kind(1) + slot(1) + GUID(15) + f1(1) + f2(1)
    check(last.payload[2] === 1 && last.payload[16] === 15, '6633 15 bytes GUID 原樣搬移');
    check(last.payload[17] === 7 && last.payload[18] === 8, '6633 尾欄位 f1/f2 保留');
  }

  // 沒有欄位表 → skip，不可亂轉發
  {
    const sh = sc.lookup(1300);   // 目前沒有 schema
    if (!sh) {
      const r = relayAuto(room, 'RX', 1300, new Uint8Array(4), undefined, undefined);
      check(r.mode === 'skip' && r.sent === 0, `無 schema 應 skip（實得 ${r.mode}）`);
    }
  }
  leave('TX');
}

// ---- 6. 沒有房間時 relay 不應被呼叫（handlers 端負責判斷）-------------
{
  check(roomOf('不存在的sid') === undefined, '未加入房間回 undefined');
}

// ---- 7. 一個成員離開後就不再收到廣播 ----------------------------------
{
  const room = createRoom();
  const a: Got[] = [], b: Got[] = [];
  join(room.id, fakeMember('A', a));
  join(room.id, fakeMember('B', b));
  leave('B');
  const n = broadcast(room, 'A', 1032, new Uint8Array([1, 2]));
  check(n === 0, `B 離開後應 0 人（實得 ${n}）`);
  check(b.length === 0, 'B 不應再收到');
  leave('A');
}

/** 11 bytes 的 1028（未壓縮）：3 個 u8 + 2 個 f32。 */
function build1028ForTest(): Uint8Array {
  const b = new Uint8Array(11);
  b[0] = 7; b[1] = 8; b[2] = 9;
  new DataView(b.buffer).setFloat32(3, 3.5, true);
  new DataView(b.buffer).setFloat32(7, -1.5, true);
  return b;
}

console.log(bad === 0
  ? 'PASS: 房間廣播、1027 格式升級與 relayAuto 模式判斷都正確'
  : `${bad} 項失敗`);
assert.equal(bad, 0);
