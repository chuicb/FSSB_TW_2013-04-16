/**
 * The game packet layer: 5-byte header + payload.
 *
 * Verified against the real composer (sub_C6F480/sub_C6F4C0) and decomposer
 * (sub_C6EF10); see analysis/verify_game_packet.py.
 *
 *   [0]     checksum   = sum(bytes[1 .. payloadLen+4]) & 0xFF
 *   [1..2]  packet id  = LE u16, the dispatcher key
 *   [3..4]  payloadLen = LE u16
 *   [5..]   payload
 *
 * Note on validation: the real client only checks `payloadLen <= 0x4000` and
 * then sums `bytes[1 .. payloadLen+4]`, so a packet that claims a huge length
 * while being physically short makes it read past the buffer
 * (analysis/02 §2.1.1).  We reject such packets instead of reproducing the
 * overread, and we never emit a length that disagrees with the body.
 */

export const MAX_PACKET = 0x4000;
export const HEADER_LEN = 5;

export interface GamePacket {
  readonly id: number;
  readonly payload: Uint8Array;
}

/** Sum of every byte, mod 256. */
function checksum(buf: Uint8Array): number {
  let s = 0;
  for (let i = 0; i < buf.length; i++) s = (s + buf[i]!) & 0xff;
  return s;
}

/** Assemble the 5-byte header + payload. */
export function buildGamePacket(id: number, payload: Uint8Array = new Uint8Array(0)): Uint8Array {
  if (payload.length + HEADER_LEN > MAX_PACKET) {
    throw new RangeError(`payload too long: ${payload.length}`);
  }
  const out = new Uint8Array(HEADER_LEN + payload.length);
  out[1] = id & 0xff;
  out[2] = (id >> 8) & 0xff;
  out[3] = payload.length & 0xff;
  out[4] = (payload.length >> 8) & 0xff;
  out.set(payload, HEADER_LEN);
  out[0] = checksum(out.subarray(1));
  return out;
}

/**
 * Validate and split a game packet, or return null when malformed.
 *
 * The declared length must match the bytes actually present.  This is
 * stricter than the client, on purpose: a mismatch means the frame stream is
 * out of sync, and guessing would turn one bad frame into a cascade.
 */
export function parseGamePacket(buf: Uint8Array): GamePacket | null {
  if (buf.length < HEADER_LEN) return null;
  const want = buf[3]! | (buf[4]! << 8);
  if (buf.length !== want + HEADER_LEN) return null;
  if (checksum(buf.subarray(1)) !== buf[0]) return null;
  return { id: buf[1]! | (buf[2]! << 8), payload: buf.slice(HEADER_LEN) };
}
