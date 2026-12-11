/**
 * Lobby / channel / room handlers (Vol 10 §5, Vol 03/04 opcode contracts):
 *  6006/6007 channel list · 6205 create-popup selector (6206 response incomplete) · 6046 ready · 6044 quick-join ·
 *  6053 password · 6089 player count · 7107 join · 7101 exit · 6014 chat ·
 *  6040 map cycle · 6005/6025 start · 7303/7304 loading.
 *
 * ⚠ U5/U6 (AUDIT-server-coverage.md): several lobby opcode semantics and all
 * client-visible room-state schemas still need capture confirmation. C2S 6205
 * is only a create-popup selector; this server does not implement that flow.
 */
import { BinReader, BinWriter } from '../util/binary';
import { log } from '../log';
import type { Session } from '../net/session';
import {
  type GameState, createRoom, type RoomState,
} from '../game/state';
import { getDb } from '../db';

const CHANNEL_SLOT = 65; // i32 id + name[41] + 4×i32 + u16 port + u8 + u8

export function build6007(gs: GameState): Uint8Array {
  const chans = [...gs.channels.values()];
  const n = Math.min(chans.length, 256);
  const w = new BinWriter();
  w.i32(0);        // type: all
  w.i32(n);
  for (const c of chans) {
    w.i32(c.id);
    w.str(c.name, 41);
    w.i32(c.minLevel);
    w.i32(c.maxLevel);
    w.i32(c.users.size);
    w.i32(c.maxUsers);
    w.u16(c.port);
    w.u8(c.users.size >= c.maxUsers ? 1 : 0); // status: full
    w.u8(c.type);
  }
  const out = w.toUint8Array();
  if (out.length !== 8 + n * CHANNEL_SLOT) {
    log.warn('lobby', `6007 size ${out.length} != ${8 + n * CHANNEL_SLOT} (n=${n})`);
  }
  return out;
}

export function handle6006(s: Session, gs: GameState, p: Uint8Array): void {
  // Vol 03 specifies exactly one int32 constant zero → S2C 6007 channel list.
  if (p.length !== 4 || new BinReader(p).i32() !== 0) {
    log.warn('lobby', `${s.remote} malformed C2S 6006 (${p.length}B)`);
    return;
  }
  s.send(6007, build6007(gs));
}

export function handleChannelSelect(s: Session, _gs: GameState, p: Uint8Array): void {
  // C2S 6008 carries one int32, but its documented response is S2C 6009's
  // multi-variant join/enter schema. Do not treat it as a channel-list refresh
  // or mutate membership using a guessed interpretation of that int32.
  if (p.length !== 4) {
    log.warn('lobby', `${s.remote} malformed C2S 6008 (${p.length}B)`);
    return;
  }
  const requested = new BinReader(p).i32();
  log.warn('lobby', `${s.remote} C2S 6008 request=${requested}; S2C 6009 join schema not implemented`);
}

// ---- Rooms ----------------------------------------------------------------

export function handle6205(s: Session, p: Uint8Array): void {
  // Vol 03 proves 2-byte and 4-byte variants are selection requests for the
  // Channel -> Create Room popup. This is not a room-create or room-list query;
  // S2C 6206 needs a 16-byte fixed schema plus branch-dependent rows, so avoid
  // mutating room state or fabricating an incomplete response until those rows
  // are implemented.
  if (p.length !== 2 && p.length !== 4) {
    log.warn('lobby', `${s.remote} malformed C2S 6205 (${p.length}B)`);
    return;
  }
  const selection = p.length === 2 ? new BinReader(p).i16() : new BinReader(p).i32();
  log.warn('lobby', `${s.remote} requested create-room popup selection=${selection}; S2C 6206 builder remains unimplemented`);
}

export function handle7107(s: Session, gs: GameState, p: Uint8Array): void {
  // Vol 04 specifies exactly two int32 values. The second is retained as an
  // opaque selector until its role is proven; it is not a password field.
  if (p.length !== 8) { log.warn('lobby', `${s.remote} malformed 7107 (${p.length}B)`); return; }
  const r = new BinReader(p);
  const roomId = r.i32();
  const selector = r.i32();
  const room = gs.rooms.get(roomId);
  if (!room || room.state === 'closing') return;
  if (room.password) {
    log.warn('lobby', `${s.remote} attempted protected room ${roomId}; password exchange is not implemented`);
    return;
  }
  log.debug('lobby', `${s.remote} 7107 room=${roomId} selector=${selector}`);
  joinRoom(s, gs, room, 0);
}

export function handle6044(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 6044 club quick-join: pick first open room with space
  for (const room of gs.rooms.values()) {
    if (room.channel === (s.channel ?? 1) && room.players.size < room.maxPlayers && room.state === 'open') {
      joinRoom(s, gs, room, 0);
      return;
    }
  }
  const room = createRoom(gs, s.channel ?? 1, `Quick-${gs.nextRoomId}`, null, 0, s.account ?? 0, 6);
  joinRoom(s, gs, room, 0);
}

export function handle6046(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 6046 ready toggle (u8 ready)
  const room = currentRoom(s, gs);
  if (!room) return;
  const me = room.players.get(s.account!);
  if (!me) return;
  me.ready = p.length > 0 ? new BinReader(p).u8() !== 0 : !me.ready;
  broadcastRoomState(s, room);
}

export function handle6053(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 6053 set room password (owner only)
  const room = currentRoom(s, gs);
  if (!room || room.host !== s.account) return;
  const r = new BinReader(p);
  room.password = p.length >= 4 ? r.str(Math.min(16, p.length)) || null : null;
}

export function handle6089(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 6089 player-count query → reply with room state
  const room = currentRoom(s, gs);
  if (room) broadcastRoomState(s, room);
}

export function handle7101(s: Session, gs: GameState): void {
  // C2S 7101 exit room
  leaveRoom(s, gs);
}

export function handle6040(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 6040 map cycle → advance stageIndex, notify room
  const room = currentRoom(s, gs);
  if (!room || room.host !== s.account) return;
  room.stageIndex = room.stageIndex % 12 + 1; // 1..12 cycle
  broadcastRoomState(s, room);
}

// ---- Chat -----------------------------------------------------------------

export function handle6014(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 6014 chat send → broadcast as S2C 6014 to channel/room peers
  const db = getDb();
  if (s.account != null) {
    const ban = db.query<{ until: number }, [number, number]>('SELECT until FROM chat_bans WHERE account_id=? AND until>?')
      .get(s.account, Math.floor(Date.now() / 1000));
    if (ban) return;
  }
  const room = currentRoom(s, gs);
  const targets = room
    ? [...room.players.keys()]
    : [...(gs.channels.get(s.channel ?? 1)?.users ?? [])];
  for (const acct of targets) {
    if (acct === s.account) continue;
    const peer = sessionByAccount.get(acct);
    if (peer && !peer.closed) peer.send(6014, p);
  }
  // echo to sender
  s.send(6014, p);
}

// ---- Start / loading ------------------------------------------------------

export function handle6005(s: Session, gs: GameState): void {
  // C2S 6005 = start-game request (host, all ready) → S2C 6005 NTF + 6025 roster
  const room = currentRoom(s, gs);
  if (!room || room.host !== s.account) return;
  if (room.state !== 'open') return;
  const notReady = [...room.players.values()].find((pl) => !pl.ready && pl.account !== room.host);
  if (notReady) return;
  room.state = 'starting';
  room.gameId = makeGameId();
  const w = new BinWriter();
  w.str(room.gameId, 15);
  w.i32(room.stageIndex);
  w.i32(room.kind);
  for (const pl of room.players.values()) {
    w.str(pl.nickname, 16);
    w.i32(pl.team);
  }
  for (const pl of room.players.values()) {
    const peer = sessionByAccount.get(pl.account);
    peer?.send(6005, w.toUint8Array());
    peer?.send(6025, w.toUint8Array()); // roster (same payload; client reads mode-specific fields)
  }
  log.info('lobby', `room ${room.id} starting game ${room.gameId}`);
}

export function handle7303(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 7303 loading % (4 B) → broadcast S2C 7304 [gameID[15], i32 percent]
  const room = currentRoom(s, gs);
  if (!room) return;
  const pct = p.length >= 4 ? new BinReader(p).i32() : 100;
  const me = room.players.get(s.account!);
  if (me) { me.loadingPct = pct; me.loaded = pct >= 100; }
  const w = new BinWriter();
  w.str(room.gameId, 15);
  w.i32(pct);
  for (const pl of room.players.values()) {
    const peer = sessionByAccount.get(pl.account);
    if (peer) peer.send(7304, w.toUint8Array());
  }
}

// ---- helpers --------------------------------------------------------------

export const sessionByAccount = new Map<number, Session>();

export function registerSession(s: Session): void {
  if (s.account == null) return;
  const previous = sessionByAccount.get(s.account);
  if (previous && previous !== s && !previous.closed) previous.close();
  sessionByAccount.set(s.account, s);
}

/** Remove transient lobby references when the owning TCP session disappears. */
export function disconnectSession(s: Session, gs: GameState): void {
  const ownsAccountSession = s.account != null && sessionByAccount.get(s.account) === s;
  if (ownsAccountSession) {
    sessionByAccount.delete(s.account!);
    for (const channel of gs.channels.values()) channel.users.delete(s.account!);
  }
  // Room membership belongs to this Session instance, so stale-session cleanup
  // can remove it without disturbing a newer account-to-session mapping.
  leaveRoom(s, gs);
}

export function joinRoom(s: Session, gs: GameState, room: RoomState, team: number): void {
  if (s.account == null) return;
  leaveRoom(s, gs);
  if (room.players.size >= room.maxPlayers) return;
  const char = getDb().query<{ nickname: string }, [number]>(
    'SELECT nickname FROM characters WHERE account_id=? ORDER BY id LIMIT 1',
  ).get(s.account);
  room.players.set(s.account, {
    account: s.account,
    character: s.character ?? 0,
    team: room.players.size % 2,
    ready: false, loaded: false, loadingPct: 0,
    nickname: char?.nickname ?? `P${s.account}`,
  });
  s.room = room.id;
  broadcastRoomState(s, room);
}

export function leaveRoom(s: Session, gs: GameState): void {
  if (s.room == null || s.account == null) return;
  const room = gs.rooms.get(s.room);
  s.room = null;
  if (!room) return;
  room.players.delete(s.account);
  if (room.players.size === 0) {
    gs.rooms.delete(room.id);
    log.info('lobby', `room ${room.id} removed (empty)`);
  } else {
    if (room.host === s.account) room.host = [...room.players.keys()][0];
    broadcastRoomState(s, room);
  }
}

function currentRoom(s: Session, gs: GameState): RoomState | null {
  return s.room != null ? gs.rooms.get(s.room) ?? null : null;
}

function broadcastRoomState(_s: Session, room: RoomState): void {
  const w = new BinWriter();
  w.i32(room.players.size);
  for (const pl of room.players.values()) {
    w.str(pl.nickname, 16);
    w.i32(pl.team);
    w.u8(pl.ready ? 1 : 0);
    w.u8(pl.account === room.host ? 1 : 0);
  }
  w.i32(room.stageIndex);
  w.str(room.gameId, 15);
  const payload = w.toUint8Array();
  for (const acct of room.players.keys()) {
    sessionByAccount.get(acct)?.send(6047, payload); // room state notice (6047 = state sync)
  }
}

function makeGameId(): string {
  const b = new Uint8Array(7);
  crypto.getRandomValues(b);
  return [...b].map((x) => x.toString(16).padStart(2, '0')).join('').slice(0, 14);
}
