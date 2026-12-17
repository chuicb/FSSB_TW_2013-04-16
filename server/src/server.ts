/**
 * FSSB TW game server — Bun TCP listener + handshake + codec loop.
 *
 * Handshake (flows.md §7.1, static-evidence chain):
 *   client → plain frame usPacketNum=10 (hello)
 *   server → plain frame usPacketNum=11 (key material, len>=16)
 *   client → plain frame usPacketNum=12 (ready)
 *   ...codec-live frames (scrambled wire format) from here on.
 */
import type { Socket } from 'bun';
import { CTRL, FRAME_HEADER, MSG } from './protocol';
import { MASK_CKEY, MASK_SKEY } from './wire';
import { Session, type Handler } from './session';
import { parseAuthBody } from './auth';
import { encodeRoomList } from './roomlist';
import { openDb } from './db';

/** Bun TCP socket carrying per-connection state in `data`. */
type TcpSocket = { st: SocketState };
type SocketState = {
  session: Session;
  raw: Uint8Array;
  keyed: boolean;
  sock: Socket<TcpSocket>;
};

const db = openDb();
const handlers = new Map<number, Handler>();
const sessions = new Map<number, Session>();
let nextSessionId = 1;

// --- plain-frame helpers (pre-codec stage) ---------------------------

function plainFrame(usPacketNum: number, body: Uint8Array): Uint8Array {
  const frame = new Uint8Array(FRAME_HEADER + body.length);
  const v = new DataView(frame.buffer);
  v.setUint16(4, usPacketNum, true);
  v.setUint16(6, body.length, true);
  frame.set(body, FRAME_HEADER);
  return frame;
}

function parsePlain(
  buf: Uint8Array,
): { num: number; body: Uint8Array; used: number } | 'short' {
  if (buf.length < FRAME_HEADER) return 'short';
  const v = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  const num = v.getUint16(4, true);
  const len = v.getUint16(6, true);
  if (buf.length < FRAME_HEADER + len) return 'short';
  return { num, body: buf.subarray(FRAME_HEADER, FRAME_HEADER + len), used: FRAME_HEADER + len };
}

// --- handlers -------------------------------------------------------

handlers.set(MSG.HEARTBEAT, (s, _body) => {
  s.sendMsg(MSG.HEARTBEAT_REPLY);
});

handlers.set(MSG.C2S_REQ_CHECK_VERSION, (s, body) => {
  // iGameType(int), strVersion(char[MAX_VERSION_LENGTH]) — reply 1002
  // ErrorCode(int)=0 accepted (numeric/rule semantics stay open).
  const reply = new Uint8Array(4);
  new DataView(reply.buffer).setUint32(0, 0, true);
  s.sendMsg(MSG.S2C_CHECK_VER, reply);
  void body;
});

handlers.set(MSG.C2S_REQ_USERCERT, (s, body) => {
  // Dual-shape body (outbound-fills census): 205B (UserID@70/UKey@85,
  // R54 order) or 135B (GAMEKEY@0, UserID@66/UKey37@81). See auth.ts.
  const auth = parseAuthBody(body);
  if (!auth) {
    const reply = new Uint8Array(4);
    new DataView(reply.buffer).setUint32(0, 1, true); // ErrorCode=1 (bad)
    s.sendMsg(MSG.S2C_USERCERT_RESULT, reply);
    return;
  }
  // Account upsert (ukey kept as a length-tagged digest stub — the
  // server-side key schedule is red-line interior; store presence only).
  db.query(
    'INSERT INTO accounts (login_id, ukey_hash) VALUES (?1, ?2) ON CONFLICT(login_id) DO NOTHING',
  ).run(auth.userId, `ukey:${auth.uKey.length}`);
  const acct = db
    .query('SELECT id FROM accounts WHERE login_id = ?1')
    .get(auth.userId) as { id: number };
  s.userId = acct.id;
  s.state = 'authed';
  // S2C_USERCERT_RESULT: ErrorCode(int)=0 + trailing data per PacketDef variant.
  const reply = new Uint8Array(4);
  new DataView(reply.buffer).setUint32(0, 0, true);
  s.sendMsg(MSG.S2C_USERCERT_RESULT, reply);
});

// --- Lobby flow: 3001 room-list request → 3002 framed response --------

handlers.set(MSG.C2S_REQ_ROOMLIST, (s, body) => {
  // Framing per packet-layout-audit.md §8.6 (sub_709E00 assignment map):
  // [preamble 4dws][header 91B incl. count@58][N×1,046B entries].
  // Empty list first (count=0) — entries land with room state (next).
  s.sendMsg(MSG.S2C_ROOM_INFO, encodeRoomList('', []));
  void body;
});

// --- TCP accept loop ------------------------------------------------

const server = Bun.listen<TcpSocket>({
  hostname: '0.0.0.0',
  port: Number(process.env.PORT ?? 8460),
  socket: {
    data(sock, data) {
      const st = sock.data.st;
      if (st) void onData(st, data);
    },
    open(sock) {
      const id = nextSessionId++;
      const session = new Session(
        id,
        sock.remoteAddress ?? '?',
        handlers,
        (bytes) => {
          sock.write(bytes);
        },
        (s) => {
          sessions.delete(s.id);
        },
      );
      sessions.set(id, session);
      sock.data = {
        st: {
          session,
          raw: new Uint8Array(0),
          keyed: false,
          sock,
        },
      };
    },
    close(sock) {
      sock.data.st?.session.close();
    },
    error(sock, err) {
      console.error('[tcp] error', err);
      sock.data.st?.session.close();
    },
  },
});

async function onData(st: SocketState, chunk: Uint8Array): Promise<void> {
  const merged = new Uint8Array(st.raw.length + chunk.length);
  merged.set(st.raw);
  merged.set(chunk, st.raw.length);
  st.raw = merged;
  if (!st.keyed) {
    // pre-codec: plain frames 10 → (we send 11) → 12
    for (;;) {
      const got = parsePlain(st.raw);
      if (got === 'short') break;
      st.raw = st.raw.subarray(got.used);
      if (got.num === CTRL.HELLO) {
        // generate keys, send KEY_MATERIAL
        const skey = (Math.random() * 0xffffffff) >>> 0;
        const ckey = (Math.random() * 0xffffffff) >>> 0;
        const body = new Uint8Array(19);
        const v = new DataView(body.buffer);
        v.setUint32(3, (skey ^ MASK_SKEY) >>> 0, true);
        v.setUint32(7, (ckey ^ MASK_CKEY) >>> 0, true);
        st.session.sendRaw(plainFrame(CTRL.KEY_MATERIAL, body));
        st.session.installKeys(skey, ckey);
      } else if (got.num === CTRL.READY) {
        st.keyed = true;
        st.session.state = 'keyed';
        if (st.raw.length) {
          const rest = st.raw;
          st.raw = new Uint8Array(0);
          await st.session.onBytes(rest);
        }
        break;
      } else {
        console.log(`[s${st.session.id}] unexpected pre-key frame ${got.num}`);
      }
    }
    return;
  }
  await st.session.onBytes(chunk);
}

console.log(
  `[fssb] listening on 0.0.0.0:${process.env.PORT ?? 8460} (bun ${Bun.version})`,
);

void server;
