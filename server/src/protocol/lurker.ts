/**
 * Lurker UDP outer envelopes & FSGameStartProcessMgr probes.
 *
 * D1 direct-peer header — byte-exact from Vol 10 §6.2 (30-B datagram for P2P 1001):
 *   +0x00 u8  0xD1            +0x01 u8  reliableFlag
 *   +0x02 u16 seqNum          +0x04 u16 peerFromId
 *   +0x06 u16 ackSeq          +0x08 u32 timestamp (timeGetTime ms)
 *   +0x0C u16 outerLen (= 5 + payload)   +0x0E u16 reserved 0
 *   +0x10 ... inner composer frame
 *
 * D2 relay header — see AUDIT-server-coverage.md D2-1: the volumes state only
 * "`20`-byte outer header + u32 srcOrDstUserKey" (Vol 01 §3.1) while Vol 08 §1.1
 * calls every Lurker header 16 B. The relay therefore forwards D2 datagrams
 * VERBATIM (the safe rule of Vol 01 §3.3.1) and keys sessions by source address.
 *
 * Probes (Vol 08 §1.2): 0x30 STUN 27B, 0x31 hole-punch 24B, 0x61 bench 200B,
 * 0x35 relay ticket 45B TX / 3+B RX.
 */

export const D1_HEADER_LEN = 16;

export interface D1Header {
  reliable: number;
  seq: number;
  peerFromId: number;
  ackSeq: number;
  timestamp: number;
  outerLen: number;
}

export function parseD1(dgram: Uint8Array): { hdr: D1Header; inner: Uint8Array } | null {
  if (dgram.length < D1_HEADER_LEN || dgram[0] !== 0xd1) return null;
  const dv = new DataView(dgram.buffer, dgram.byteOffset, dgram.length);
  const hdr: D1Header = {
    reliable: dgram[1],
    seq: dv.getUint16(2, true),
    peerFromId: dv.getUint16(4, true),
    ackSeq: dv.getUint16(6, true),
    timestamp: dv.getUint32(8, true),
    outerLen: dv.getUint16(12, true),
  };
  return { hdr, inner: dgram.subarray(D1_HEADER_LEN) };
}

export function buildD1(hdr: Partial<D1Header>, inner: Uint8Array): Uint8Array {
  const out = new Uint8Array(D1_HEADER_LEN + inner.length);
  const dv = new DataView(out.buffer);
  out[0] = 0xd1;
  out[1] = hdr.reliable ?? 1;
  dv.setUint16(2, hdr.seq ?? 0, true);
  dv.setUint16(4, hdr.peerFromId ?? 0, true);
  dv.setUint16(6, hdr.ackSeq ?? 0, true);
  dv.setUint32(8, hdr.timestamp ?? Date.now() >>> 0, true);
  dv.setUint16(12, inner.length, true); // outerLen = 5 B inner header + payload (14 for P2P 1001)
  dv.setUint16(14, 0, true);
  out.set(inner, D1_HEADER_LEN);
  return out;
}

export interface Probe0x30 {
  token: number;
  tick: number;
  echoParam?: number;
  gameID?: string;
}

/** Echo reply payload for a 27-B TW STUN probe: [0x30, token, echoedTick, externalIP[16], externalPort]. */
export function buildStunEcho(token: number, tick: number, externalIP: string, externalPort: number): Uint8Array {
  const out = new Uint8Array(27);
  const dv = new DataView(out.buffer);
  out[0] = 0x30;
  dv.setUint32(1, token >>> 0, true);
  dv.setUint32(5, tick >>> 0, true);
  const ip = new TextEncoder().encode(externalIP);
  out.set(ip.subarray(0, 15), 9);
  dv.setUint16(25, externalPort & 0xffff, true);
  return out;
}

/** Relay ticket reply: [u8 0x35, u16 assignedPort]. */
export function buildRelayTicketReply(port: number): Uint8Array {
  const out = new Uint8Array(3);
  out[0] = 0x35;
  out[1] = port & 0xff;
  out[2] = (port >>> 8) & 0xff;
  return out;
}
