/**
 * `CTCPPacketCoder` — bit-exact port of the FreeStyle TW 2013-04-16 stream
 * cipher (0x00C78640; key init 0x00C73070/0x00C73420/0x00C73480, encode
 * 0x00C78BA0, decode 0x00C78740). Spec: Vol 01 §2, reference implementation
 * §2.6 (executed 729/729 round-trips in Vol 11).
 *
 * Frame layouts:
 *   uncoded : [u32 0][u16 op][u16 len][payload]
 *   coded   : 8-byte scrambled header (permutation differs C2S vs S2C) + XOR body
 *
 * A single Coder instance holds BOTH schedules derived from the same (skey,ckey):
 *   tx_* (c_enc-based)  — used for C2S frames (client encodes / server decodes)
 *   rx_* (s_dec-based)  — used for S2C frames (server encodes / client decodes)
 * Both peers run initKeys(skey, ckey) identically, so no role swap is needed.
 */

import { PROTOCOL } from '../config';

const SKEY_MASK = PROTOCOL.SKEY_MASK;
const CKEY_MASK = PROTOCOL.CKEY_MASK;

function u32(v: number) { return v >>> 0; }

export class Coder {
  codedC2S = false;
  codedS2C = false;
  skey = 0;
  ckey = 0;
  x = 0;
  txSeq = 0;
  rxSeq = 0;
  txK1 = 0; txK2 = 0; txK3 = 0; txK4 = 0;
  txD1 = 0; txD2 = 0; txD3 = 0; txD4 = 0;
  rxK1 = 0; rxK2 = 0; rxK3 = 0; rxK4 = 0;
  rxD1 = 0; rxD2 = 0; rxD3 = 0; rxD4 = 0;

  /** Server-side: generate a fresh key pair and build the uncoded S2C 11 frame. */
  static handshake(skey = cryptoRand32(), ckey = cryptoRand32()): { coder: Coder; frame: Uint8Array } {
    const coder = new Coder();
    coder.initKeys(skey, ckey);
    const body = new Uint8Array(16);
    const dv = new DataView(body.buffer);
    // pad_head[3] already 0
    dv.setUint32(3, u32(skey ^ SKEY_MASK), true);
    dv.setUint32(7, u32(ckey ^ CKEY_MASK), true);
    // pad_tail[5] already 0
    const hdr = new Uint8Array(8);
    const hdv = new DataView(hdr.buffer);
    hdv.setUint32(0, 0, true);
    hdv.setUint16(4, 11, true);
    hdv.setUint16(6, body.length, true);
    const frame = new Uint8Array(24);
    frame.set(hdr, 0);
    frame.set(body, 8);
    return { coder, frame };
  }

  /** Client-side: parse an S2C 11 payload (>= 16 B) — unaligned +3/+7 reads. */
  static fromHandshake(payload: Uint8Array): Coder {
    if (payload.length < 16) throw new Error('S2C 11 payload must be >= 16 bytes');
    const dv = new DataView(payload.buffer, payload.byteOffset, payload.length);
    const skey = u32(dv.getUint32(3, true) ^ SKEY_MASK);
    const ckey = u32(dv.getUint32(7, true) ^ CKEY_MASK);
    const c = new Coder();
    c.initKeys(skey, ckey);
    return c;
  }

  initKeys(skey: number, ckey: number): void {
    this.skey = u32(skey);
    this.ckey = u32(ckey);
    const x = u32(this.skey ^ this.ckey);
    this.x = x;
    const cEnc = u32(x ^ 0xaaaaaaaa);
    const sDec = u32(x ^ 0x55555555);

    this.txK1 = (cEnc >>> 5) & 0xff;
    this.txK2 = (cEnc >>> 9) & 0xffff;
    this.txK3 = (cEnc >>> 17) & 0xff;
    this.txK4 = u32(((cEnc << 11) >>> 0) | (this.ckey >>> 21));
    this.txD1 = 5; this.txD2 = 1; this.txD3 = 9; this.txD4 = 1023;

    this.rxK1 = (sDec >>> 3) & 0xff;
    this.rxK2 = (sDec >>> 7) & 0xffff;
    this.rxK3 = (sDec >>> 2) & 0xff;
    this.rxK4 = u32(((sDec << 27) >>> 0) | (this.skey >>> 5));
    this.rxD1 = 31; this.rxD2 = 12; this.rxD3 = 3; this.rxD4 = 11;

    this.rxSeq = x & 0xfff;
    this.txSeq = this.rxSeq ^ 0xccc;
  }

  private static xorBody(buf: Uint8Array, k1: number, k2: number, k3: number, k4: number): void {
    const n = buf.length;
    const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
    let off = 0;
    while (n - off >= 4) {
      dv.setUint32(off, dv.getUint32(off, true) ^ k4, true);
      off += 4;
    }
    const rem = n - off;
    if (rem === 1) buf[off] ^= k1;
    else if (rem === 2) dv.setUint16(off, dv.getUint16(off, true) ^ k2, true);
    else if (rem === 3) {
      dv.setUint16(off, dv.getUint16(off, true) ^ k2, true);
      buf[off + 2] ^= k3;
    }
  }

  private stepTx(): void {
    this.txK1 = (this.txK1 + this.txD1) & 0xff; this.txD1 = (this.txD1 + 1) & 0xff;
    this.txK2 = (this.txK2 + this.txD2) & 0xffff; this.txD2 = (this.txD2 + 1) & 0xffff;
    this.txK3 = (this.txK3 + this.txD3) & 0xff; this.txD3 = (this.txD3 + 1) & 0xff;
    this.txK4 = u32(this.txK4 + this.txD4); this.txD4 = u32(this.txD4 + 1);
  }

  private stepRx(): void {
    this.rxK1 = (this.rxK1 + this.rxD1) & 0xff; this.rxD1 = (this.rxD1 + 1) & 0xff;
    this.rxK2 = (this.rxK2 + this.rxD2) & 0xffff; this.rxD2 = (this.rxD2 + 1) & 0xffff;
    this.rxK3 = (this.rxK3 + this.rxD3) & 0xff; this.rxD3 = (this.rxD3 + 1) & 0xff;
    this.rxK4 = u32(this.rxK4 + this.rxD4); this.rxD4 = u32(this.rxD4 + 1);
  }

  /** Encode a C2S frame (server uses this only in tests acting as client). */
  encodeC2S(opcode: number, payload: Uint8Array): Uint8Array {
    const plen = payload.length;
    if (!this.codedC2S) {
      const out = new Uint8Array(8 + plen);
      const dv = new DataView(out.buffer);
      dv.setUint32(0, 0, true);
      dv.setUint16(4, opcode, true);
      dv.setUint16(6, plen, true);
      out.set(payload, 8);
      return out;
    }
    this.txSeq = u32(this.txSeq + 1);
    const tag = u32(this.txSeq ^ this.x);
    const ox = (opcode ^ this.txK2) & 0xffff;
    const lx = (plen ^ this.txK2) & 0xffff;
    const hdr = new Uint8Array([
      tag & 0xff, ox & 0xff, (tag >>> 16) & 0xff, (tag >>> 8) & 0xff,
      (lx >>> 8) & 0xff, (tag >>> 24) & 0xff, (ox >>> 8) & 0xff, lx & 0xff,
    ]);
    const body = payload.slice();
    if (plen) Coder.xorBody(body, this.txK1, this.txK2, this.txK3, this.txK4);
    this.stepTx();
    const out = new Uint8Array(8 + plen);
    out.set(hdr, 0);
    out.set(body, 8);
    return out;
  }

  /** Decode a C2S frame (server side). Returns [opcode, payload]. */
  decodeC2S(frame: Uint8Array): [number, Uint8Array] {
    if (!this.codedC2S) {
      const dv = new DataView(frame.buffer, frame.byteOffset, frame.length);
      const op = dv.getUint16(4, true);
      const plen = dv.getUint16(6, true);
      return [op, frame.subarray(8, 8 + plen)];
    }
    const b = frame.subarray(0, 8);
    const plen = ((b[7] | (b[4] << 8)) ^ this.txK2) & 0xffff;
    const tag = b[0] | (b[3] << 8) | (b[2] << 16) | (b[5] << 24);
    this.txSeq = u32(this.txSeq + 1);
    if (this.txSeq !== u32(tag ^ this.x)) throw new Error(`C2S sequence tag mismatch: got ${tag >>> 0} expect ${this.txSeq ^ this.x}`);
    const op = ((b[1] | (b[6] << 8)) ^ this.txK2) & 0xffff;
    const body = frame.slice(8, 8 + plen);
    if (plen) Coder.xorBody(body, this.txK1, this.txK2, this.txK3, this.txK4);
    this.stepTx();
    return [op, body];
  }

  /** Encode an S2C frame (server -> client). */
  encodeS2C(opcode: number, payload: Uint8Array): Uint8Array {
    const plen = payload.length;
    if (!this.codedS2C) {
      const out = new Uint8Array(8 + plen);
      const dv = new DataView(out.buffer);
      dv.setUint32(0, 0, true);
      dv.setUint16(4, opcode, true);
      dv.setUint16(6, plen, true);
      out.set(payload, 8);
      return out;
    }
    this.rxSeq = u32(this.rxSeq + 1);
    const tag = u32(this.rxSeq ^ this.x);
    const ox = (opcode ^ this.rxK2) & 0xffff;
    const lx = (plen ^ this.rxK2) & 0xffff;
    const hdr = new Uint8Array([
      (ox >>> 8) & 0xff, (tag >>> 16) & 0xff, lx & 0xff, tag & 0xff,
      (lx >>> 8) & 0xff, (tag >>> 24) & 0xff, ox & 0xff, (tag >>> 8) & 0xff,
    ]);
    const body = payload.slice();
    if (plen) Coder.xorBody(body, this.rxK1, this.rxK2, this.rxK3, this.rxK4);
    this.stepRx();
    const out = new Uint8Array(8 + plen);
    out.set(hdr, 0);
    out.set(body, 8);
    return out;
  }

  /** Decode an S2C frame (client side / tests). */
  decodeS2C(frame: Uint8Array): [number, Uint8Array] {
    if (!this.codedS2C) {
      const dv = new DataView(frame.buffer, frame.byteOffset, frame.length);
      const op = dv.getUint16(4, true);
      const plen = dv.getUint16(6, true);
      return [op, frame.subarray(8, 8 + plen)];
    }
    const b = frame.subarray(0, 8);
    const plen = ((b[2] | (b[4] << 8)) ^ this.rxK2) & 0xffff;
    const tag = b[3] | (b[7] << 8) | (b[1] << 16) | (b[5] << 24);
    this.rxSeq = u32(this.rxSeq + 1);
    if (this.rxSeq !== u32(tag ^ this.x)) throw new Error(`S2C sequence tag mismatch: got ${tag >>> 0} expect ${this.rxSeq ^ this.x}`);
    const op = ((b[6] | (b[0] << 8)) ^ this.rxK2) & 0xffff;
    const body = frame.slice(8, 8 + plen);
    if (plen) Coder.xorBody(body, this.rxK1, this.rxK2, this.rxK3, this.rxK4);
    this.stepRx();
    return [op, body];
  }

  /** Peek a coded frame's total length from its 8-byte header (server RX). */
  peekC2SFrameLen(hdr8: Uint8Array): number {
    if (!this.codedC2S) return 8 + (hdr8[6] | (hdr8[7] << 8));
    return 8 + (((hdr8[7] | (hdr8[4] << 8)) ^ this.txK2) & 0xffff);
  }

  peekS2CFrameLen(hdr8: Uint8Array): number {
    if (!this.codedS2C) return 8 + (hdr8[6] | (hdr8[7] << 8));
    return 8 + (((hdr8[2] | (hdr8[4] << 8)) ^ this.rxK2) & 0xffff);
  }
}

export function cryptoRand32(): number {
  const b = new Uint8Array(4);
  crypto.getRandomValues(b);
  return (b[0] | (b[1] << 8) | (b[2] << 16) | (b[3] << 24)) >>> 0;
}
