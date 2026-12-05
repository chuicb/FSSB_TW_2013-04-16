/**
 * 房間廣播的端到端測試（真 TCP）。
 *   node --experimental-strip-types server/test/e2e_room.ts
 *
 * 流程：
 *   1. 起一個真的伺服器（子行程，`ROOM=1` 讓所有連線自動同房）
 *   2. 兩個模擬客戶端各自完成握手
 *   3. A 送一包「練習版 3 座標」的 1027（15 bytes）
 *   4. B 應該收到 19 bytes 的 1027（4 座標），且座標與 A 送的一致
 *
 * 這同時驗證了：
 *   - 房間成員表在握手完成後建立
 *   - 廣播走「解析 → 重組 → 逐人編碼」，不是原樣轉發
 *   - 每個收件者用自己的 coder 狀態編碼（seqR 各自推進）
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

// ---- 起伺服器 ---------------------------------------------------------
const srv = spawn(process.execPath, ['--experimental-strip-types', 'server/src/server.ts'], {
  env: { ...process.env, PORT: String(PORT), ROOM: '1', LOG: '1' },
  stdio: ['ignore', 'pipe', 'pipe'],
});
let srvLog = '';
srv.stdout.on('data', d => { srvLog += d.toString(); });
srv.stderr.on('data', d => { srvLog += d.toString(); });

const stop = () => { try { srv.kill('SIGKILL'); } catch { /* 已結束 */ } };
process.on('exit', stop);

try {
  // 等伺服器 listen
  const t0 = Date.now();
  while (!srvLog.includes('listening on')) {
    if (Date.now() - t0 > 8000) throw new Error(`伺服器沒起來：\n${srvLog}`);
    await new Promise(r => setTimeout(r, 50));
  }

  const A = new Client(PORT);
  const B = new Client(PORT);
  await A.ready; await B.ready;
  await new Promise(r => setTimeout(r, 150));   // 讓伺服器把兩人加進房間

  // A 送練習版 1027（3 座標，15 bytes）
  const body = build1027({ a: 11, b: 22, c: 33, x: 7.5, y: -3.25, z: 0 }, false);
  check(body.length === 15, `送出 15 bytes（實得 ${body.length}）`);
  A.send(1027, body);

  // B 應該收到 19 bytes 的版本
  const got = await B.waitFor(1027);
  check(got.payload.length === 19, `B 收到 ${got.payload.length} bytes（期望 19）`);
  const v = parse1027(got.payload, false);
  check(v.a === 11 && v.b === 22 && v.c === 33, `B 收到狀態 ${v.a},${v.b},${v.c}`);
  check(v.x === 7.5 && v.y === -3.25, `B 收到座標 ${v.x},${v.y}`);
  check(v.w === 0, `B 收到的第 4 座標應補 0（實得 ${v.w}）`);

  // A 自己不應該收到回音
  check(A.inbox.filter(m => m.op === 1027).length === 0, 'A 不應收到自己的 1027');

  // 反向再測一次，確認兩邊 coder 都正常（序號各自推進）
  const body2 = build1027({ a: 44, b: 55, c: 66, x: 1.25, y: 2.5, z: 0 }, false);
  B.send(1027, body2);
  const got2 = await A.waitFor(1027);
  check(got2.payload.length === 19, `A 收到 ${got2.payload.length} bytes（期望 19）`);
  const v2 = parse1027(got2.payload, false);
  check(v2.a === 44 && v2.x === 1.25, 'A 收到的內容正確');

  // 再送一個不同 op（1028，2 座標）確認多 op 共用同一房間
  const m28 = build1028ForTest();
  A.send(1028, m28);
  const got28 = await B.waitFor(1028);
  check(got28.payload.length === 11, `1028 收到 ${got28.payload.length} bytes（期望 11）`);

  // request / responder 換號：A 送 1304，B 應收到 **1305**（不是 1304）
  A.send(1304, new Uint8Array([5, 6]));
  const got05 = await B.waitFor(1305);
  check(got05.payload.length === 2, `1305 收到 ${got05.payload.length} bytes（期望 2）`);
  check(got05.payload[0] === 5 && got05.payload[1] === 6, '1305 內容保留');
  check(B.inbox.filter(m => m.op === 1304).length === 0, 'B 不應收到 1304（已被換號）');

  // 1230 → 1231（1 byte payload）
  A.send(1230, new Uint8Array([9]));
  const got31 = await B.waitFor(1231);
  check(got31.payload.length === 1 && got31.payload[0] === 9, '1230→1231 內容保留');

  A.close(); B.close();
} catch (e) {
  console.log('FAIL:', (e as Error).message);
  bad++;
} finally {
  stop();
}

function build1028ForTest(): Uint8Array {
  const b = new Uint8Array(11);
  b[0] = 7; b[1] = 8; b[2] = 9;
  new DataView(b.buffer).setFloat32(3, 3.5, true);
  new DataView(b.buffer).setFloat32(7, -1.5, true);
  return b;
}

console.log(bad === 0
  ? 'PASS: 兩人房間的 1027 升級、1028 轉發、1304→1305 / 1230→1231 換號都正確'
  : `${bad} 項失敗`);
assert.equal(bad, 0);
