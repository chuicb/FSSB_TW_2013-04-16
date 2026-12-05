/**
 * One client connection: handshake state machine + framed packet pump.
 *
 * Ported from server/fssb/transport.py.  Three phases:
 *
 *   CONNECTED    coder in bare mode; expect #10 from the client
 *   HANDSHAKING  we replied #11; expect #12 back
 *   GAME         coder switched to framed mode; every frame is a game packet
 *
 * ★ The framer's buffer must survive the coder switch.  A client is free to
 *   pipeline #12 and its first game packet into one write, so the bytes after
 *   #12 are already framed bytes.  `frames()` is a generator over the live
 *   buffer for exactly that reason - draining it to an array first would
 *   discard them.
 */
import { ServerCoder } from './coder.ts';
import {
  encodeBare, decodeBare, bareFrameLength, inboundFrameLength,
} from './framing.ts';
import { buildGamePacket, parseGamePacket } from './packet.ts';
import * as ids from './ids.ts';

export const DEFAULT_SKEY = 0x11223344;
export const DEFAULT_CKEY = 0x55667788;

/**
 * #11 payload length, from server/fssb/transport.py: 16 bytes.  skey at 3,
 * ckey at 7, each XORed with a fixed constant, the rest zero.  The client's
 * reader only looks at [3] and [7], but keep the whole 16 - it is what the
 * verified Python server emits and there is no reason to differ.
 */
export const KEY_EXCHANGE_LEN = 16;

export type Phase = 'CONNECTED' | 'HANDSHAKING' | 'GAME';

export class ProtocolError extends Error {
  override readonly name = 'ProtocolError';
}

export interface Frame {
  readonly num: number;
  readonly body: Uint8Array;
}

/** A frame-level sink.  The server supplies the socket write. */
export type FrameWriter = (bytes: Uint8Array) => void;

/** Called once the handshake completes, before any game packet is handled. */
export type ReadyHook = (conn: Connection) => void;

/** A game-packet handler.  Receives the connection and the decoded packet. */
export type PacketHandler = (conn: Connection, id: number, payload: Uint8Array) => void;

export interface ConnectionOptions {
  readonly skey?: number;
  readonly ckey?: number;
  readonly write: FrameWriter;
  readonly handlers?: ReadonlyMap<number, PacketHandler>;
  readonly onReady?: ReadyHook;
  readonly peer?: string;
}

export interface Stats {
  framesIn: number;
  framesOut: number;
  packetsIn: number;
  packetsOut: number;
  unknown: number;
}

/**
 * Splits a byte stream into frames.
 *
 * Two modes, switched by `setCoder`.  It never guesses: an impossible length
 * raises, because a desynchronised stream cannot be recovered by skipping
 * bytes - every subsequent frame would be garbage.
 */
export class StrictFramer {
  private buf: Uint8Array = new Uint8Array(0);
  private coder: ServerCoder | null = null;

  get framed(): boolean {
    return this.coder !== null;
  }

  setCoder(coder: ServerCoder): void {
    this.coder = coder;
  }

  /** The mask word the inbound length check needs right now. */
  get inboundMask(): number {
    if (this.coder === null) throw new ProtocolError('not framed yet');
    return this.coder.inboundMaskWord;
  }

  /** The framed coder, for the outbound path.  Null in bare mode. */
  get framedCoder(): ServerCoder | null {
    return this.coder;
  }

  feed(data: Uint8Array): void {
    if (this.buf.length === 0) {
      this.buf = data.slice();
      return;
    }
    const next = new Uint8Array(this.buf.length + data.length);
    next.set(this.buf, 0);
    next.set(data, this.buf.length);
    this.buf = next;
  }

  get pending(): number {
    return this.buf.length;
  }

  /** How many bytes the next frame needs, or null if the header is incomplete. */
  private needed(): number | null {
    if (this.coder === null) return bareFrameLength(this.buf);
    const n = inboundFrameLength(this.buf, this.coder.inboundMaskWord);
    if (n === null) return null;
    if (n < 0) throw new ProtocolError('implausible frame length');
    return n;
  }

  /**
   * Decode the next complete frame, or return null when more bytes are needed.
   *
   * Deliberately one frame at a time rather than an array: the caller may
   * switch the coder between calls (that is how #12 flips the stream to framed
   * mode), and each call must re-evaluate from the current buffer state.
   */
  next(): Frame | null {
    const need = this.needed();
    if (need === null || this.buf.length < need) return null;
    const frame = this.buf.slice(0, need);
    this.buf = this.buf.slice(need);

    if (this.coder !== null) {
      const got = this.coder.srvDecode(frame);
      if (got === null) throw new ProtocolError('frame failed tag/len validation');
      return { num: got.num, body: got.body };
    }
    const bare = decodeBare(frame);
    if (bare === null) throw new ProtocolError('short bare frame');
    return bare;
  }
}

/** Protocol state machine for one client. */
export class Connection {
  readonly peer: string;
  readonly stats: Stats = {
    framesIn: 0, framesOut: 0, packetsIn: 0, packetsOut: 0, unknown: 0,
  };

  private readonly skey: number;
  private readonly ckey: number;
  private readonly write: FrameWriter;
  private readonly handlers: ReadonlyMap<number, PacketHandler>;
  private readonly onReady: ReadyHook | undefined;
  private readonly framer = new StrictFramer();
  private phase: Phase = 'CONNECTED';

  constructor(opts: ConnectionOptions) {
    this.skey = opts.skey ?? DEFAULT_SKEY;
    this.ckey = opts.ckey ?? DEFAULT_CKEY;
    this.write = opts.write;
    this.handlers = opts.handlers ?? new Map();
    this.onReady = opts.onReady;
    this.peer = opts.peer ?? 'client';
  }

  get currentPhase(): Phase {
    return this.phase;
  }

  // ------------------------------------------------------------- output

  private emit(num: number, body: Uint8Array): void {
    const coder = this.framer.framedCoder;
    this.write(coder === null ? encodeBare(num, body) : coder.srvEncode(num, body));
    this.stats.framesOut++;
  }

  /** Send a game-layer packet (adds the 5-byte header). */
  sendPacket(id: number, payload: Uint8Array = new Uint8Array(0)): void {
    this.emit(ids.CHANNEL_GAME, buildGamePacket(id, payload));
    this.stats.packetsOut++;
  }

  // --------------------------------------------------------- handshake

  private onConnectRequest(body: Uint8Array): void {
    if (this.phase !== 'CONNECTED') {
      throw new ProtocolError(`got #10 while in state ${this.phase}`);
    }
    // #11 payload is 12 bytes: 3 pad, skey, 1 pad, ckey, 1 pad - each key
    // XORed with a fixed constant.  Offsets below are payload-relative; the
    // bare header is 8 bytes, so skey lands at frame byte 11.
    const reply = new Uint8Array(KEY_EXCHANGE_LEN);
    writeU32(reply, 3, (this.skey ^ 0x4538a4f9) >>> 0);
    writeU32(reply, 7, (this.ckey ^ 0x177f4ed2) >>> 0);
    if (body.length > 0) {
      // harmless, but worth knowing: no known client build sends bytes here
      void body;
    }
    this.emit(ids.KEY_EXCHANGE, reply);
    this.phase = 'HANDSHAKING';
  }

  private onKeyConfirm(): void {
    if (this.phase !== 'HANDSHAKING') {
      throw new ProtocolError(`got #12 while in state ${this.phase}`);
    }
    this.framer.setCoder(new ServerCoder(this.skey, this.ckey));
    this.phase = 'GAME';
    this.onReady?.(this);
  }

  // ------------------------------------------------------ game packets

  private onGameFrame(body: Uint8Array): void {
    const pkt = parseGamePacket(body);
    if (pkt === null) {
      throw new ProtocolError(`malformed game packet (${body.length} bytes)`);
    }
    this.stats.packetsIn++;
    const handler = this.handlers.get(pkt.id);
    if (handler === undefined) {
      this.stats.unknown++;
      return;
    }
    handler(this, pkt.id, pkt.payload);
  }

  /** Feed one decoded frame.  Throws ProtocolError on any inconsistency. */
  onFrame(num: number, body: Uint8Array): void {
    this.stats.framesIn++;
    switch (num) {
      case ids.TCP_CONNECT:
        this.onConnectRequest(body);
        return;
      case ids.KEY_CONFIRM:
        this.onKeyConfirm();
        return;
      case ids.KEY_EXCHANGE:
        throw new ProtocolError('client sent #11; direction reversed');
      case ids.CHANNEL_GAME:
        if (!this.framer.framed) {
          throw new ProtocolError('game frame before the key exchange');
        }
        this.onGameFrame(body);
        return;
      default:
        // Unknown transport numbers are ignored rather than fatal: the client
        // has been seen to send a keepalive the server does not model.
        return;
    }
  }

  /**
   * Feed raw socket bytes and dispatch every complete frame.
   *
   * Returns the number of frames dispatched.  Throws ProtocolError if the
   * stream is unrecoverable, in which case the caller should close.
   */
  feed(data: Uint8Array): number {
    this.framer.feed(data);
    let n = 0;
    for (;;) {
      const frame = this.framer.next();
      if (frame === null) break;
      this.onFrame(frame.num, frame.body);
      n++;
    }
    return n;
  }
}

function writeU32(b: Uint8Array, off: number, v: number): void {
  b[off] = v & 0xff;
  b[off + 1] = (v >>> 8) & 0xff;
  b[off + 2] = (v >>> 16) & 0xff;
  b[off + 3] = (v >>> 24) & 0xff;
}
