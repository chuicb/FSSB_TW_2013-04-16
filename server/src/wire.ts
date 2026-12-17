/**
 * TCP wire codec — byte-exact port of tools/audit/packet_wire.py (TCPWire),
 * which is itself pinned to the audited client's CTCPPacketCoder
 * (InitializeInstance sub_C73070 / EncodePacket sub_C78BA0 / DecodePacket
 * sub_C78740) and the mirror old_sourcefile/CTCPPacketCoder.cpp.
 *
 * One connection's codec state: shared key material, per-stream counters
 * and stream keys. c-stream = client→server (c1..c4), s-stream =
 * server→client (s1..s4). Each stream carries one tag counter at each end;
 * encode_c/decode_c share the c-stream schedule in lockstep.
 *
 * Verified vector (tests/wire.test.ts):
 *   new TCPWire(0x12345678, 0x9abcdef0).encodeC(1003, [1,2,3])
 *     === cdfa888c11881212101312
 */

const MASK32 = 0xffffffff;
const U8 = 0xff;
const U16 = 0xffff;

/** GenKey constant: key = ROTR32(s1 ^ s_key, 7) with s1 = 1942215. */
const S1 = 1942215;
const S3N = 25;
const S4N = 7;

/** Handshake key masks (pinned in binary: *a1 = 1161474809, *a2 = 394193426). */
export const MASK_SKEY = 0x453ab2f9;
export const MASK_CKEY = 0x177eea12;

type Keys = [number, number, number, number];
type Inc = [number, number, number, number];

function u32(n: number): number {
  return n >>> 0;
}

export type DecodeResult =
  | { status: 'ok'; cmd: number; body: Uint8Array }
  | { status: 'short' }
  | { status: 'badtag'; seq: number };

export class TCPWire {
  sKey: number;
  cKey: number;
  csKey: number;
  private c1: number;
  private c2: number;
  private c3: number;
  private c4: number;
  private s1: number;
  private s2: number;
  private s3: number;
  private s4: number;
  /** Body XOR rolling key (GenKey result). */
  key: number;
  private cInit: number;
  private sInit: number;
  private cSend: number;
  private cRecv: number;
  private sSend: number;
  private sRecv: number;
  private cInc: Inc = [5, 1, 9, 1023];
  private sInc: Inc = [31, 12, 3, 11];

  constructor(skey: number, ckey: number) {
    this.sKey = u32(skey);
    this.cKey = u32(ckey);
    this.csKey = u32(this.cKey ^ this.sKey);
    const cTag0 = u32(this.csKey ^ 0xaaaaaaaa);
    const sTag0 = u32(this.csKey ^ 0x55555555);
    this.c1 = (cTag0 >>> 5) & U8;
    this.c2 = (cTag0 >>> 9) & U16;
    this.c3 = (cTag0 >>> 17) & U8;
    this.c4 = u32((cTag0 << 11) | (this.cKey >>> 21));
    this.s1 = (sTag0 >>> 3) & U8;
    this.s2 = (sTag0 >>> 7) & U16;
    this.s3 = (sTag0 >>> 2) & U8;
    this.s4 = u32((sTag0 << 27) | (this.sKey >>> 5));
    const mixed = u32(S1 ^ this.sKey);
    this.key = u32((mixed >>> S4N) | (mixed << S3N));
    this.cInit = u32((this.csKey & 0xfff) ^ 0xccc);
    this.sInit = this.csKey & 0xfff;
    this.cSend = this.cRecv = this.cInit;
    this.sSend = this.sRecv = this.sInit;
  }

  // --- body XOR and per-packet evolution ------------------------------

  private static xbody(data: Uint8Array, k: Keys): Uint8Array {
    const [k1, k2, k3, k4] = k;
    const body = new Uint8Array(data);
    const view = new DataView(body.buffer, body.byteOffset, body.byteLength);
    const n = body.length;
    let i = 0;
    while (n - i >= 8) {
      view.setUint32(i, view.getUint32(i, true) ^ k4, true);
      view.setUint32(i + 4, view.getUint32(i + 4, true) ^ k4, true);
      i += 8;
    }
    if (n - i >= 4) {
      view.setUint32(i, view.getUint32(i, true) ^ k4, true);
      i += 4;
    }
    const left = n - i;
    if (left === 3) {
      view.setUint16(i, view.getUint16(i, true) ^ k2, true);
      body[i + 2] = body[i + 2]! ^ (k3 & U8);
    } else if (left === 2) {
      view.setUint16(i, view.getUint16(i, true) ^ k2, true);
    } else if (left === 1) {
      body[i] = body[i]! ^ (k1 & U8);
    }
    return body;
  }

  private static evolve(keys: Keys, inc: Inc): void {
    const masks = [U8, U16, U8, MASK32];
    for (let i = 0; i < 4; i++) {
      keys[i] = u32(keys[i]! + inc[i]!) & masks[i]!;
      inc[i] = u32(inc[i]! + 1) & masks[i]!;
    }
  }

  private evolveC(): void {
    const keys: Keys = [this.c1, this.c2, this.c3, this.c4];
    TCPWire.evolve(keys, this.cInc);
    [this.c1, this.c2, this.c3, this.c4] = keys;
  }

  private evolveS(): void {
    const keys: Keys = [this.s1, this.s2, this.s3, this.s4];
    TCPWire.evolve(keys, this.sInc);
    [this.s1, this.s2, this.s3, this.s4] = keys;
  }

  // --- c-stream (client → server) ------------------------------------

  /** Client-side encoder (the audited client's EncodePacket c-path). */
  encodeC(cmd: number, body: Uint8Array = new Uint8Array(0)): Uint8Array {
    this.cSend = u32(this.cSend + 1);
    const t = u32(this.cSend ^ this.csKey);
    const tb = new Uint8Array(4);
    new DataView(tb.buffer).setUint32(0, t, true);
    const frame = new Uint8Array(8 + body.length);
    const fv = new DataView(frame.buffer);
    fv.setUint16(4, cmd & U16, true);
    fv.setUint16(6, body.length & U16, true);
    frame.set(body, 8);
    fv.setUint16(4, fv.getUint16(4, true) ^ this.c2, true);
    fv.setUint16(6, fv.getUint16(6, true) ^ this.c2, true);
    const wire = new Uint8Array(8 + body.length);
    wire[0] = tb[0]!;
    wire[1] = frame[4]!;
    wire[2] = tb[2]!;
    wire[3] = tb[1]!;
    wire[4] = frame[7]!;
    wire[5] = tb[3]!;
    wire[6] = frame[5]!;
    wire[7] = frame[6]!;
    wire.set(TCPWire.xbody(body, [this.c1, this.c2, this.c3, this.c4]), 8);
    this.evolveC();
    return wire;
  }

  /** Server-side decoder for the c-stream (DecodePacket mirror). */
  decodeC(wire: Uint8Array): DecodeResult {
    if (wire.length < 8) return { status: 'short' };
    const length = ((wire[7]! | (wire[4]! << 8)) ^ this.c2) & U16;
    if (length > wire.length - 8) return { status: 'short' };
    const seq = u32(
      wire[0]! | (wire[3]! << 8) | (wire[2]! << 16) | (wire[5]! << 24),
    );
    this.cRecv = u32(this.cRecv + 1);
    if (this.cRecv !== u32(seq ^ this.csKey)) return { status: 'badtag', seq };
    const cmd = ((wire[1]! | (wire[6]! << 8)) ^ this.c2) & U16;
    const plain = TCPWire.xbody(
      wire.subarray(8, 8 + length),
      [this.c1, this.c2, this.c3, this.c4],
    );
    this.evolveC();
    return { status: 'ok', cmd, body: plain };
  }

  // --- s-stream (server → client) ------------------------------------

  /** Server-side encoder (EncodePacket s-path). */
  encodeS(cmd: number, body: Uint8Array = new Uint8Array(0)): Uint8Array {
    this.sSend = u32(this.sSend + 1);
    const t = u32(this.sSend ^ this.csKey);
    const tb = new Uint8Array(4);
    new DataView(tb.buffer).setUint32(0, t, true);
    const frame = new Uint8Array(8 + body.length);
    const fv = new DataView(frame.buffer);
    fv.setUint16(4, cmd & U16, true);
    fv.setUint16(6, body.length & U16, true);
    frame.set(body, 8);
    fv.setUint16(4, fv.getUint16(4, true) ^ this.s2, true);
    fv.setUint16(6, fv.getUint16(6, true) ^ this.s2, true);
    const wire = new Uint8Array(8 + body.length);
    wire[0] = frame[5]!;
    wire[1] = tb[2]!;
    wire[2] = frame[6]!;
    wire[3] = tb[0]!;
    wire[4] = frame[7]!;
    wire[5] = tb[3]!;
    wire[6] = frame[4]!;
    wire[7] = tb[1]!;
    wire.set(TCPWire.xbody(body, [this.s1, this.s2, this.s3, this.s4]), 8);
    this.evolveS();
    return wire;
  }

  /** Client-side decoder for the s-stream (DecodePacket + length scan). */
  decodeS(wire: Uint8Array): DecodeResult {
    if (wire.length < 8) return { status: 'short' };
    const length = ((wire[2]! | (wire[4]! << 8)) ^ this.s2) & U16;
    if (length > wire.length - 8) return { status: 'short' };
    const tag = u32(
      wire[3]! | (wire[7]! << 8) | (wire[1]! << 16) | (wire[5]! << 24),
    );
    this.sRecv = u32(this.sRecv + 1);
    if (this.sRecv !== u32(tag ^ this.csKey)) return { status: 'badtag', seq: tag };
    const cmd = ((wire[6]! | (wire[0]! << 8)) ^ this.s2) & U16;
    const plain = TCPWire.xbody(
      wire.subarray(8, 8 + length),
      [this.s1, this.s2, this.s3, this.s4],
    );
    this.evolveS();
    return { status: 'ok', cmd, body: plain };
  }
}
