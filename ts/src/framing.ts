/**
 * The two framing modes.
 *
 * Bare (handshake, plaintext), verified against real sub_C78BA0:
 *   [0..3] = 0
 *   [4..5] = num (LE u16)
 *   [6..7] = len (LE u16)
 *   [8..]  = payload
 *
 * Framed (after the key exchange): 8-byte coded header + XORed body, handled
 * by ServerCoder.
 *
 * ★ The inbound length does not live where the outbound length does.  See
 *   `inboundFrameLength` - this asymmetry is the single easiest thing to get
 *   wrong here, and it fails silently.
 */

export const BARE_HEADER_LEN = 8;

export interface Frame {
  readonly num: number;
  readonly body: Uint8Array;
}

/** Build a plaintext bare frame. */
export function encodeBare(num: number, body: Uint8Array = new Uint8Array(0)): Uint8Array {
  const out = new Uint8Array(BARE_HEADER_LEN + body.length);
  out[4] = num & 0xff;
  out[5] = (num >> 8) & 0xff;
  out[6] = body.length & 0xff;
  out[7] = (body.length >> 8) & 0xff;
  out.set(body, BARE_HEADER_LEN);
  return out;
}

/** Split one complete bare frame.  Returns null if it is short. */
export function decodeBare(buf: Uint8Array): Frame | null {
  if (buf.length < BARE_HEADER_LEN) return null;
  const num = buf[4]! | (buf[5]! << 8);
  const len = buf[6]! | (buf[7]! << 8);
  if (buf.length < BARE_HEADER_LEN + len) return null;
  return { num, body: buf.slice(BARE_HEADER_LEN, BARE_HEADER_LEN + len) };
}

/** Total bare frame length announced by an 8-byte header, or null if short. */
export function bareFrameLength(buf: Uint8Array): number | null {
  if (buf.length < BARE_HEADER_LEN) return null;
  return (buf[6]! | (buf[7]! << 8)) + BARE_HEADER_LEN;
}

/**
 * Total length of a client -> server framed packet, header included.
 *
 * C->S puts len_lo at B7 and len_hi at B4, XORed with the current key word.
 * The S->C encoder uses B2/B4 instead, and the client's GetPacketLen (sub_C78660)
 * mirrors *that* because the client only ever measures inbound frames.
 * A server therefore cannot reuse it: using B2 here would read the tag.
 *
 * Returns null if the header is not complete, -1 if the announced length is
 * implausible.
 */
export function inboundFrameLength(buf: Uint8Array, maskWord: number): number | null {
  if (buf.length < BARE_HEADER_LEN) return null;
  const len = ((buf[7]! | (buf[4]! << 8)) ^ maskWord) & 0xffff;
  if (len > 0x8000) return -1;
  return len + BARE_HEADER_LEN;
}
