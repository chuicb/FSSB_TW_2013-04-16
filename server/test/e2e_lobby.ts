/**
 * **不用 `ROOM` 環境變數**的端到端測試：完全靠 1300 進房間。
 *   node --experimental-strip-types server/test/e2e_lobby.ts
 *
 * 這是「房間建立／加入」缺口的驗證。原版沒有開房 opcode，玩家是
 * 靠送 1300 宣告「我在 slot N」而進入同一個房間。本測試完全照這個
 * 流程走，不依賴任何伺服器端捷徑：
 *
 *   1. 起一個真的伺服器（**不設 ROOM**）
 *   2. 三個模擬客戶端各自握手
 *   3. A、B 都送 1300 宣告 slot 7；C 宣告 slot 9
 *   4. A 送 1027 → B 收得到（同房）
 *   5. C 不該收到 A 的 1027（不同房）
 *   6. B 送 1300 改宣告 slot 9 → 之後 B 與 C 同房、A 收不到
 */
import { spawn } from 'node:child_process';
import { connect } from 'node:net';
import assert from 'node:assert';
import { createCoder, decodeS2C, encodeC2S, keysFromHandshake, type Coder } from '../src/coder.ts';
import { peekFrameLengthRx } from '../src/framing.ts';
import { build1027, parse1027 } from '../src/ops/motion.ts';

const PORT = 10000 + Math.floor(Math.random() * 500) + 1000;

let bad = 0;
const check = (ok: boolean, what: string) => { if (!ok) { console.log('FAIL:', what); bad++; } };

/** 一個模擬客戶端：完成握手後可送／收。 */
class Client {
  coder: Coder = createCoder(0, 0);
  queue = new Uint8Array(0);
  inbox: { op: number; payload: Uint8Array }[] = [];
  sock: ReturnType<typeof connect>;
  ready: Promise<void>;

  constructor(port: number) {
    this.sock = connect(port, '127.0.0.1');
    this.ready = new Promise<void>((resolve, reject) => {
      let handshook = false;
      this.sock.on('error', reject);
      this.sock.on('connect', () => {
        // kind 10：請求金鑰
        this.sock.write(encodeC2S(this.coder, 10, new Uint8Array(0)));
      });
      this.sock.on('data', (chunk: Buffer) => {
        this.queue = cat(this.queue, new Uint8Array(chunk));
        for (;;) {
          const total = peekFrameLengthRx(this.coder, this.queue, 0);
          if (!total || this.queue.length < total) break;
          const frame = this.queue.slice(0, total);
          this.queue = this.queue.slice(total);
          const { op, payload } = decodeS2C(this.coder, frame, total - 8);
          if (op === 11) {
            // 金鑰包：重建 coder，然後送 kind 12
            const skey = le32(payload, 3) ^ 0x453ab2f9;
            const ckey = le32(payload, 7) ^ 0x177eea12;
            this.coder = createCoder(skey >>> 0, ckey >>> 0);
            this.sock.write(encodeC2S(this.coder, 12, new Uint8Array(0)));
            handshook = true;
            resolve();
            continue;
          }
          this.inbox.push({ op, payload });
        }
      });
    });
  }

  send(op: number, payload: Uint8Array) {
    this.sock.write(encodeC2S(this.coder, op, payload));
  }

  /** 等某個 opcode 的封包出現（最多 ms 毫秒）。 */
  async waitFor(op: number, ms = 3000) {
    const t0 = Date.now();
    for (;;) {
      const hit = this.inbox.find(m => m.op === op);
      if (hit) return hit;
      if (Date.now() - t0 > ms) throw new Error(`等不到 op ${op}（收到 ${this.inbox.map(m => m.op).join(',')}）`);
      await new Promise(r => setTimeout(r, 20));
    }
  }

  close() { this.sock.destroy(); }
}

function cat(a: Uint8Array, b: Uint8Array) {
  const o = new Uint8Array(a.length + b.length);
  o.set(a); o.set(b, a.length);
  return o;
}
function le32(b: Uint8Array, o: number) {
  return (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0;
}

// ---- 起伺服器（刻意**不設 ROOM**，證明房間真的由 1300 建立） --------
const srv = spawn(process.execPath, ['--experimental-strip-types', 'server/src/server.ts'], {
  env: { ...process.env, PORT: String(PORT), LOG: '1' },
  stdio: ['ignore', 'pipe', 'pipe'],
});
let srvLog = '';
srv.stdout.on('data', d => { srvLog += d.toString(); });
srv.stderr.on('data', d => { srvLog += d.toString(); });

const stop = () => { try { srv.kill('SIGKILL'); } catch { /* 已結束 */ } };
process.on('exit', stop);

/** 組一個 1300：u8 slot + u8 count + (u8,u8)×count */
function build1300(slot: number, list: Array<[number, number]>) {
  const b = new Uint8Array(2 + list.length * 2);
  b[0] = slot; b[1] = list.length;
  list.forEach(([a, c], i) => { b[2 + i * 2] = a; b[3 + i * 2] = c; });
  return b;
}

const sleep = (ms: number) => new Promise(r => setTimeout(r, ms));

try {
  const t0 = Date.now();
  while (!srvLog.includes('listening on')) {
    if (Date.now() - t0 > 8000) throw new Error(`伺服器沒起來：\n${srvLog}`);
    await sleep(50);
  }
  check(!srvLog.includes('ROOM'), '伺服器沒有用 ROOM 環境變數');

  const A = new Client(PORT);
  const B = new Client(PORT);
  const C = new Client(PORT);
  await A.ready; await B.ready; await C.ready;
  // kind 12 之後伺服器才把 coder 換成新金鑰；太早送 C2S 會被解成垃圾。
  await sleep(400);

  // ---- A、B 宣告 slot 7；C 宣告 slot 9 ----
  A.send(1300, build1300(7, [[1, 1]]));
  B.send(1300, build1300(7, [[1, 1], [2, 2]]));
  C.send(1300, build1300(9, [[3, 3]]));
  await sleep(300);

  check(/\[1300\] \w+ slot=7 宣告 1 筆 → 房間 7（新建立）/.test(srvLog), 'A 建立了房間 7');
  check(/\[1300\] \w+ slot=7 宣告 2 筆 → 房間 7，實際成員 2 人/.test(srvLog), 'B 加入了房間 7');
  check(/\[1300\] \w+ slot=9 宣告 1 筆 → 房間 9（新建立）/.test(srvLog), 'C 建立了房間 9');

  // 伺服器會把 1300 廣播給同房的人
  const syncB = await B.waitFor(1300);
  check(syncB.payload.length >= 2, `B 收到 1300 同步（${syncB.payload.length} bytes）`);
  check(syncB.payload[0] === 7, `B 收到的 slot 是 7（實得 ${syncB.payload[0]}）`);
  check(syncB.payload[1] === 2, `B 收到的成員數是 2（伺服器算的，實得 ${syncB.payload[1]}）`);

  // ---- 同房：A 送 1027，B 應該收到 ----
  A.send(1027, build1027({ a: 11, b: 22, c: 33, x: 7.5, y: -3.25, z: 0 }, false));
  const got = await B.waitFor(1027);
  check(got.payload.length === 19, `B 收到 19 bytes 的 1027（實得 ${got.payload.length}）`);
  const v = parse1027(got.payload, false);
  check(v.a === 11 && v.x === 7.5, 'B 收到的內容正確');

  // ---- 不同房：C 不該收到 ----
  await sleep(300);
  check(C.inbox.filter(m => m.op === 1027).length === 0, 'C（房間 9）不應收到房間 7 的 1027');

  // ---- B 改宣告 slot 9 → 換房 ----
  B.send(1300, build1300(9, [[3, 3]]));
  await sleep(300);

  A.send(1027, build1027({ a: 44, b: 55, c: 66, x: 1.25, y: 2.5, z: 0 }, false));
  await sleep(400);
  check(A.inbox.filter(m => m.op === 1027).length === 0, 'A 沒收到自己的 1027');
  check(B.inbox.filter(m => m.op === 1027 && m.payload[0] === 44).length === 0,
    'B 已離開房間 7，不該收到 A 新的 1027');

  // C 現在與 B 同房：C 送 1027，B 應該收到
  //
  // 注意：不能用 waitFor(1027)，因為 B 的 inbox 裡還有**先前**那包
  // （A 在房間 7 送的 1027，a=11）。必須等到 a=77 那一包才算數。
  C.send(1027, build1027({ a: 77, b: 88, c: 99, x: 0.5, y: 0.25, z: 0 }, false));
  const deadline = Date.now() + 3000;
  let hit: { op: number; payload: Uint8Array } | undefined;
  while (Date.now() < deadline) {
    hit = B.inbox.find(m => m.op === 1027 && parse1027(m.payload, false).a === 77);
    if (hit) break;
    await sleep(20);
  }
  check(!!hit && parse1027(hit.payload, false).a === 77, 'B 收到 C 的 1027（兩人在房間 9）');
  check(!!hit && parse1027(hit.payload, false).x === 0.5, '座標也正確');

  A.close(); B.close(); C.close();
} catch (e) {
  console.log('FAIL:', (e as Error).message);
  bad++;
} finally {
  stop();
}

console.log(bad === 0
  ? 'PASS: 1300 真的能建立／加入房間（三個玩家、兩個房間、含換房）'
  : `${bad} 項失敗`);
assert.equal(bad, 0);
