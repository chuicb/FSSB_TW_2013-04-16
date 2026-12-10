/**
 * `CPacketComposer` / `CPacketDecomposer` — the 5-byte inner P2P frame.
 * Vol 01 §3.2 / §3.2.1 (0x00C6EE80 / 0x00C6EF10 / 0x00C6F4C0 seal):
 *   [u8 checksum][u16 opcode LE][u16 payloadLen LE][payload]
 * checksum = sum(frame[1 .. 5+payloadLen)) & 0xFF  (opcode + len + payload)
 * Bounds: total frame in [5, 16384] (payload <= 16379); shorter/longer reject.
 */

export function compose(op: number, payload: Uint8Array): Uint8Array {
  if (payload.length > 16379) throw new Error(`P2P payload too large: ${payload.length}`);
  const out = new Uint8Array(5 + payload.length);
  const dv = new DataView(out.buffer);
  dv.setUint16(1, op, true);
  dv.setUint16(3, payload.length, true);
  out.set(payload, 5);
  let sum = 0;
  for (let i = 1; i < out.length; i++) sum = (sum + out[i]) & 0xff;
  out[0] = sum;
  return out;
}

/** Returns [opcode, payload] or null when the frame is rejected (sub_C6EF10 rules). */
export function decompose(datagram: Uint8Array): [number, Uint8Array] | null {
  if (datagram.length > 0x4000 || datagram.length < 5) return null;
  const dv = new DataView(datagram.buffer, datagram.byteOffset, datagram.length);
  const plen = dv.getUint16(3, true);
  if (5 + plen > datagram.length) return null;
  let sum = 0;
  for (let i = 1; i < 5 + plen; i++) sum = (sum + datagram[i]) & 0xff;
  if (sum !== datagram[0]) return null;
  return [dv.getUint16(1, true), datagram.subarray(5, 5 + plen)];
}
