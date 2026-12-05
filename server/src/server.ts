/**
 * 最小可跑的遊戲伺服器骨架（TCP 10001）。
 *
 * 目前的行為：
 *   - 完成握手（kind 10 / 11 / 12）
 *   - 解出每個 C2S 封包的 opcode 與 payload 並記錄（可選寫入 SQLite）
 *   - handler 表為空：未實作的 opcode 靜默丟棄（客戶端不會因此斷線）
 *
 * 啟動：
 *   bun run server/src/server.ts
 *   node --experimental-strip-types server/src/server.ts
 *
 * 環境變數：PORT=10001 LOG=1 DB=（留空則不寫資料庫）
 */
import { createServer, type Socket } from 'node:net';
import { createCoder, decodeC2S, encodeS2C, type Coder } from './coder.ts';
import { peekFrameLength } from './framing.ts';
import { dispatch, type Handler } from './handlers.ts';
import { join, leave, type Room } from './rooms.ts';

const PORT = Number(process.env.PORT ?? 10001);
const VERBOSE = process.env.LOG !== '0';
const log = (...a: unknown[]) => { if (VERBOSE) console.log(`[${new Date().toISOString()}]`, ...a); };

interface Conn {
  sid: string; coder: Coder; queue: Uint8Array; phase: string; sock: Socket;
  /** 所在房間（`ROOM=0` 或未設定時為 undefined，代表不廣播） */
  room?: Room;
}

const server = createServer((sock) => {
  const conn: Conn = {
    sid: Math.random().toString(36).slice(2, 10),
    coder: createCoder(0, 0),
    queue: new Uint8Array(0),
    phase: 'key',
    sock,
  };
  log(`+ ${conn.sid} ${sock.remoteAddress}:${sock.remotePort}`);

  sock.on('data', (chunk: Buffer) => {
    const cat = new Uint8Array(conn.queue.length + chunk.length);
    cat.set(conn.queue); cat.set(new Uint8Array(chunk), conn.queue.length);
    conn.queue = cat;

    for (;;) {
      let total: number;
      try { total = peekFrameLength(conn.coder, conn.queue, 0); }
      catch (e) { log(`! ${conn.sid} ${(e as Error).message}`); sock.destroy(); return; }
      if (!total) break;
      if (conn.queue.length < total) break;
      const frame = conn.queue.slice(0, total);
      conn.queue = conn.queue.slice(total);

      let kind: number, payload: Uint8Array;
      try { ({ kind, payload } = decodeC2S(conn.coder, frame, total - 8)); }
      catch (e) { log(`! ${conn.sid} decode: ${(e as Error).message}`); sock.destroy(); return; }

      if (kind === 10) {                     // 握手：請求金鑰
        const skey = (Math.random() * 0x100000000) >>> 0;
        const ckey = (Math.random() * 0x100000000) >>> 0;
        const body = new Uint8Array(16);
        const put = (o: number, v: number) => {
          body[o] = v & 0xff; body[o + 1] = (v >>> 8) & 0xff;
          body[o + 2] = (v >>> 16) & 0xff; body[o + 3] = (v >>> 24) & 0xff;
        };
        put(3, (skey ^ 0x453ab2f9) >>> 0);
        put(7, (ckey ^ 0x177eea12) >>> 0);
        sock.write(encodeS2C(conn.coder, 11, body));
        conn.coder = createCoder(skey, ckey);
        conn.phase = 'ack';
        log(`  ${conn.sid} 握手：已送出金鑰`);
        continue;
      }
      if (kind === 12) {
        conn.phase = 'ready';
        log(`  ${conn.sid} 握手完成`);
        // 測試用途：ROOM=<id> 讓所有連線自動加入同一個房間
        const roomId = Number(process.env.ROOM ?? 0);
        if (roomId) {
          conn.room = join(roomId, {
            sid: conn.sid,
            send: (op, payload) => {
              try { sock.write(encodeS2C(conn.coder, op, payload)); }
              catch (e) { log(`! ${conn.sid} send: ${(e as Error).message}`); }
            },
          });
          log(`  ${conn.sid} 加入房間 ${roomId}（目前 ${conn.room.members.size} 人）`);
        }
        continue;
      }

      if (conn.phase !== 'ready') { log(`  ? ${conn.sid} kind=${kind}（尚未握手完成，忽略）`); continue; }

      const h: Handler | undefined = dispatch.get(kind);
      const ctx = {
        conn, op: kind, payload,
        reply: (op: number, body: Uint8Array) => sock.write(encodeS2C(conn.coder, op, body)),
      };
      if (h) {
        try { h(ctx); } catch (e) { log(`! ${conn.sid} op ${kind} handler: ${(e as Error).message}`); }
      } else {
        log(`  -> ${conn.sid} op=${kind} len=${payload.length}（未實作）`);
      }
    }
  });

  sock.on('close', () => {
    const r = leave(conn.sid);
    log(`- ${conn.sid}` + (r ? `（離開房間 ${r.id}，剩 ${r.members.size} 人）` : ''));
  });
  sock.on('error', (e) => log(`! ${conn.sid} socket: ${e.message}`));
});

server.listen(PORT, '0.0.0.0', () => log(`listening on 0.0.0.0:${PORT}`));
