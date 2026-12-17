/**
 * End-to-end handshake + codec loop over a real TCP socket.
 * Flow pinned to flows.md §7.1: hello(10) → key-material(11) → ready(12)
 * → codec-live frames.
 */
import { afterAll, beforeAll, describe, expect, test } from 'bun:test';
import { spawn, type Subprocess } from 'bun';
import { CTRL, FRAME_HEADER, MSG } from '../src/protocol';
import { MASK_CKEY, MASK_SKEY, TCPWire } from '../src/wire';

const PORT = 18461;
let proc: Subprocess<'ignore', 'pipe', 'pipe'> | null = null;

function plainFrame(num: number, body: Uint8Array): Uint8Array {
  const frame = new Uint8Array(FRAME_HEADER + body.length);
  const v = new DataView(frame.buffer);
  v.setUint16(4, num, true);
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
  return {
    num,
    body: buf.subarray(FRAME_HEADER, FRAME_HEADER + len),
    used: FRAME_HEADER + len,
  };
}

beforeAll(async () => {
  proc = spawn({
    cmd: ['bun', 'run', 'src/server.ts'],
    cwd: import.meta.dir + '/..',
    env: { ...process.env, PORT: String(PORT) },
    stdout: 'pipe',
    stderr: 'pipe',
  });
  const reader = proc.stdout.getReader();
  const deadline = Date.now() + 8000;
  while (Date.now() < deadline) {
    const { value } = await reader.read();
    if (value && new TextDecoder().decode(value).includes('listening')) break;
  }
});

afterAll(() => {
  proc?.kill();
});

describe('server e2e', () => {
  test('handshake → heartbeat → auth round-trip', async () => {
    let buf = new Uint8Array(0);
    const socket = await Bun.connect({
      hostname: '127.0.0.1',
      port: PORT,
      socket: {
        data(_s, d) {
          const m = new Uint8Array(buf.length + d.length);
          m.set(buf);
          m.set(d, buf.length);
          buf = m;
        },
        open() {},
        close() {},
        error() {},
      },
    });

    // 1. hello (plain frame 10)
    socket.write(plainFrame(CTRL.HELLO, new Uint8Array(0)));

    // wait for key-material (plain frame 11)
    const deadline = Date.now() + 5000;
    let km: Uint8Array | null = null;
    while (Date.now() < deadline && !km) {
      await Bun.sleep(20);
      const got = parsePlain(buf);
      if (got !== 'short' && got.num === CTRL.KEY_MATERIAL) {
        km = got.body;
        buf = buf.subarray(got.used);
      }
    }
    expect(km).not.toBeNull();
    expect(km!.length).toBeGreaterThanOrEqual(16);
    const kv = new DataView(km!.buffer, km!.byteOffset, km!.byteLength);
    const skey = (kv.getUint32(3, true) ^ MASK_SKEY) >>> 0;
    const ckey = (kv.getUint32(7, true) ^ MASK_CKEY) >>> 0;

    // 2. ready (plain frame 12) → codec-live
    socket.write(plainFrame(CTRL.READY, new Uint8Array(0)));
    const wire = new TCPWire(skey, ckey);

    // 3. heartbeat over the codec
    socket.write(wire.encodeC(MSG.HEARTBEAT, new Uint8Array(0)));
    const d2 = Date.now() + 5000;
    let hbCmd = -1;
    while (Date.now() < d2 && hbCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.HEARTBEAT_REPLY) hbCmd = got.cmd;
        }
      }
    }
    expect(hbCmd).toBe(MSG.HEARTBEAT_REPLY);

    // 4. auth 1003 — real 205B shape (outbound-fills census:
    //    dw4@66; szUserID[15]@70; szUKey[33]@85 → R54 wire order)
    const body = new Uint8Array(205);
    new TextEncoder().encodeInto('tester', body.subarray(70, 85));
    body[85] = 0x41;
    socket.write(wire.encodeC(MSG.C2S_REQ_USERCERT, body));
    const d3 = Date.now() + 5000;
    let authCmd = -1;
    let authCode = -1;
    while (Date.now() < d3 && authCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_USERCERT_RESULT) authCmd = got.cmd;
          if (got.body.length >= 4) {
            authCode = new DataView(
              got.body.buffer,
              got.body.byteOffset,
            ).getUint32(0, true);
          }
        }
      }
    }
    expect(authCmd).toBe(MSG.S2C_USERCERT_RESULT);
    expect(authCode).toBe(0);

    // 5. room list 3001 -> one 3002 room ROW per room (correction #9).
    //    Empty list = zero frames (nothing to assert beyond silence).
    socket.write(wire.encodeC(MSG.C2S_REQ_ROOMLIST, new Uint8Array(0)));
    {
      const quiet = Date.now() + 300;
      let saw = false;
      while (Date.now() < quiet) {
        await Bun.sleep(20);
        if (buf.length >= 8) {
          const got = wire.decodeS(buf);
          if (got.status === 'ok') {
            buf = buf.subarray(8 + got.body.length);
            if (got.cmd === MSG.S2C_ROOM_INFO) saw = true;
          }
        }
      }
      expect(saw).toBe(false); // no rooms -> no row frames
    }

    // 6. create room 3005 → 3006 (§8.7: kind@0=1, ErrorCode@8=0)
    const name = new Uint8Array(15);
    new TextEncoder().encodeInto('court', name);
    socket.write(wire.encodeC(MSG.C2S_REQ_CREATE_ROOM, name));
    const d5 = Date.now() + 5000;
    let crCmd = -1;
    let crBody: Uint8Array | null = null;
    while (Date.now() < d5 && crCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_CREATE_ROOM_RESULT) crCmd = got.cmd;
          crBody = got.body;
        }
      }
    }
    expect(crCmd).toBe(MSG.S2C_CREATE_ROOM_RESULT);
    {
      const v = new DataView(crBody!.buffer, crBody!.byteOffset);
      expect(v.getUint32(0, true)).toBe(1); // kind=1 created
      expect(v.getUint32(8, true)).toBe(0); // ErrorCode=0
    }

    // 7. join room 3007 → 3008 (§8.7: mode@0, seat@4, flag@8, ErrorCode@12)
    const joinReq = new Uint8Array(4);
    new DataView(joinReq.buffer).setUint32(0, 1, true); // room id 1
    socket.write(wire.encodeC(MSG.C2S_REQ_JOIN_ROOM, joinReq));
    const d6 = Date.now() + 5000;
    let jrCmd = -1;
    let jrBody: Uint8Array | null = null;
    while (Date.now() < d6 && jrCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          jrCmd = got.cmd;
          jrBody = got.body;
        }
      }
    }
    expect(jrCmd).toBe(MSG.S2C_JOIN_ROOM_RESULT);
    {
      const v = new DataView(jrBody!.buffer, jrBody!.byteOffset);
      expect(v.getUint32(0, true)).toBe(1); // mode=1
      expect(v.getInt32(12, true)).toBe(0); // ErrorCode=0
    }

    // 7b. 6030 room-user-state broadcast (§8.18) — real account name
    const d6b = Date.now() + 5000;
    let usCmd = -1;
    let usBody: Uint8Array | null = null;
    while (Date.now() < d6b && usCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_ROOM_USER_STATE) {
            usCmd = got.cmd;
            usBody = got.body;
          }
        }
      }
    }
    expect(usCmd).toBe(MSG.S2C_ROOM_USER_STATE);
    {
      const v = new DataView(usBody!.buffer, usBody!.byteOffset);
      expect(v.getUint32(0, true)).toBe(1); // one member
      // entry[0] name@4 = the real account login_id ('tester')
      let name = '';
      for (let i = 0; i < 15 && usBody![4 + i]; i++) {
        name += String.fromCharCode(usBody![4 + i]!);
      }
      expect(name).toBe('tester');
      // entry size 121+8n with n=0 → total 4+121
      expect(usBody!.length).toBe(125);
    }

    // 8. chat 5001 → 5002 broadcast (sub_5E8D70 / sub_70C350 layouts)
    const text = 'gg';
    const chat = new Uint8Array(4 + 4 + text.length + 1);
    const cv = new DataView(chat.buffer);
    cv.setUint32(0, 0, true); // src slot
    cv.setUint32(4, text.length, true);
    for (let i = 0; i < text.length; i++) chat[8 + i] = text.charCodeAt(i);
    socket.write(wire.encodeC(MSG.C2S_CHAT, chat));
    const d7 = Date.now() + 5000;
    let chCmd = -1;
    let chBody: Uint8Array | null = null;
    while (Date.now() < d7 && chCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_CHAT) {
            chCmd = got.cmd;
            chBody = got.body;
          }
          // other frames (e.g. 6030 room-user-state) are skipped
        }
      }
    }
    expect(chCmd).toBe(MSG.S2C_CHAT);
    {
      // 5002: name@9, strlen@24, text@28
      expect(chBody!.length).toBe(28 + 3); // 'gg' + NUL
      const v = new DataView(chBody!.buffer, chBody!.byteOffset);
      expect(v.getUint32(24, true)).toBe(2);
      expect(String.fromCharCode(chBody![28]!)).toBe('g');
    }

    // 8b. 6029 request -> 6030 room-user-state reply (R95 pairing)
    socket.write(wire.encodeC(MSG.C2S_REQ_ROOM_USER_STATE, (() => {
      const b = new Uint8Array(4);
      new DataView(b.buffer).setUint32(0, 0, true); // [dw Src]
      return b;
    })()));
    const d7b = Date.now() + 5000;
    let rqCmd = -1;
    let rqBody: Uint8Array | null = null;
    while (Date.now() < d7b && rqCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_ROOM_USER_STATE) {
            rqCmd = got.cmd;
            rqBody = got.body;
          }
        }
      }
    }
    expect(rqCmd).toBe(MSG.S2C_ROOM_USER_STATE);
    {
      const v = new DataView(rqBody!.buffer, rqBody!.byteOffset);
      expect(v.getUint32(0, true)).toBe(1); // one member in room
      expect(rqBody!.length).toBe(125); // 4+121+8*0
    }

    // 8c. 6016 request -> 6017 op-1 member record (R96 pairing)
    socket.write(wire.encodeC(MSG.C2S_REQ_USER_RECORD, new Uint8Array(4)));
    const d7c = Date.now() + 5000;
    let mrCmd = -1;
    let mrBody: Uint8Array | null = null;
    while (Date.now() < d7c && mrCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_TEAM_MEMBER_RES) {
            mrCmd = got.cmd;
            mrBody = got.body;
          }
        }
      }
    }
    expect(mrCmd).toBe(MSG.S2C_TEAM_MEMBER_RES);
    {
      // room-roster.md 38-point map: op@0=1, team@4, GameID@8, chief@23,
      // level@37; size = 150+4n with n=0
      expect(mrBody!.length).toBe(150);
      const v = new DataView(mrBody!.buffer, mrBody!.byteOffset);
      expect(v.getUint32(0, true)).toBe(1); // op = 1
      let gid = '';
      for (let i = 0; i < 15 && mrBody![8 + i]; i++) {
        gid += String.fromCharCode(mrBody![8 + i]!);
      }
      expect(gid).toBe('tester'); // users.game_id = login id
      expect(v.getUint32(23, true)).toBe(1); // iChief=1 (room host)
      expect(v.getUint32(37, true)).toBe(1); // iLevel = DB default
    }

    // 8d. 6020 team change -> 6017 op-2 broadcast (R97)
    {
      const t = new Uint8Array(4);
      new DataView(t.buffer).setUint32(0, 1, true); // newTeam = 1
      socket.write(wire.encodeC(MSG.C2S_REQ_CHANGE_TEAM, t));
    }
    const d7d = Date.now() + 5000;
    let tcCmd = -1;
    let tcBody: Uint8Array | null = null;
    while (Date.now() < d7d && tcCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_TEAM_MEMBER_RES) {
            tcCmd = got.cmd;
            tcBody = got.body;
          }
        }
      }
    }
    expect(tcCmd).toBe(MSG.S2C_TEAM_MEMBER_RES);
    {
      // op-2 hit arm 43B: op@0=2, team@4=1, name@8, chief@23=1, slot@39=0
      expect(tcBody!.length).toBe(43);
      const v = new DataView(tcBody!.buffer, tcBody!.byteOffset);
      expect(v.getUint32(0, true)).toBe(2);
      expect(v.getUint32(4, true)).toBe(1);
      let nm = '';
      for (let i = 0; i < 15 && tcBody![8 + i]; i++) {
        nm += String.fromCharCode(tcBody![8 + i]!);
      }
      expect(nm).toBe('tester');
      expect(v.getUint32(23, true)).toBe(1);
      expect(v.getUint32(39, true)).toBe(0);
    }

    // 8d2. room list after create/join: one row frame (99+10n)
    socket.write(wire.encodeC(MSG.C2S_REQ_ROOMLIST, new Uint8Array(0)));
    const d7d2 = Date.now() + 5000;
    let rrCmd = -1;
    let rrBody: Uint8Array | null = null;
    while (Date.now() < d7d2 && rrCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_ROOM_INFO) {
            rrCmd = got.cmd;
            rrBody = got.body;
          }
        }
      }
    }
    expect(rrCmd).toBe(MSG.S2C_ROOM_INFO);
    {
      // one room with one member: 99+10 = 109B; case=1, 房名=court,
      // 房號=1, n=1, slot side=1 (team changed in 8d)
      expect(rrBody!.length).toBe(109);
      const v = new DataView(rrBody!.buffer, rrBody!.byteOffset);
      expect(v.getUint32(4, true)).toBe(1);
      let nm = '';
      for (let i = 0; i < 33 && rrBody![12 + i]; i++) {
        nm += String.fromCharCode(rrBody![12 + i]!);
      }
      expect(nm).toBe('court');
      expect(v.getUint32(62, true)).toBe(1); // 房號
      expect(v.getUint32(66, true)).toBe(1); // 人數 n
      expect(v.getUint32(99, true)).toBe(1); // 側 = team 1
    }

    // 8e. 32118 delivery report + 3003 signals survive (R98, C4 e2e)
    {
      const rep = new Uint8Array(18); // §8.14: [w2 id][dw][dw] + tail
      const rv = new DataView(rep.buffer);
      rv.setUint16(0, 7, true);
      rv.setUint32(2, 1, true);
      rv.setUint32(6, 2, true);
      socket.write(wire.encodeC(MSG.RELIABLE_REPORT, rep));
      const trunc = new Uint8Array(6); // <10B -> parseReport32118 null
      socket.write(wire.encodeC(MSG.RELIABLE_REPORT, trunc));
      socket.write(wire.encodeC(MSG.C2S_FLOW_SIGNAL_3003, new Uint8Array(0)));
      const sig4 = new Uint8Array(4);
      new DataView(sig4.buffer).setUint32(0, 2, true);
      socket.write(wire.encodeC(MSG.C2S_FLOW_SIGNAL_3003, sig4));
      const sig8 = new Uint8Array(8);
      const sv = new DataView(sig8.buffer);
      sv.setUint32(0, 0, true);
      sv.setUint32(4, 7, true);
      socket.write(wire.encodeC(MSG.C2S_FLOW_SIGNAL_3003, sig8));
    }
    // liveness probe: a known-good request still round-trips
    socket.write(wire.encodeC(MSG.C2S_REQ_ROOM_USER_STATE, new Uint8Array(4)));
    const d7e = Date.now() + 5000;
    let lvCmd = -1;
    while (Date.now() < d7e && lvCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_ROOM_USER_STATE) lvCmd = got.cmd;
        }
      }
    }
    expect(lvCmd).toBe(MSG.S2C_ROOM_USER_STATE);

    // 8f. 15301 ready toggle -> 6017 op-1 with R+704 real (R100)
    socket.write(wire.encodeC(MSG.C2S_READY_TOGGLE, new Uint8Array(0)));
    const d7f = Date.now() + 5000;
    let rdCmd = -1;
    let rdBody: Uint8Array | null = null;
    while (Date.now() < d7f && rdCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          if (got.cmd === MSG.S2C_TEAM_MEMBER_RES) {
            rdCmd = got.cmd;
            rdBody = got.body;
          }
        }
      }
    }
    expect(rdCmd).toBe(MSG.S2C_TEAM_MEMBER_RES);
    {
      // op-1 record with readyFlag (R+704) = 1 after the toggle
      const v = new DataView(rdBody!.buffer, rdBody!.byteOffset);
      expect(v.getUint32(0, true)).toBe(1); // op
      expect(v.getUint32(27, true)).toBe(1); // R+704 ready toggled on
    }

    // 9. exit room 4001 → 4002 empty body (§8.10: layout red-lined)
    socket.write(wire.encodeC(MSG.C2S_REQ_EXIT_ROOM, new Uint8Array(0)));
    const d8 = Date.now() + 5000;
    let exCmd = -1;
    let exLen = -1;
    while (Date.now() < d8 && exCmd < 0) {
      await Bun.sleep(20);
      if (buf.length >= 8) {
        const got = wire.decodeS(buf);
        if (got.status === 'ok') {
          buf = buf.subarray(8 + got.body.length);
          exCmd = got.cmd;
          exLen = got.body.length;
        }
      }
    }
    expect(exCmd).toBe(MSG.S2C_EXIT_ROOM_RESULT);
    expect(exLen).toBe(0);

    socket.end();
  }, 20000);
});
