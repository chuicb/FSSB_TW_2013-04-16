// FreeStyle (FSSB_TW_2013-04-16) TCP frame codec — reference implementation.
// Requires complete, validated frames; server/src/protocol/codec.ts adds boundary checks.
// Non-null assertions below document that precondition; they do not validate input.
// Derived from CTCPPacketCoder (sub_C73420 / sub_C73480 / sub_C78660 / sub_C78740 /
// sub_C78BA0 / sub_C78E50 / sub_C78E90) and CTCPClient (sub_C72AF0 / sub_C72330 /
// sub_C72710 / CTCPClient::ProcessCoderPacket).

export const SKEY_XOR = 0x453ab2f9; // sub_5C8D60(): *a1
export const CKEY_XOR = 0x177eea12; // sub_5C8D60(): *a2

export const OP_HELLO = 10; // C→S, plaintext, len 0
export const OP_KEYREQ = 11; // S→C, plaintext, len >= 16
export const OP_KEYREPLY = 12; // C→S, coded, len 0
export const OP_KEEPALIVE = 20000; // both directions, len 0
export const OP_SEND_FAIL = 32118; // C→S: u16 num, u32 result, u32 wsaerr

export const MAX_FRAME = 0x8000; // the client's ring buffer is 32 KiB

const u32 = (x: number): number => x >>> 0;

/** payload XOR: 8 bytes at a time with k32, then 4, then the 1/2/3 byte tail */
function xorPayload(buf: Uint8Array, k32: number, k8: number, k16: number, k8b: number): void {
  const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  const n = buf.length;
  let i = 0;
  while (n - i >= 8) {
    dv.setUint32(i, dv.getUint32(i, true) ^ k32, true);
    dv.setUint32(i + 4, dv.getUint32(i + 4, true) ^ k32, true);
    i += 8;
  }
  if (n - i >= 4) {
    dv.setUint32(i, dv.getUint32(i, true) ^ k32, true);
    i += 4;
  }
  const rem = n - i;
  if (rem === 1) buf[i] = buf[i]! ^ k8;
  else if (rem === 2) dv.setUint16(i, dv.getUint16(i, true) ^ k16, true);
  else if (rem === 3) {
    dv.setUint16(i, dv.getUint16(i, true) ^ k16, true);
    buf[i + 2] = buf[i + 2]! ^ k8b;
  }
}

export class Coder {
  readonly skey: number;
  readonly ckey: number;
  readonly M: number;
  // client → server (the client's tx keys; the server decodes with them)
  txK8: number;
  txK16: number;
  txK8b: number;
  txK32: number;
  txSeq: number;
  private txS8 = 5;
  private txS16 = 1;
  private txS8b = 9;
  private txS32 = 1023;
  // server → client (the client's rx keys; the server encodes with them)
  rxK8: number;
  rxK16: number;
  rxK8b: number;
  rxK32: number;
  rxSeq: number;
  private rxS8 = 31;
  private rxS16 = 12;
  private rxS8b = 3;
  private rxS32 = 11;

  constructor(skey: number, ckey: number) {
    this.skey = u32(skey);
    this.ckey = u32(ckey);
    const M = (this.M = u32(this.skey ^ this.ckey));
    const A = u32(M ^ 0xaaaaaaaa);
    const B = u32(M ^ 0x55555555);
    this.txK8 = (A >>> 5) & 0xff; // coder+92
    this.txK16 = (A >>> 9) & 0xffff; // coder+94
    this.txK8b = (A >>> 17) & 0xff; // coder+100
    this.txK32 = u32((this.ckey >>> 21) | (A << 11)); // coder+104
    this.rxK8 = (B >>> 3) & 0xff; // coder+116
    this.rxK16 = (B >>> 7) & 0xffff; // coder+118
    this.rxK8b = (B >>> 2) & 0xff; // coder+120
    this.rxK32 = u32((this.skey >>> 5) | (B << 27)); // coder+132
    this.rxSeq = M & 0xfff; // coder+144
    this.txSeq = (M & 0xfff) ^ 0xccc; // coder+140
  }

  private stepTx(): void {
    this.txK8 = (this.txK8 + this.txS8) & 0xff;
    this.txS8 = (this.txS8 + 1) & 0xff;
    this.txK16 = (this.txK16 + this.txS16) & 0xffff;
    this.txS16 = (this.txS16 + 1) & 0xffff;
    this.txK8b = (this.txK8b + this.txS8b) & 0xff;
    this.txS8b = (this.txS8b + 1) & 0xff;
    this.txK32 = u32(this.txK32 + this.txS32);
    this.txS32 = u32(this.txS32 + 1);
  }

  private stepRx(): void {
    this.rxK8 = (this.rxK8 + this.rxS8) & 0xff;
    this.rxS8 = (this.rxS8 + 1) & 0xff;
    this.rxK16 = (this.rxK16 + this.rxS16) & 0xffff;
    this.rxS16 = (this.rxS16 + 1) & 0xffff;
    this.rxK8b = (this.rxK8b + this.rxS8b) & 0xff;
    this.rxS8b = (this.rxS8b + 1) & 0xff;
    this.rxK32 = u32(this.rxK32 + this.rxS32);
    this.rxS32 = u32(this.rxS32 + 1);
  }

  // ---- client → server ---------------------------------------------------
  /** sub_C78BA0: the client's encoder */
  encodeFromClient(num: number, payload: Uint8Array = new Uint8Array(0)): Uint8Array {
    const n = payload.length;
    this.txSeq = u32(this.txSeq + 1);
    const tag = u32(this.txSeq ^ this.M);
    const lo = this.txK16 & 0xff;
    const hi = (this.txK16 >>> 8) & 0xff;
    const out = new Uint8Array(8 + n);
    out[0] = tag & 0xff;
    out[1] = (num & 0xff) ^ lo;
    out[2] = (tag >>> 16) & 0xff;
    out[3] = (tag >>> 8) & 0xff;
    out[4] = ((n >>> 8) & 0xff) ^ hi;
    out[5] = (tag >>> 24) & 0xff;
    out[6] = ((num >>> 8) & 0xff) ^ hi;
    out[7] = (n & 0xff) ^ lo;
    out.set(payload, 8);
    xorPayload(out.subarray(8), this.txK32, this.txK8, this.txK16, this.txK8b);
    this.stepTx();
    return out;
  }

  /** server-side peek: total frame length from the first 8 bytes of a client frame */
  peekFromClient(h: Uint8Array): number {
    const lo = this.txK16 & 0xff;
    const hi = (this.txK16 >>> 8) & 0xff;
    return ((h[7]! ^ lo) | ((h[4]! ^ hi) << 8)) + 8;
  }

  /** server side: decode one complete client frame */
  decodeFromClient(frame: Uint8Array): { num: number; payload: Uint8Array } {
    this.txSeq = u32(this.txSeq + 1);
    const tag = u32(frame[0]! | (frame[3]! << 8) | (frame[2]! << 16) | (frame[5]! << 24));
    if (tag !== u32(this.txSeq ^ this.M)) throw new Error(`C→S tag mismatch (frame ${this.txSeq})`);
    const lo = this.txK16 & 0xff;
    const hi = (this.txK16 >>> 8) & 0xff;
    const num = (frame[1]! ^ lo) | ((frame[6]! ^ hi) << 8);
    const len = (frame[7]! ^ lo) | ((frame[4]! ^ hi) << 8);
    const payload = frame.slice(8, 8 + len);
    xorPayload(payload, this.txK32, this.txK8, this.txK16, this.txK8b);
    this.stepTx();
    return { num, payload };
  }

  // ---- server → client ---------------------------------------------------
  /** inverse of sub_C78740: the frame the server has to send */
  encodeToClient(num: number, payload: Uint8Array = new Uint8Array(0)): Uint8Array {
    const n = payload.length;
    this.rxSeq = u32(this.rxSeq + 1);
    const tag = u32(this.rxSeq ^ this.M);
    const lo = this.rxK16 & 0xff;
    const hi = (this.rxK16 >>> 8) & 0xff;
    const out = new Uint8Array(8 + n);
    out[0] = ((num >>> 8) & 0xff) ^ hi;
    out[1] = (tag >>> 16) & 0xff;
    out[2] = (n & 0xff) ^ lo;
    out[3] = tag & 0xff;
    out[4] = ((n >>> 8) & 0xff) ^ hi;
    out[5] = (tag >>> 24) & 0xff;
    out[6] = (num & 0xff) ^ lo;
    out[7] = (tag >>> 8) & 0xff;
    out.set(payload, 8);
    xorPayload(out.subarray(8), this.rxK32, this.rxK8, this.rxK16, this.rxK8b);
    this.stepRx();
    return out;
  }

  /** sub_C78660: the client's peek (total length from header bytes 2 and 4) */
  peekFromServer(h: Uint8Array): number {
    const lo = this.rxK16 & 0xff;
    const hi = (this.rxK16 >>> 8) & 0xff;
    return ((h[2]! ^ lo) | ((h[4]! ^ hi) << 8)) + 8;
  }

  /** sub_C78740: the client's decoder */
  decodeFromServer(frame: Uint8Array): { num: number; payload: Uint8Array } {
    this.rxSeq = u32(this.rxSeq + 1);
    const tag = u32(frame[3]! | (frame[7]! << 8) | (frame[1]! << 16) | (frame[5]! << 24));
    if (tag !== u32(this.rxSeq ^ this.M)) throw new Error(`S→C tag mismatch (frame ${this.rxSeq})`);
    const lo = this.rxK16 & 0xff;
    const hi = (this.rxK16 >>> 8) & 0xff;
    const num = (frame[6]! ^ lo) | ((frame[0]! ^ hi) << 8);
    const len = (frame[2]! ^ lo) | ((frame[4]! ^ hi) << 8);
    const payload = frame.slice(8, 8 + len);
    xorPayload(payload, this.rxK32, this.rxK8, this.rxK16, this.rxK8b);
    this.stepRx();
    return { num, payload };
  }
}

/** plaintext frame: [0..3] = 0, [4..5] = num LE, [6..7] = payload length LE */
export function plainFrame(num: number, payload: Uint8Array = new Uint8Array(0)): Uint8Array {
  const out = new Uint8Array(8 + payload.length);
  const dv = new DataView(out.buffer);
  dv.setUint16(4, num & 0xffff, true);
  dv.setUint16(6, payload.length, true);
  out.set(payload, 8);
  return out;
}

/** S→C opcode 11: payload[3..6] = skey ^ SKEY_XOR, payload[7..10] = ckey ^ CKEY_XOR */
export function keyRequest(skey: number, ckey: number): Uint8Array {
  const p = new Uint8Array(16);
  const dv = new DataView(p.buffer);
  dv.setUint32(3, u32(skey ^ SKEY_XOR), true);
  dv.setUint32(7, u32(ckey ^ CKEY_XOR), true);
  return plainFrame(OP_KEYREQ, p);
}

export function parseKeyRequest(payload: Uint8Array): { skey: number; ckey: number } {
  const dv = new DataView(payload.buffer, payload.byteOffset, payload.byteLength);
  return { skey: u32(dv.getUint32(3, true) ^ SKEY_XOR), ckey: u32(dv.getUint32(7, true) ^ CKEY_XOR) };
}
