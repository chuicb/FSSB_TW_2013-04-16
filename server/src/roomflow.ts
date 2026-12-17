/**
 * Room-flow result bodies — 3006/3008 mechanical layouts
 * (packet-layout-audit.md §8.7):
 *
 *   3006 S2C_CREATE_ROOM_RESULT: dw kind@0 (0/1); dw slot@4;
 *        dw ErrorCode@8 (switch −20/−21/−31; success = kind 1 ∧ code 0)
 *   3008 S2C_JOIN_ROOM_RESULT:   dw mode@0 (0/1); dw seat@4 (−1 sentinel);
 *        dw flag@8; dw ErrorCode@12 (switch −1/−2/−5/−6/−20/−21/−31)
 *
 * The documented RoomInfo full segment has no explicit read in the
 * current binary's handler (helper-mediated or dropped) — red line, not
 * emitted. Behavior-level slot choices are server policy; slot semantics
 * stay open.
 */

export function encodeCreateRoomResult(kind: number, slot: number, errorCode: number): Uint8Array {
  const body = new Uint8Array(12);
  const view = new DataView(body.buffer);
  view.setUint32(0, kind >>> 0, true);
  view.setUint32(4, slot >>> 0, true);
  view.setUint32(8, errorCode >>> 0, true);
  return body;
}

export function encodeJoinRoomResult(
  mode: number,
  seat: number,
  flag: number,
  errorCode: number,
): Uint8Array {
  const body = new Uint8Array(16);
  const view = new DataView(body.buffer);
  view.setUint32(0, mode >>> 0, true);
  view.setUint32(4, seat >>> 0, true); // −1 sentinel passes as 0xFFFFFFFF
  view.setUint32(8, flag >>> 0, true);
  view.setUint32(12, errorCode >>> 0, true);
  return body;
}

/** 6025 Process_StartGame result (R101, sub_AAB840 "Process_StartGame
 * ErrCode"): [dw ErrorCode] — 0 = success (the != null branch skips the
 * error popup), −1 -> T_MSG_NET_012, −2 -> T_MSG_NET_025. */
export function encodeStartGameRes6025(errorCode: number): Uint8Array {
  const body = new Uint8Array(4);
  new DataView(body.buffer).setUint32(0, errorCode >>> 0, true);
  return body;
}

export interface Room {
  id: number;
  name: string;
  hostUserId: number;
  members: number[];
  password?: string; // 6054 room-password (§8.23)
  /** Per-member team slot (6020 change -> 6017 op-2, room-roster.md
   * iTeamID -> R+16). Default 0 until a change request arrives. */
  teams: Map<number, number>;
  /** Per-member ready flag (15301 toggle -> 6017 R+704 status slot,
   * room-ready.md 準備判斷). Default false. */
  ready: Map<number, boolean>;
}

export class RoomState {
  private rooms = new Map<number, Room>();
  private nextId = 1;

  create(name: string, hostUserId: number, password?: string): Room {
    const room: Room = {
      id: this.nextId++,
      name,
      hostUserId,
      members: [hostUserId],
      password,
      teams: new Map(),
      ready: new Map(),
    };
    this.rooms.set(room.id, room);
    return room;
  }

  join(id: number, userId: number): Room | null {
    const room = this.rooms.get(id);
    if (!room) return null;
    if (!room.members.includes(userId)) room.members.push(userId);
    return room;
  }

  /** Remove a user from every room; drop rooms that lose their host. */
  leaveAll(userId: number): number[] {
    const left: number[] = [];
    for (const [id, room] of this.rooms) {
      const idx = room.members.indexOf(userId);
      if (idx === -1) continue;
      room.members.splice(idx, 1);
      left.push(id);
      if (room.members.length === 0 || room.hostUserId === userId) {
        this.rooms.delete(id);
      }
    }
    return left;
  }

  list(): Room[] {
    return [...this.rooms.values()];
  }

  get(id: number): Room | undefined {
    return this.rooms.get(id);
  }

  /** First room containing userId (6029 room-user-state request context). */
  findUserRoom(userId: number): Room | undefined {
    for (const room of this.rooms.values()) {
      if (room.members.includes(userId)) return room;
    }
    return undefined;
  }

  /** 6020 team change: newTeam = 1 - current on the client (room.md). */
  setTeam(room: Room, userId: number, team: number): void {
    room.teams.set(userId, team);
  }

  teamOf(room: Room, userId: number): number {
    return room.teams.get(userId) ?? 0;
  }

  /** 15301 ready toggle (empty body — the wire cannot distinguish
   * ready vs cancel, so the server toggles, room.md 準備、開始與取消). */
  toggleReady(room: Room, userId: number): boolean {
    const next = !(room.ready.get(userId) ?? false);
    room.ready.set(userId, next);
    return next;
  }
}
