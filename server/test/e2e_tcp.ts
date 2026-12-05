/**
 * 真連線測試：起一個 TCP 伺服器，用「客戶端模型」連上去跑完握手與收發。
 *
 *   node --experimental-strip-types server/test/e2e_tcp.ts
 *
 * 不使用 Bun 專屬 API 的部分用 node:net 實作，因此本檔在 Node 也能跑。
 */
import { createServer, connect } from 'node:net';
import { createCoder, decodeC2S, decodeS2C, encodeC2S, encodeS2C, keysFromHandshake, MsgKind } from '../src/coder.ts';
import { peekFrameLength } from '../src/framing.ts';

const PORT = 20001;

// ---- 伺服器 -----------------------------------------------------------
const sessions = new Map<import('node:net').Socket, { coder: ReturnType<typeof createCoder>; queue: Uint8Array; phase: string }>();

const server = createServer((sock) => {
  const st = { coder: createCoder(0, 0), queue: new Uint8Array(0), phase: 'key' };
  sessions.set(sock, st);
  sock.on('data', (chunk) => {
    const cat = new Uint8Array(st.queue.length + chunk.length);
    cat.set(st.queue); cat.set(new Uint8Array(chunk), st.queue.length);
    st.queue = cat;
    for (;;) {
      const total = peekFrameLength(st.coder, st.queue, 0);
      if (!total || st.queue.length < total) break;
      const frame = st.queue.slice(0, total);
      st.queue = st.queue.slice(total);
      const { kind, payload } = decodeC2S(st.coder, frame, total - 8);
      if (kind === 10) {
        const body = new Uint8Array(16);
        const skey = 0x11223344, ckey = 0x55667788;
        const put = (o: number, v: number) => { body[o] = v & 0xff; body[o+1] = (v>>>8)&0xff; body[o+2] = (v>>>16)&0xff; body[o+3] = (v>>>24)&0xff; };
        put(3, skey ^ 0x453ab2f9); put(7, ckey ^ 0x177eea12);
        sock.write(encodeS2C(st.coder, 11, body));
        st.coder = createCoder(skey, ckey);
        st.phase = 'ack';
      } else if (kind === 12) {
        st.phase = 'ready';
      } else {
        // echo：原封不動送回（長度不足時也測得到 1/2/3 byte 餘數路徑）
        sock.write(encodeS2C(st.coder, kind, payload));
      }
    }
  });
  sock.on('error', () => {});
});

// ---- 客戶端 -----------------------------------------------------------
const cli = createCoder(0, 0);
let buf = new Uint8Array(0);
const payloads: Uint8Array[] = [];
let received = 0;
let done: () => void;
const finished = new Promise<void>((r) => { done = r; });

const OPS = [1001, 1103, 6600, 20005, 6501, 6704, 1305];
const LENS = [3, 0, 9, 2, 20, 1, 33, 4, 7, 8];
const PL = LENS.map((n) => { const p = new Uint8Array(n); for (let i = 0; i < n; i++) p[i] = (i * 41 + n) & 0xff; return p; });

server.listen(PORT, '127.0.0.1', () => {
  const sock = connect(PORT, '127.0.0.1');
  let cliCoder = cli;
  let phase = 0;
  sock.on('connect', () => sock.write(encodeC2S(cliCoder, 10, new Uint8Array(0))));
  sock.on('data', (chunk) => {
    const cat = new Uint8Array(buf.length + chunk.length);
    cat.set(buf); cat.set(new Uint8Array(chunk), buf.length);
    buf = cat;
    for (;;) {
      const total = (() => {
        if (buf.length < 8) return 0;
        const lo = cliCoder.rcvW & 0xff, hi = (cliCoder.rcvW >>> 8) & 0xff;
        return (((buf[2] ^ lo) | ((buf[4] ^ hi) << 8)) >>> 0) + 8;
      })();
      if (!total || buf.length < total) break;
      const frame = buf.slice(0, total);
      buf = buf.slice(total);
      const { op, payload } = decodeS2C(cliCoder, frame);
      if (op === 11) {
        const k = keysFromHandshake(payload);
        cliCoder = createCoder(k.skey, k.ckey);
        sock.write(encodeC2S(cliCoder, 12, new Uint8Array(0)));
        for (let i = 0; i < PL.length; i++) {
          sock.write(encodeC2S(cliCoder, OPS[i % OPS.length], PL[i]));
        }
        phase = 1;
        continue;
      }
      if (phase !== 1) continue;
      if (Buffer.compare(Buffer.from(payload), Buffer.from(PL[received])) !== 0) {
        console.log(`FAIL: echo #${received} 內容不符`);
        process.exitCode = 1;
        sock.end(); done!(); return;
      }
      received++;
      if (received === PL.length) { sock.end(); done!(); }
    }
  });
  sock.on('error', (e) => { console.log('client error', e.message); done!(); });
});

finished.then(() => {
  server.close();
  console.log(received === PL.length ? `PASS: TCP 往返 ${received} 包（含握手與增量累加）` : `FAIL: 只收到 ${received}/${PL.length}`);
});
