/**
 * Lobby / channel / room / match in-memory state (server-authoritative).
 * Structures follow Vol 10 §5/§6 canonical schemas; persistence of results
 * goes through `db.ts`.
 */
import { log } from '../log';
import { CONFIG } from '../config';

export interface ChannelState {
  id: number;
  name: string;
  type: number;      // 0=newbie,1=normal,2=high,3=league
  minLevel: number;
  maxLevel: number;
  maxUsers: number;
  users: Set<number>; // account ids
  port: number;
}

export interface RoomPlayer {
  account: number;
  character: number;
  team: number;       // 0=A, 1=B
  ready: boolean;
  loaded: boolean;
  loadingPct: number;
  nickname: string;
}

export interface RoomState {
  id: number;
  name: string;
  channel: number;
  password: string | null;
  kind: number;        // match rule / mode (S2C 6205 field)
  stageIndex: number;  // 6040 cycle
  maxPlayers: number;
  players: Map<number, RoomPlayer>;
  state: 'open' | 'starting' | 'in-match' | 'closing';
  gameId: string;      // 15-byte game id for 7304
  host: number;        // account id of host
  scores: [number, number];
  startTime: number | null;
}

export interface GameState {
  channels: Map<number, ChannelState>;
  rooms: Map<number, RoomState>;
  nextRoomId: number;
}

export function createGameState(): GameState {
  const channels = new Map<number, ChannelState>();
  for (const def of CONFIG.channels) {
    channels.set(def.id, {
      id: def.id,
      name: def.name,
      type: def.type,
      minLevel: def.minLv,
      maxLevel: def.maxLv,
      maxUsers: def.maxUsers,
      users: new Set(),
      port: def.port,
    });
  }
  return { channels, rooms: new Map(), nextRoomId: 1 };
}

export function createRoom(gs: GameState, channel: number, name: string, password: string | null, kind: number, host: number, maxPlayers: number): RoomState {
  const id = gs.nextRoomId++;
  const room: RoomState = {
    id, name, channel, password, kind,
    stageIndex: 1, maxPlayers, players: new Map(),
    state: 'open', gameId: '', host, scores: [0, 0], startTime: null,
  };
  gs.rooms.set(id, room);
  log.info('room', `room ${id} "${name}" created on channel ${channel} by ${host}`);
  return room;
}

export function roomListPayload(gs: GameState, channel: number): Uint8Array {
  // S2C 6205-shaped list: i32 count + count × room slots (Vol 10 §6.3 conventions)
  const rooms = [...gs.rooms.values()].filter((r) => r.channel === channel && r.state !== 'closing');
  const n = Math.min(rooms.length, 256);
  const SLOT = 48;
  const out = new Uint8Array(4 + n * SLOT);
  const dv = new DataView(out.buffer);
  dv.setInt32(0, n, true);
  for (let i = 0; i < n; i++) {
    const r = rooms[i];
    const off = 4 + i * SLOT;
    dv.setInt32(off, r.id, true);
    dv.setInt32(off + 4, r.kind, true);
    dv.setInt32(off + 8, r.players.size, true);
    dv.setInt32(off + 12, r.maxPlayers, true);
    dv.setUint8(off + 16, r.password ? 1 : 0);
    dv.setUint8(off + 17, r.state === 'in-match' ? 1 : 0);
    // char name[30] at +18
    const enc = new TextEncoder().encode(r.name.slice(0, 29));
    out.set(enc, off + 18);
  }
  return out;
}
