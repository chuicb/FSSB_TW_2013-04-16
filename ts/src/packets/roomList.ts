/**
 * Packet 3002 - the room list (server -> client).
 *
 * Handler `sub_709E00`, reached from the lobby dispatcher `sub_6F4690` at
 * case 0xBB8 (0x6F4B29 `call sub_709E00`).
 *
 * The payload is a header plus a discriminant, and the discriminant picks
 * between four completely different bodies:
 *
 *   off  size  meaning
 *     0    4   mode   inner selector, used only when kind == 0
 *     4    4   kind   outer selector: 0 channel, 1/2 room, 3 delete, 4 refresh
 *
 * kind 0 - channel list
 *     8    4   sub    0..3, drives this+648 (the view state)
 *    12    4   field  -> this+572, suppressed for view 2 and view 10
 *
 * ★ Always emit 16 bytes.  The handler does NOT check the payload length: if
 *   you send only 12 for a view that does read the field, it copies garbage
 *   from whatever follows and stores it at this+572 with no error anywhere.
 *   Verified by running sub_709E00 with both lengths - see
 *   analysis/verify_3002_len.py.  The 12-byte form is legal (it is what the
 *   client accepts for views 2/10) but never necessary.
 *
 * kind 1/2 - rooms
 *     8    4   echo dword, v109[0], ignored
 *    12   33   name          NUL padded
 *    45   17   password      NUL padded
 *    62    4   roomId        the key the list is sorted/compared by
 *    66    4   n             item count, also v109's "field_15"
 *    70    4   field16
 *    74    4   field17
 *    78    4   field42
 *    82    1   field39       low byte only
 *    83    4   field40
 *    87    4   field41
 *    91    4   field19
 *    95    2   field18 low
 *    97    2   field18 high
 *    99  10n   entries: u32 + u16 + u32
 *
 * Total 99 + 10n.
 *
 * ★ The wire order is the order the parser READS (4,33,17,4,4,4,4,4,1,4,4,4,
 *   2,2), which is not the order of the v109 offsets: field42 lives at
 *   v109+168 but travels at 78, and there are 2 bytes of padding between the
 *   17-byte password and roomId.  Deriving offsets by summing field widths
 *   silently produces a wrong table - see analysis/verify_3002_rooms.py,
 *   which runs the real machine code and pins all 14 fields.
 *
 * kind 3 - delete one room by id, 12 bytes
 * kind 4 - payloadless view refresh, 8 bytes
 *
 * 3002 is not fire-and-forget: the handler's tail calls sub_709BA0 with the
 * parsed `mode`, which sends packet 3450 carrying one byte, (mode + 1) & 0xFF.
 */

export const ID = 3002;
export const ACK_ID = 3450;
export const ACK_SIZE = 1;

export const KIND_CHANNEL = 0;
export const KIND_ROOM = 1;      // and 2
export const KIND_DELETE = 3;
export const KIND_RESTORE = 4;

export const NAME_LEN = 33;
export const PASSWORD_LEN = 17;
/** Fixed part of a kind-1/2 payload: 8 header + 91 field block. */
export const ROOM_FIXED = 99;
export const ROOM_ENTRY_SIZE = 10;
/** Always emit this.  See the note above about silent field corruption. */
export const CHANNEL_SIZE = 16;
/**
 * Views 2 and 10 do not read the field dword, so a 12-byte payload is accepted
 * for them.  Nothing requires it - prefer CHANNEL_SIZE.
 */
export const CHANNEL_SIZE_SHORT = 12;
export const DELETE_SIZE = 12;
export const REFRESH_SIZE = 8;

/** View state per mode, index = sub, as stored at this+648. */
const VIEW: Readonly<Record<number, readonly number[]>> = {
  0: [1, 2, 3, 4],
  1: [9, 10, 11, 12],
};

/** View states whose handler skips the trailing field dword. */
const VIEW_WITHOUT_FIELD: ReadonlySet<number> = new Set([2, 10]);

// ---------------------------------------------------------------- types

export interface ChannelList {
  readonly type: 'channel';
  readonly mode: number;
  readonly sub: number;
  readonly field: number;
}

export interface RoomItem {
  readonly a: number;
  readonly b: number;
  readonly c: number;
}

export interface RoomEntry {
  readonly roomId: number;
  readonly name: string;
  readonly password: string;
  readonly items: readonly RoomItem[];
  readonly field15?: number;
  readonly field16?: number;
  readonly field17?: number;
  readonly field42?: number;
  readonly field39?: number;
  readonly field40?: number;
  readonly field41?: number;
  readonly field19?: number;
  readonly field18Lo?: number;
  readonly field18Hi?: number;
}

export interface RoomList {
  readonly type: 'rooms';
  readonly kind: number;
  readonly rooms: readonly RoomEntry[];
}

export interface RoomRemoval {
  readonly type: 'delete';
  readonly roomId: number;
}

export interface ViewRefresh {
  readonly type: 'refresh';
}

export type Payload3002 = ChannelList | RoomList | RoomRemoval | ViewRefresh;

// ---------------------------------------------------------------- encoding

/**
 * BIG5/byte-string encode into a fixed-width NUL-padded field.
 *
 * The caller supplies an already byte-safe string; converting a JS string to
 * BIG5 needs a table we do not ship, so the login path decodes inbound names
 * to latin1 and the tests use ASCII.
 */
function encodeField(text: string, width: number): Uint8Array {
  const out = new Uint8Array(width);
  const raw = Buffer.from(text, 'latin1');
  out.set(raw.subarray(0, Math.min(raw.length, width - 1)), 0);
  return out;
}

function decodeField(buf: Uint8Array, off: number, width: number): string {
  let end = off;
  const limit = off + width;
  while (end < limit && buf[end] !== 0) end++;
  return Buffer.from(buf.subarray(off, end)).toString('latin1');
}

/** Encode a 3002 payload. */
export function build(p: Payload3002): Uint8Array {
  switch (p.type) {
    case 'channel':
      return buildChannel(p);
    case 'delete': {
      const out = new Uint8Array(DELETE_SIZE);
      writeU32(out, 4, KIND_DELETE);
      writeU32(out, 8, p.roomId);
      return out;
    }
    case 'refresh': {
      const out = new Uint8Array(REFRESH_SIZE);
      writeU32(out, 4, KIND_RESTORE);
      return out;
    }
    case 'rooms': {
      // One room per payload.  The wire format allows a list, but the client
      // handler sorts on v109[14] and caps at ten; nothing observed in the
      // capture set uses more than one, and inventing a multi-room encoding
      // without a disassembly check would be guessing.
      if (p.rooms.length > 1) {
        throw new RangeError('3002 carries one room per payload; got ' + p.rooms.length);
      }
      return buildRoom(p.rooms[0], p.rooms.length, p.kind);
    }
  }
}

function buildChannel(p: ChannelList): Uint8Array {
  const view = VIEW[p.mode]?.[p.sub];
  if (view === undefined) {
    throw new RangeError(`no view for mode=${p.mode} sub=${p.sub}`);
  }
  // Always 16 bytes, even for views 2/10.  A 12-byte payload is tolerated
  // there, but there is no upside and one more way to be wrong.
  const out = new Uint8Array(CHANNEL_SIZE);
  writeU32(out, 0, p.mode);
  writeU32(out, 4, KIND_CHANNEL);
  writeU32(out, 8, p.sub);
  writeU32(out, 12, p.field);
  return out;
}

/** Encode a single-room kind-1/2 payload. */
export function buildRoom(room: RoomEntry | undefined, count: number, kind: number): Uint8Array {
  if (room === undefined) {
    const empty = new Uint8Array(ROOM_FIXED);
    writeU32(empty, 4, kind);
    return empty;
  }
  const n = room.field15 ?? room.items.length;
  if (n !== room.items.length) {
    throw new RangeError(
      `field15 (${n}) must equal items.length (${room.items.length}): the parser `
      + 'uses that dword to size the entry loop, so a mismatch truncates or overreads',
    );
  }
  const out = new Uint8Array(ROOM_FIXED + ROOM_ENTRY_SIZE * room.items.length);
  writeU32(out, 0, 0);
  writeU32(out, 4, kind);
  // 8: echo dword, left zero
  out.set(encodeField(room.name, NAME_LEN), 12);
  out.set(encodeField(room.password, PASSWORD_LEN), 45);
  writeU32(out, 62, room.roomId);
  writeU32(out, 66, n);
  writeU32(out, 70, room.field16 ?? 0);
  writeU32(out, 74, room.field17 ?? 0);
  writeU32(out, 78, room.field42 ?? 0);
  out[82] = (room.field39 ?? 0) & 0xff;
  writeU32(out, 83, room.field40 ?? 0);
  writeU32(out, 87, room.field41 ?? 0);
  writeU32(out, 91, room.field19 ?? 0);
  writeU16(out, 95, room.field18Lo ?? 0);
  writeU16(out, 97, room.field18Hi ?? 0);
  for (let i = 0; i < room.items.length; i++) {
    const it = room.items[i]!;
    const base = ROOM_FIXED + ROOM_ENTRY_SIZE * i;
    writeU32(out, base, it.a);
    writeU16(out, base + 4, it.b);
    writeU32(out, base + 6, it.c);
  }
  return out;
}

// ---------------------------------------------------------------- decoding

/** Decode whichever kind the payload claims, or null when malformed. */
export function parse(payload: Uint8Array): Payload3002 | null {
  if (payload.length < REFRESH_SIZE) return null;
  const mode = readU32(payload, 0);
  const kind = readU32(payload, 4);
  if (kind === KIND_CHANNEL) {
    if (payload.length !== CHANNEL_SIZE && payload.length !== CHANNEL_SIZE_SHORT) {
      return null;
    }
    return {
      type: 'channel',
      mode,
      sub: readU32(payload, 8),
      field: payload.length >= CHANNEL_SIZE ? readU32(payload, 12) : 0,
    };
  }
  if (kind === KIND_ROOM || kind === 2) return parseRoom(payload, kind);
  if (kind === KIND_DELETE) {
    if (payload.length < DELETE_SIZE) return null;
    return { type: 'delete', roomId: readU32(payload, 8) };
  }
  if (kind === KIND_RESTORE) return { type: 'refresh' };
  return null;
}

function parseRoom(payload: Uint8Array, kind: number): RoomList | null {
  if (payload.length < ROOM_FIXED) return null;
  const roomId = readU32(payload, 62);
  const n = readU32(payload, 66);
  if (payload.length < ROOM_FIXED + ROOM_ENTRY_SIZE * n) return null;
  const items: RoomItem[] = [];
  for (let i = 0; i < n; i++) {
    const base = ROOM_FIXED + ROOM_ENTRY_SIZE * i;
    items.push({
      a: readU32(payload, base),
      b: readU16(payload, base + 4),
      c: readU32(payload, base + 6),
    });
  }
  return {
    type: 'rooms',
    kind,
    rooms: [{
      roomId,
      name: decodeField(payload, 12, NAME_LEN),
      password: decodeField(payload, 45, PASSWORD_LEN),
      items,
      field15: n,
      field16: readU32(payload, 70),
      field17: readU32(payload, 74),
      field42: readU32(payload, 78),
      field39: payload[82]!,
      field40: readU32(payload, 83),
      field41: readU32(payload, 87),
      field19: readU32(payload, 91),
      field18Lo: readU16(payload, 95),
      field18Hi: readU16(payload, 97),
    }],
  };
}

/** The one byte packet 3450 carries for a given 3002 mode. */
export function ackPayload(mode: number): Uint8Array {
  return Uint8Array.of((mode + 1) & 0xff);
}

/** Decode a 3450 payload back to the mode it names, or null. */
export function parseAck(payload: Uint8Array): number | null {
  if (payload.length !== ACK_SIZE) return null;
  const mode = payload[0]! - 1;
  return mode === 0 || mode === 1 ? mode : null;
}

/** The view state this+648 takes for a (mode, sub) pair, or undefined. */
export function viewState(mode: number, sub: number): number | undefined {
  return VIEW[mode]?.[sub];
}

/** Whether the handler suppresses the trailing field dword for this view. */
export function viewReadsField(view: number): boolean {
  return !VIEW_WITHOUT_FIELD.has(view);
}

// ---------------------------------------------------------------- helpers

function readU32(b: Uint8Array, off: number): number {
  return (b[off]! | (b[off + 1]! << 8) | (b[off + 2]! << 16) | (b[off + 3]! << 24)) >>> 0;
}
function readU16(b: Uint8Array, off: number): number {
  return b[off]! | (b[off + 1]! << 8);
}
function writeU32(b: Uint8Array, off: number, v: number): void {
  b[off] = v & 0xff;
  b[off + 1] = (v >>> 8) & 0xff;
  b[off + 2] = (v >>> 16) & 0xff;
  b[off + 3] = (v >>> 24) & 0xff;
}
function writeU16(b: Uint8Array, off: number, v: number): void {
  b[off] = v & 0xff;
  b[off + 1] = (v >>> 8) & 0xff;
}
