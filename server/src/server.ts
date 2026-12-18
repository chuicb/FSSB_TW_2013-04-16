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
import {
  type Entry6030,
  encode6017Op1,
  encode6017Op2,
  encode6030,
  encodeRoomRow3002,
  type RoomRow3002,
  type Slot3002,
  encodeRoomPass6054,
} from './roomlist';
import { RoomState, encodeCreateRoomResult, encodeJoinRoomResult,
  encodeStartGameRes6025,
} from './roomflow';
import { encodeChat5002, parseChat5001 } from './chat';
import { encodeInvite3012Form2, parseInvite4003 } from './invite';
import {
  type AvatarForm8036,
  AvatarStore,
  State8043Store,
  encodeAvatarDelRes8039,
  encodeAvatarRes8037,
  parse8043,
  parseAvatarForm8036,
  parseAvatarReq8036,
} from './avatar';
import {
  dbToBytes,
  encodeChangeResult,
  encodeGameidInfo,
  encodeGameidNone,
  encodeRenameResult,
  parseNameRequest,
  renameGameid,
} from './gameid';
import { ReportCounter, parseReport32118 } from './reliable';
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
const rooms = new RoomState();
const avatars = new AvatarStore();
const reports = new ReportCounter();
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
  // users row (game_id/gender/level/club_num) feeds the 6017 member
  // record (R96) — defaults are the honest initial state.
  db.query(
    'INSERT INTO users (account_id, game_id) VALUES (?1, ?2) ON CONFLICT(game_id) DO NOTHING',
  ).run(acct.id, auth.userId);
  s.userId = acct.id;
  s.state = 'authed';
  // S2C_USERCERT_RESULT: ErrorCode(int)=0 + trailing data per PacketDef variant.
  const reply = new Uint8Array(4);
  new DataView(reply.buffer).setUint32(0, 0, true);
  s.sendMsg(MSG.S2C_USERCERT_RESULT, reply);
});

// --- Lobby flow: room list / create / join (§8.6–§8.7 framing) --------

/** One 3002 room row (correction #9): real name/roomNo/slot sides. */
function roomRow(
  room: {
    id: number;
    name: string;
    members: number[];
    teams?: Map<number, number>;
  },
): RoomRow3002 {
  const slots: Slot3002[] = room.members.map((uid) => ({
    side: room.teams?.get(uid) ?? 0, // 側 = real team slot (6020)
    slot84: 0, // undecoded short (honest 0)
    posIcon: 0, // 位置圖號 = asset icon number (no source, honest 0)
  }));
  return {
    v110: 0, // state-family key — unconsumed in the row arm
    stateIcon: 0, // asset-mapped icon (honest 0)
    name: room.name, // 房名 real
    name17: '', // 第二字串 — no source (honest empty)
    roomNo: room.id, // 房號 real
    slots,
    capacityIcon: 0, // asset-mapped capacity icon (no source yet)
    undec66: 0,
    practiceBranch: 0, // not a practice room (truthful)
    watchFlag: 0,
    practiceIcon: 0,
    undec79: 0,
    undec83: 0,
    players: room.members.length, // real count
    watchers: 0, // none tracked (truthful)
  };
}

handlers.set(MSG.C2S_REQ_ROOMLIST, (s, body) => {
  // Framing per packet-layout-audit.md §8.6 + correction #9 (R101):
  // 3002 case-1/2 = ONE room row per frame (99+10n); the room list is
  // one frame per room. Slot sides are real team values.
  void body;
  for (const room of rooms.list()) {
    s.sendMsg(MSG.S2C_ROOM_INFO, encodeRoomRow3002(roomRow(room)));
  }
});

handlers.set(MSG.C2S_REQ_ROOM_USER_STATE, (s, body) => {
  // R95: 6029 request (sub_A2BCC0, body [dw Src], guard state{0,16})
  // -> reply 6030 room-user-state (§8.18 sub_816B00 form). Src is the
  // UI-context selector (semi-open) — the request arrives from the room
  // UI, so the requesting session's current room is the live context.
  void body;
  const room = s.userId != null ? rooms.findUserRoom(s.userId) : undefined;
  s.sendMsg(MSG.S2C_ROOM_USER_STATE, encode6030(room ? roomUserEntries(room) : []));
});

handlers.set(MSG.C2S_REQ_CHANGE_TEAM, (s, body) => {
  // R97: 6020 (sub_8120C0, body [dw newTeam] = 1-current on the client,
  // room.md L211). Update the member's team slot, then broadcast 6017
  // op-2 (hit form, 43B) so the room roster re-targets the row.
  const uid = s.userId ?? 0;
  const room = rooms.findUserRoom(uid);
  if (!room) return;
  const v = new DataView(body.buffer, body.byteOffset, body.byteLength);
  const newTeam = body.length >= 4 ? v.getUint32(0, true) : 0;
  rooms.setTeam(room, uid, newTeam);
  const update = encode6017Op2({
    teamId: newTeam,
    gameId: accountName(uid),
    chief: room.hostUserId === uid ? 1 : 0,
    slot704: 0, // ready slot R+704 — no ready state tracked (honest 0)
    slot708: 0,
    slot710: 0,
    clubLogo: 0, // no club logo source (honest 0)
    slotNum: room.members.indexOf(uid),
  });
  for (const other of sessions.values()) {
    if (other.state === 'authed' && room.members.includes(other.userId ?? -1)) {
      other.sendMsg(MSG.S2C_TEAM_MEMBER_RES, update);
    }
  }
});

/** 6017 op-1 member record for uid — real values where sourced. */
function memberRecord(uid: number): Uint8Array {
  const user = db
    .query('SELECT game_id, gender, level, club_num FROM users WHERE account_id = ?1')
    .get(uid) as { game_id: string; gender: number; level: number; club_num: number } | null;
  const room = rooms.findUserRoom(uid);
  return encode6017Op1({
    teamId: room ? rooms.teamOf(room, uid) : 0, // real team slot (6020)
    gameId: user?.game_id ?? accountName(uid),
    chief: room && room.hostUserId === uid ? 1 : 0,
    // R+704 status slot = ready flag (room-ready.md) — real toggle state
    readyFlag: room?.ready.get(uid) ? 1 : 0,
    slot708: 0, // R+708 undecoded short (honest 0)
    slot710: 0, // R+710 wait flag short (room_chief) — no wait tracked
    sex: user?.gender ?? 0,
    inPcRoom: 0, // no PC-room concept server-side (truthful)
    level: user?.level ?? 1,
    slot976: 0,
    slot692: 0,
    position: avatarForms.get(uid)?.position ?? 0, // +208 real (0/1/2)
    characterType: avatarForms.get(uid)?.charactertype ?? 0, // +212 real (1-5)
    face: 0, // iFace source slot not pinned yet (honest 0)
    height: avatarForms.get(uid)?.height ?? 0, // +220 身高 real
    catalog: [], // inventory list red-line (§8.5) — empty truthful
    clubNum: user?.club_num ?? 0,
    emblemNum: 0,
    clubGrade: 0,
    uniformNum: 0,
    clubName: '', // no club name source (honest empty)
    mission: [0, 0, 0, 0, 0, 0], // mission slots red-line (R+928+4j)
    clubLogo: 0,
    slotNum: room ? room.members.indexOf(uid) : 0,
    slot920: 0,
    slot924: 0,
    slot992: 0,
    slot996: 0,
  });
}

handlers.set(MSG.C2S_REQ_USER_RECORD, (s, body) => {
  // R95/R96: 6016 request (sub_711D60, body [dw 0]) -> reply 6017 op-1
  // member record of the requesting user. Reply scope (self record vs
  // full roster sync) is behavior-level; "self record" is the documented
  // choice (§8.18 R95 note). Field map = room-roster.md 38-point table.
  void body;
  s.sendMsg(MSG.S2C_TEAM_MEMBER_RES, memberRecord(s.userId ?? 0));
});

handlers.set(MSG.C2S_READY_TOGGLE, (s, body) => {
  // R100: 15301 (sub_812190, empty body) — ready and ready-cancel send
  // the SAME empty frame (room.md), so the server toggles the R+704
  // ready slot and broadcasts the refreshed member record.
  void body;
  const uid = s.userId ?? 0;
  const room = rooms.findUserRoom(uid);
  if (!room) return;
  rooms.toggleReady(room, uid);
  const frame = memberRecord(uid);
  for (const other of sessions.values()) {
    if (other.state === 'authed' && room.members.includes(other.userId ?? -1)) {
      other.sendMsg(MSG.S2C_TEAM_MEMBER_RES, frame);
    }
  }
});

const startSignals = new Map<string, number>();

handlers.set(MSG.C2S_REQ_GAME_START, (s, body) => {
  // R100/R101: 6022 (sub_812240(1), body [dw 0]) -> 6025 Process_StartGame
  // result [dw ErrorCode]. ErrorCode 0 = success (sub_AAB840: the non-null
  // branch is the error-popup path). The 12-code match state machine
  // (6033/6039/6041/6047) is still red-line — the reply pins the FORM and
  // pairing; match-state driving is the documented gap.
  void body;
  startSignals.set('6022', (startSignals.get('6022') ?? 0) + 1);
  s.sendMsg(MSG.S2C_GAMESTART_RES, encodeStartGameRes6025(0));
});

handlers.set(MSG.C2S_REQ_PAUSE, (s, body) => {
  // R100: 6046 (sub_812240(0), body [dw 0]) — pause request (red-line).
  void body;
  void s;
  startSignals.set('6046', (startSignals.get('6046') ?? 0) + 1);
});

handlers.set(MSG.C2S_REQ_CREATE_ROOM, (s, body) => {
  // 3005 body: room name slot (evidence: 15B cp-family — raw NUL-trim)
  // + optional password tail (§8.23 room-password flow).
  const name = new TextDecoder().decode(body.subarray(0, Math.min(15, body.length)))
    .replace(/\0.*$/, '');
  const password = body.length > 15
    ? new TextDecoder().decode(body.subarray(15)).replace(/\0.*$/, '')
    : undefined;
  const room = rooms.create(name || 'room', s.userId ?? 0, password || undefined);
  // 3006 per §8.7: dw kind@0 (1 = created); dw slot@4; dw ErrorCode@8.
  s.sendMsg(MSG.S2C_CREATE_ROOM_RESULT, encodeCreateRoomResult(1, room.id, 0));
});

handlers.set(MSG.C2S_REQ_JOIN_ROOM, (s, body) => {
  // 3007 body: room id slot (first dword — behavior-level, evidence-pending).
  const id = body.length >= 4
    ? new DataView(body.buffer, body.byteOffset).getUint32(0, true)
    : 0;
  const room = rooms.join(id, s.userId ?? 0);
  // 3008 per §8.7: dw mode@0; dw seat@4 (−1 sentinel = unassigned);
  // dw flag@8; dw ErrorCode@12. Error codes (−2/−20/…) when not found.
  s.sendMsg(
    MSG.S2C_JOIN_ROOM_RESULT,
    room
      ? encodeJoinRoomResult(1, room.members.length - 1, 0, 0)
      : encodeJoinRoomResult(0, -1, 0, -20),
  );
  if (room) {
    broadcastRoomUserState(room); // 6030 room-user-state (§8.18)
    if (room.password) {
      // 6054 room-password delivery to the joiner (§8.23)
      s.sendMsg(MSG.S2C_ROOM_PASS, encodeRoomPass6054(room.password));
    }
  }
});

// --- Exit flows: 3013 channel / 4001 room (§8.10) ---------------------

handlers.set(MSG.C2S_REQ_EXIT_CHANNEL, (s, body) => {
  // 3014 is doc-only (no dispatch rows) — clear state, send nothing.
  if (s.userId != null) rooms.leaveAll(s.userId);
  void body;
});

handlers.set(MSG.C2S_REQ_EXIT_ROOM, (s, body) => {
  // 4002 body layout is helper-mediated (red line) — empty response.
  if (s.userId != null) {
    const left = rooms.leaveAll(s.userId);
    // 6030 refresh to remaining members (§8.18)
    for (const id of left) {
      const room = rooms.get(id);
      if (room && room.members.length > 0) broadcastRoomUserState(room);
    }
  }
  s.sendMsg(MSG.S2C_EXIT_ROOM_RESULT, new Uint8Array(0));
  void body;
});

// --- Reliable endpoint: 32118 delivery reports (§8.14) ---------------

handlers.set(MSG.RELIABLE_REPORT, (s, body) => {
  // 18B frame body `2,4,4` — count only; layer internals stay red-line
  // (reports are conditional, not per-send ACKs).
  const rep = parseReport32118(body);
  if (rep) reports.add(rep);
  void s;
});

// --- 3003 flow-signal family (§8.21.2, R98) ---------------------------
// Six-form C→S control family (0/4/8B, keys 0/2) — game-flow signal
// semantics are behavior-level red-line. The server counts the forms
// (no reply: no reply-pair evidence exists) and keeps the connection.

const signals3003 = new Map<string, number>();

handlers.set(MSG.C2S_FLOW_SIGNAL_3003, (s, body) => {
  const key = body.length >= 4
    ? new DataView(body.buffer, body.byteOffset).getUint32(0, true)
    : -1;
  const form = body.length === 0 ? 'empty' : body.length === 4 ? `[${key}]` : `[${key}]+arg`;
  signals3003.set(form, (signals3003.get(form) ?? 0) + 1);
  void s;
});

// --- Avatar: 8036/8038 create/delete (§8.12) --------------------------

// Decoded 8036 create forms (key 2) per user — feeds the 6017 avatar
// quad with real values (R99: position/type/height slots).
const avatarForms = new Map<number, AvatarForm8036>();

handlers.set(MSG.C2S_CREATE_AVATAR_REQ, (s, body) => {
  // 8036 five-form family (§8.12.1): keys 0/1/2/3/5, lengths 24/34/
  // 73/4/20. The key-2 create form carries the avatar config.
  const form = parseAvatarForm8036(body);
  const data = parseAvatarReq8036(body);
  if (!form || !data) {
    // 8037 case 2: [dw 2][dw result] — −1 = generic error
    s.sendMsg(MSG.S2C_CREATE_AVATAR_RES, encodeAvatarRes8037(-1));
    return;
  }
  avatars.put(s.userId ?? 0, data);
  if (form.key === 2) {
    avatarForms.set(s.userId ?? 0, form);
    // btUserSex derives from charactertype (1-3 male, 4-5 female;
    // creation-normal.md T_INFO_DATA_062-064/139/140) — real linkage.
    const gender = form.charactertype >= 4 ? 1 : 0;
    db.query('UPDATE users SET gender = ?1 WHERE account_id = ?2').run(
      gender,
      s.userId ?? 0,
    );
  }
  // 8037 case 2: result 1 = success (button_character_top_create UI).
  s.sendMsg(MSG.S2C_CREATE_AVATAR_RES, encodeAvatarRes8037(1));
});

handlers.set(MSG.C2S_FS_AVATAR_DELETE_REQ, (s, body) => {
  avatars.delete(s.userId ?? 0);
  // 8039: 3×dw form (4×3 receive trace).
  s.sendMsg(MSG.S2C_FS_AVATAR_DELETE_RES, encodeAvatarDelRes8039(0));
  void body;
});

// --- 8043 state blocks (§8.22) — parse + store, no response ----------

const state8043 = new State8043Store();

handlers.set(MSG.C2S_STATE_8043, (s, body) => {
  const parsed = parse8043(body);
  if (!parsed || s.userId == null) return;
  state8043.put(s.userId, parsed);
});

// --- Invite: 4003 parse → 3012 relay (§8.11) --------------------------

handlers.set(MSG.C2S_INVITE_USER, (s, body) => {
  // 4003 (19B): [dw kind][15B target name] — relay 3012 form 2 to the
  // target's session when online (sender + roomID semantics align).
  const inv = parseInvite4003(body);
  if (!inv) return;
  const sender = s.userId != null ? accountName(s.userId) : 'anon'; // real DB name
  const msg = encodeInvite3012Form2(0, sender, 0);
  for (const other of sessions.values()) {
    if (other.state === 'authed' && accountName(other.userId ?? -1) === inv.target) {
      other.sendMsg(MSG.S2C_INVITE_USER, msg);
    }
  }
});

// --- 6030 room-user-state broadcast (§8.18) ---------------------------

function accountName(userId: number): string {
  const row = db
    .query('SELECT login_id FROM accounts WHERE id = ?1')
    .get(userId) as { login_id: string } | null;
  return row?.login_id ?? `u${userId}`;
}

function roomUserEntries(room: { members: number[]; teams?: Map<number, number> }): Entry6030[] {
  return room.members.map((uid) => ({
    name: accountName(uid), // real account name (no zero-fill)
    flags: [1, 2] as [number, number], // behavior-level documented proxy
    // head4 = R+716/R+20/隊 R+16/R+32 (room-roster.md 6030 map): the team
    // slot is real (6020 tracking); the rest stay documented proxies.
    head4: [1, 0, room.teams?.get(uid) ?? 0, 0],
    mid1: 0,
    // Equipment/item semantics are red-lined (§8.5) — zeros here mean
    // "no decoded values", which is the truthful state.
    equip14: new Array(14).fill(0),
    tail5: [0, 0, 0, 0, 0],
    items: [],
    final: 0,
  }));
}

function broadcastRoomUserState(room: { id: number; members: number[] }): void {
  const frame = encode6030(roomUserEntries(room));
  for (const other of sessions.values()) {
    if (other.state === 'authed' && room.members.includes(other.userId ?? -1)) {
      other.sendMsg(MSG.S2C_ROOM_USER_STATE, frame);
    }
  }
}

// --- Chat: 5001 parse → 5002 broadcast (§8.9 twin wire) ---------------

handlers.set(MSG.C2S_CHAT, (s, body) => {
  // 5001 body (sub_5E8D70): [dw src][opt 15B block][dw strlen][text+1]
  const chat = parseChat5001(body);
  if (!chat) return;
  const sender = s.userId != null ? accountName(s.userId) : 'anon'; // real DB name
  // 5002 body (sub_70C350 parse): [dw][byte][dw][15B name][dw strlen]
  // [text+1] — variant frame (sub_46AF40 dispatch on dw@0 = 3|5;
  // capture-verified slot1=1, slot2 = real sender id — no zero-fills).
  const msg = encodeChat5002(5, 1, s.userId ?? 1, sender, chat.text);
  if (chat.opt) {
    // whisper form: the 15B block carries a target name (ID-shaped —
    // behavior-level); deliver to that session only.
    let target = '';
    for (let i = 0; i < 15 && chat.opt[i]; i++) {
      target += String.fromCharCode(chat.opt[i]!);
    }
    for (const other of sessions.values()) {
      if (other.state === 'authed' && accountName(other.userId ?? -1) === target) {
        other.sendMsg(MSG.S2C_CHAT, msg);
      }
    }
    return;
  }
  for (const other of sessions.values()) {
    if (other.state === 'authed') other.sendMsg(MSG.S2C_CHAT, msg);
  }
});

// --- gameid rename flow (R105: 8100→8101, 8102→8103, 8104→8105) -------

/** Session's users row (seeded at usercert; game_id starts as the login id). */
function sessionUser(s: Session): { id: number; game_id: string } | null {
  return db
    .query('SELECT id, game_id FROM users WHERE account_id = ?1')
    .get(s.userId ?? -1) as { id: number; game_id: string } | null;
}

handlers.set(MSG.C2S_REQ_GAMEID, (s, body) => {
  // Empty request (build @L544484) -> 8101 kind1 with the session's
  // gameid row (id/name); kind0 when no row exists. A/B stay opaque 0
  // (their semantics are not established — game-semantics red line).
  void body;
  const row = sessionUser(s);
  if (!row) {
    s.sendMsg(MSG.S2C_GAMEID_INFO, encodeGameidNone());
    return;
  }
  s.sendMsg(MSG.S2C_GAMEID_INFO, encodeGameidInfo(0, row.id, dbToBytes(row.game_id)));
});

handlers.set(MSG.C2S_REQ_RENAME_GAMEID, (s, body) => {
  // [dw id][cp15 name] -> 8103 [dw result] 1 ok / 0 taken / -1 rules
  // (T_MSG_CHAR_012「暱稱已被使用」/ T_MSG_CHAR_013「限英文、數字、中文」).
  const req = parseNameRequest(body);
  const row = sessionUser(s);
  const result = req && row && req.id === row.id ? renameGameid(db, req.id, req.name) : 0;
  s.sendMsg(MSG.S2C_RENAME_GAMEID_RES, encodeRenameResult(result));
});

handlers.set(MSG.C2S_REQ_CHANGE_GAMEID, (s, body) => {
  // [dw id][cp15 name] -> 8105 [b result] 1 ok / 0 fail (T_MSG_CHAR_020
  // family: no -1 case; rules failures collapse to fail).
  const req = parseNameRequest(body);
  const row = sessionUser(s);
  const result = req && row && req.id === row.id ? renameGameid(db, req.id, req.name) : 0;
  s.sendMsg(MSG.S2C_CHANGE_GAMEID_RES, encodeChangeResult(result === 1 ? 1 : 0));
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
          if (s.userId != null) rooms.leaveAll(s.userId); // disconnect cleanup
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
