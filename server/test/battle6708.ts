/**
 * 6708：唯一帶「每玩家陣列」的封包，驗證 repeat 機制。
 *
 * 長度公式：102 + 48×N（N = count 欄位的值）。
 * `check_sizes` 對 sub_A3A220 / sub_A39B30 給的候選值
 * [102, 150, 158] 正好對應 N=0（102）、N=1（150）、N=1+尾段（158）。
 */
import { relay, createRoom, join } from '../src/rooms.ts';
import * as sc from '../src/schemas.ts';
import { Reader, Writer } from '../src/codec.ts';

let pass = 0, fail = 0;
function check(ok: boolean, msg: string) {
  if (ok) { pass++; console.log('  ok  ' + msg); }
  else { fail++; console.log('  FAIL ' + msg); }
}

const v = sc.pick(sc.lookup(6708)!.c2s, true)!;

console.log('== 1. 長度公式 102 + 48×N');
for (const [n, want] of [[0, 102], [1, 150], [2, 198], [9, 534]] as const) {
  const got = sc.lengthWithValues(v, { count: n });
  check(got === want, `N=${n} → ${got}（期望 ${want}）`);
}
check(sc.fixedLength(v) === undefined, '固定長度應為 undefined（變長）');

/** 依 schema 順序造一個 N 人的 payload。 */
function build(n: number): Uint8Array {
  const w = new Writer(false);
  w.u32(12345).u32(999).u8(7).u8(3).u32(1000).u32(2000);
  for (let i = 0; i < 15; i++) w.f32(i * 0.5);
  for (let i = 0; i < 5; i++) w.u32(i);
  w.u32(n);
  for (let p = 0; p < n; p++) {
    w.u32(100 + p);
    w.f32(p + 0.5); w.f32(p + 0.25); w.f32(p);
    w.f32(0.1); w.f32(0.2); w.f32(0.3);
    w.f32(1.5);
    w.u32(5); w.u32(6); w.u32(7);
    w.f32(1.5);
  }
  return w.build();
}

console.log('== 2. 建構出的 payload 長度符合公式');
for (const n of [0, 1, 2, 5]) {
  const b = build(n);
  check(b.length === 102 + 48 * n, `N=${n} payload = ${b.length}`);
}

console.log('== 3. relay 往返（解析 → 重組 → 廣播）保留所有欄位');
for (const n of [1, 2, 5]) {
  const body = build(n);
  const room = createRoom();
  let got: Uint8Array | undefined;
  join(room.id, { sid: 'B', send: (_op, p) => { got = p; } });

  const rx = sc.pick(sc.lookup(6708)!.c2s, false)!;
  const tx = sc.pick(sc.lookup(6708)!.s2c, false)!;
  relay(room, 'A', 6708, body, rx, tx);

  check(!!got && got.length === body.length, `N=${n} 輸出長度 ${got?.length}`);
  const rd = new Reader(got!, false);
  const vals: any = {};
  for (const f of tx.fields) vals[f.name] = rd.readField(f);
  for (let i = 0; i < vals.count; i++) {
    for (const f of tx.repeat!.item) vals[f.name + '_' + i] = rd.readField(f);
  }
  check(rd.remaining === 0, `N=${n} 讀完剛好用光（剩 ${rd.remaining}）`);
  check(vals.count === n, `N=${n} count 保留`);
  check(vals.worldTick === 12345, `N=${n} worldTick 保留`);
  check(vals.state === 7 && vals.prevState === 3, `N=${n} state / prevState 保留`);
  let playersOk = true;
  for (let p = 0; p < n; p++) {
    if (vals['playerId_' + p] !== 100 + p) playersOk = false;
    if (Math.abs(vals['posX_' + p] - (p + 0.5)) > 1e-6) playersOk = false;
    if (vals['anim_' + p] !== 5) playersOk = false;
  }
  check(playersOk, `N=${n} 每位玩家的 id / 座標 / anim 都正確`);
}

console.log('== 4. 舊的「固定 158」是 N=1 的特例');
{
  const body = build(1);
  check(body.length === 150, `N=1 是 150，不是 158（158 = 150 + 條件尾段 8）`);
  check(sc.lengthWithValues(v, { count: 1, f24: 0xffffffff }) === 158,
    'f24 = 0xffffffff 時才多 8 bytes（條件尾段）');
}

console.log(`\n${fail ? 'FAIL' : 'PASS'}: 6708 repeat 陣列（${pass} 項通過、${fail} 項失敗）`);
process.exit(fail ? 1 : 0);
