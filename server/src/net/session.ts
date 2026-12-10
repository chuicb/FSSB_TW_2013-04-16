/**
 * Framed TCP session: length-prefix-free stream parser for the 8-byte coded /
 * uncoded frame header, handshake FSM (C2S 10 → S2C 11 → C2S 12 → ciphered),
 * and the dispatch hook into `game/handlers.ts`.
 *
 * Vol 01 §2.1–§2.3, Vol 10 §1:
 *  - before coding: frames are `[u32 0][u16 op][u16 len][payload]` (both ways);
 *  - server replies to C2S 10 with S2C 11 (fresh skey/ckey, masks, uncoded);
 *  - C2S 12 arrives uncoded; from then on BOTH directions are coded — the server
 *    sets codedC2S on receiving 12 and codedS2C right after sending 11.
 */
import type { Socket } from 'bun';
import { Coder } from '../protocol/coder';
import { log } from '../log';
import { dispatch } from '../game/handlers';

export type SessionState = 'await10' | 'await12' | 'ciphered';

export class Session {
  coder: Coder | null = null;
  state: SessionState = 'await10';
  buf: Uint8Array = new Uint8Array(0);
  remote: string;
  account: number | null = null;
  character: number | null = null;
  channel: number | null = null;
  room: number | null = null;
  closed = false;
  lastSeen = Date.now();
  readonly observerTransport: boolean;

  constructor(private socket: Socket, remote: string, plaintextObserver = false) {
    this.remote = remote;
    this.observerTransport = plaintextObserver;
    if (plaintextObserver) {
      // Observer TCP is a distinct plaintext Lurker transport, not primary CTCP.
      this.coder = new Coder();
      this.state = 'ciphered';
    }
  }

  /** Queue an S2C frame. codedS2C is active after the S2C 11 handshake. */
  send(opcode: number, payload: Uint8Array): void {
    if (this.closed) return;
    if (!this.coder) throw new Error(`send(${opcode}) before handshake`);
    const frame = this.coder.encodeS2C(opcode, payload);
    try {
      this.socket.write(frame);
    } catch (e) {
      log.warn('session', `${this.remote} write failed op=${opcode}: ${e}`);
      this.close();
    }
  }

  /** Write a pre-built frame verbatim (handshake S2C 11). */
  writeRaw(frame: Uint8Array): void {
    if (this.closed) return;
    try {
      this.socket.write(frame);
    } catch (e) {
      log.warn('session', `${this.remote} raw write failed: ${e}`);
      this.close();
    }
  }

  close(): void {
    if (this.closed) return;
    this.closed = true;
    try { this.socket.end(); } catch { /* already closed */ }
  }

  onData(chunk: Uint8Array): void {
    this.lastSeen = Date.now();
    const merged = new Uint8Array(this.buf.length + chunk.length);
    merged.set(this.buf, 0);
    merged.set(chunk, this.buf.length);
    this.buf = merged;
    // parse as many complete frames as are buffered
    for (;;) {
      if (this.buf.length < 8) return;
      const hdr = this.buf.subarray(0, 8);
      let frameLen: number;
      try {
        frameLen = this.coder && this.state !== 'await10'
          ? (this.state === 'ciphered' || this.state === 'await12'
              ? this.coder.peekC2SFrameLen(hdr)
              : 8 + (hdr[6] | (hdr[7] << 8)))
          : 8 + (hdr[6] | (hdr[7] << 8));
      } catch (e) {
        log.warn('session', `${this.remote} header decode failed: ${e}`);
        this.close();
        return;
      }
      if (frameLen < 8 || frameLen > 65535) {
        log.warn('session', `${this.remote} invalid frame length ${frameLen} — closing`);
        this.close();
        return;
      }
      if (this.buf.length < frameLen) return;
      const frame = this.buf.subarray(0, frameLen);
      this.buf = this.buf.slice(frameLen);
      if (!this.handleFrame(frame)) return;
    }
  }

  /** Returns false when the session must close. */
  private handleFrame(frame: Uint8Array): boolean {
    let opcode: number;
    let payload: Uint8Array;
    try {
      if (this.state === 'await10' || this.state === 'await12') {
        // uncoded both directions until C2S 12 flips coding on
        const dv = new DataView(frame.buffer, frame.byteOffset, frame.length);
        const zero = dv.getUint32(0, true);
        if (zero !== 0) {
          log.warn('session', `${this.remote} pre-handshake frame with nonzero tag — closing`);
          this.close();
          return false;
        }
        opcode = dv.getUint16(4, true);
        const plen = dv.getUint16(6, true);
        payload = frame.subarray(8, 8 + plen);
      } else {
        [opcode, payload] = this.coder!.decodeC2S(frame);
      }
    } catch (e) {
      log.warn('session', `${this.remote} frame decode failed: ${e}`);
      this.close();
      return false;
    }
    try {
      dispatch(this, opcode, payload);
    } catch (e) {
      log.error('session', `${this.remote} handler error op=${opcode}: ${e}`);
    }
    return !this.closed;
  }
}
