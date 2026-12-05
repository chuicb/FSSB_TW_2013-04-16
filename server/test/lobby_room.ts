/**
 * 驗證 1300 真的能「建立房間 / 加入房間」。
 *
 * 原版沒有開房 opcode：客戶端送 1300 宣告自己在 slot N，
 * 同一個 N 的玩家就在同一個房間裡。這支測試就是驗這件事。
 */
import { dispatch, Writer } from '../src/handlers.ts';
import { getRoom, memberCount, roomOf, slotOf } from '../src/rooms.ts';
import { createCoder } from '../src/coder.ts';

let pass = 0, fail = 0;
function check(ok: boolean, msg: string) {
  if (ok) { pass++; console.log('  ok  ' + msg); }
  else { fail++; console.log('  FAIL ' + msg); }
}

const sent: { sid: string; op: number; payload: Uint8Array }[] = [];

/** 造一個假的連線（含真的 Coder，才能走 encodeS2C）。 */
function conn(sid: string) {
  const coder = createCoder(0x55667788, 0xaabbccdd);
  return {
    sid,
    coder,
    sock: {
      write: (b: Uint8Array) => { void b; },
      end: () => {},
    },
  };
}

function send1300(c: ReturnType<typeof conn>, slot: number, list: Array<[number, number]>) {
  const w = new Writer(false);
  w.u8(slot);
  w.u8(list.length);
  for (const [a, b] of list) { w.u8(a); w.u8(b); }
  dispatch.get(1300)!({
    conn: c, op: 1300, payload: w.build(), reply() {},
  } as any);
}

console.log('== 1. 第一個玩家送出 1300 → 建立房間');
{
  const a = conn('p1');
  send1300(a, 3, [[1, 2]]);
  check(slotOf('p1') === 3, 'p1 的 slot 是 3');
  check(!!getRoom(3), '房間 3 已建立');
  check(memberCount(getRoom(3)!) === 1, '房間 3 有 1 人');
}

console.log('== 2. 第二個玩家宣告同一個 slot → 加入同一個房間');
{
  const b = conn('p2');
  send1300(b, 3, [[1, 2], [3, 4]]);
  check(slotOf('p2') === 3, 'p2 的 slot 也是 3');
  check(memberCount(getRoom(3)!) === 2, '房間 3 變成 2 人');
  check(roomOf('p1')?.id === roomOf('p2')?.id, 'p1 與 p2 在同一個房間');
}

console.log('== 3. 換 slot → 會離開舊房間');
{
  const c = conn('p3');
  send1300(c, 3, []);
  check(memberCount(getRoom(3)!) === 3, '房間 3 有 3 人');
  send1300(c, 7, []);
  check(memberCount(getRoom(3)!) === 2, 'p3 離開後房間 3 剩 2 人');
  check(memberCount(getRoom(7)!) === 1, '房間 7 有 1 人');
  check(slotOf('p3') === 7, 'p3 的 slot 變成 7');
}

console.log('== 4. 不同 slot 不會互相干擾');
{
  check(roomOf('p1')?.id === 3 && roomOf('p2')?.id === 3, 'p1/p2 仍在房間 3');
  check(roomOf('p3')?.id === 7, 'p3 在房間 7');
}

console.log('== 5. 伺服器用真實成員數覆寫 count（不信客戶端宣告的值）');
{
  const d = conn('p4');
  // 宣告 99 筆，但實際只給 1 筆 → 伺服器應該以真實狀況為準
  const w = new Writer(false);
  w.u8(3); w.u8(99); w.u8(0); w.u8(0);
  let captured: Uint8Array | undefined;
  const origWrite = d.sock.write;
  (d.sock as any).write = (b: Uint8Array) => { captured = b; };
  dispatch.get(1300)!({ conn: d, op: 1300, payload: w.build(), reply() {} } as any);
  (d.sock as any).write = origWrite;
  check(!!captured, '有送出回應');
  // 回應是加密過的外框，這裡只確認有東西出去且不是空
  check((captured?.length ?? 0) > 9, '回應封包長度合理');
  check(memberCount(getRoom(3)!) === 3, '房間 3 現在 3 人（p1 p2 p4）');
}

console.log('== 6. 1301 把房間標成「對戰中」');
{
  const a = conn('p1');
  const before = getRoom(3)!.state;
  dispatch.get(1301)!({
    conn: a, op: 1301, payload: new Uint8Array([1]), reply() {},
  } as any);
  check(before === 0 && getRoom(3)!.state === 1, '房間狀態 0 → 1');
}

console.log('== 7. 空封包 / 短封包不會爆');
{
  let threw = false;
  try {
    dispatch.get(1300)!({ conn: conn('p9'), op: 1300, payload: new Uint8Array(0), reply() {} } as any);
  } catch { threw = true; }
  check(!threw, '1300 空封包不丟例外');
  threw = false;
  try {
    dispatch.get(1301)!({ conn: conn('p9'), op: 1301, payload: new Uint8Array(0), reply() {} } as any);
  } catch { threw = true; }
  check(!threw, '1301 空封包不丟例外');
}

console.log(`\n${fail ? 'FAIL' : 'PASS'}: 1300 房間建立／加入（${pass} 項通過、${fail} 項失敗）`);
process.exit(fail ? 1 : 0);
