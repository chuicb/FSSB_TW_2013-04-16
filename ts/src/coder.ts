/**
 * CTCPPacketCoder - the frame coder, ported from the verified Python model
 * (server/fssb/tcp_coder.py) which runs the real exe bytes under unicorn.
 *
 * Two directions, deliberately NOT inverses of each other:
 *
 *   srv_encode  -> what the client's DecodePacket (sub_C78740) expects
 *   srv_decode  <- what the client's EncodePacket (sub_C78BA0) produced
 *
 * They use different header layouts and different key sets.  Getting them
 * confused produces frames that look plausible and are silently dropped by
 * the client's tag check, so the layout comments below are load-bearing.
 *
 * Everything here is derived from the disassembly; see
 * analysis/verify_coder.py for the 300/300 + 300/300 cross-check against the
 * real client.  A TypeScript port that disagrees with that script is wrong.
 */

/** Wrapping 32-bit arithmetic.  JS bitwise ops are signed, so >>> 0 is required. */
const u32 = (n: number): number => n >>> 0;
const u16 = (n: number): number => n & 0xffff;
const u8 = (n: number): number => n & 0xff;

/**
 * The key schedule produced by InitializeInstance (sub_C73070).
 *
 * The tables are literal constants read out of the binary, and the shift
 * amounts used below are entries in those tables.  They are reproduced here
 * verbatim rather than folded into magic numbers so that a future diff against
 * the disassembly stays tractable.
 */
const INIT_CONSTANTS: ReadonlyArray<readonly [number, number]> = [
  [0x10, 0x1a56db], [0x14, 0xe7593], [0x1c, 0x87ceb], [0x28, 0x11],
  [0x2c, 0], [0x30, 0xd89e3], [0x40, 0x5b01], [0x44, 0x14b],
  [0x58, 0xb4e57], [0x60, 0], [0x6c, 0x36eb3], [0x7c, 0xc7e1],
  [0x80, 0x1e8479], [0x88, 0x18d], [0x94, 0x4cd], [0x98, 0x1da2c7],
  [0x9c, 0xffffff80], [0xa4, 0x19], [0xa8, 0x7f], [0xac, 0xffffff00],
  [0xb0, 7], [0xb4, 0x9e5f], [0xb8, 0xee477], [0xc0, 0x99],
  [0xc4, 0xfffff800], [0xc8, 0x15], [0xcc, 0x17], [0xd0, 0x7ff],
  [0xd8, 0xb], [0xe0, 0x1f], [0xe8, 0x2419], [0xec, 0x2333],
  [0xf0, 0x7b], [0xf4, 0xc6], [0x100, 8], [0x104, 0x18],
  [0x108, 0x3ff], [0x118, 0xb], [0x11c, 1], [0x120, 2],
  [0x124, 5], [0x128, 9], [0x12c, 0x11], [0x130, 0x1f],
  [0x134, 0xb], [0x138, 0x15], [0x13c, 0x49], [0x144, 4],
  [0x148, 9], [0x14c, 0xffff0000], [0x154, 0xff], [0x158, 3],
  [0x160, 7], [0x164, 2], [0x168, 0x80c3b], [0x16c, 0x1b],
  [0x170, 5], [0x174, 0x1e7], [0x178, 5],
];

/**
 * A model of the coder object's field area, addressed by byte offset.
 *
 * This exists only to keep the port honest: the Python model works the same
 * way, so the two can be diffed field by field.  The server itself never needs
 * the full object - `ServerCoder` distils it into plain key scalars.
 */
class CoderFields {
  private readonly m = new Map<number, number>();

  setByte(off: number, v: number): void { this.m.set(off, u8(v)); }
  getByte(off: number): number { return this.m.get(off) ?? 0; }

  setWord(off: number, v: number): void {
    this.m.set(off, u8(v));
    this.m.set(off + 1, u8(v >> 8));
  }
  getWord(off: number): number {
    return this.getByte(off) | (this.getByte(off + 1) << 8);
  }

  setDword(off: number, v: number): void {
    const w = u32(v);
    for (let i = 0; i < 4; i++) this.m.set(off + i, u8(w >> (8 * i)));
  }
  getDword(off: number): number {
    let v = 0;
    for (let i = 0; i < 4; i++) v |= this.getByte(off + i) << (8 * i);
    return u32(v);
  }
}

/** Shift helpers that match x86 semantics: counts are taken mod 32. */
const shl = (v: number, n: number): number => u32(u32(v) << (n & 31));
/** Logical right shift; x86 `shr` is unsigned. */
const shr = (v: number, n: number): number => u32(v) >>> (n & 31);

/**
 * Run InitializeInstance and distil the result into the two key sets.
 *
 * The two sets live at different offsets because encode and decode roll
 * independent counters; see the class comment.
 */
function initInstance(skey: number, ckey: number): CoderFields {
  const f = new CoderFields();
  for (const [off, v] of INIT_CONSTANTS) f.setDword(off, v);
  f.setByte(0xf8, 5); f.setWord(0xfa, 1); f.setByte(0xfc, 9);
  f.setByte(0x10c, 0x1f); f.setWord(0x10e, 12); f.setByte(0x114, 3);
  f.setByte(0x180, 0);

  // sub_C733E0 SetOwningNode(this, 0) / sub_C73400(this, 0)
  f.setDword(4, 0);
  f.setDword(8, 0);

  // sub_C73420(skey)
  f.setDword(0x3c, skey);
  const x0 = u32(f.getDword(0x98) ^ f.getDword(0x3c));
  const shAmt = f.getDword(0xa4);
  const slAmt = f.getDword(0xb0);
  f.setDword(0x18, u32(shl(x0, shAmt) | shr(x0, slAmt)));

  // sub_C73480(ckey)
  f.setDword(0x34, ckey);
  f.setDword(0x54, u32(f.getDword(0x3c) ^ f.getDword(0x34)));
  f.setDword(0x8c, u32(f.getDword(0x54) ^ 0xaaaaaaaa));
  f.setDword(0x90, u32(f.getDword(0x54) ^ 0x55555555));

  f.setByte(0x5c, u8(shr(f.getDword(0x8c), f.getDword(0x124))));
  f.setWord(0x5e, u16(shr(f.getDword(0x8c), f.getDword(0x128))));
  f.setByte(0x64, u8(shr(f.getDword(0x8c), f.getDword(0x12c))));
  f.setDword(0x68, u32(shl(f.getDword(0x8c), f.getDword(0x134))
                     | shr(f.getDword(0x34), f.getDword(0x138))));

  f.setByte(0x74, u8(shr(f.getDword(0x90), f.getDword(0x158))));
  f.setWord(0x76, u16(shr(f.getDword(0x90), f.getDword(0x160))));
  f.setByte(0x78, u8(shr(f.getDword(0x90), f.getDword(0x164))));
  f.setDword(0x84, u32(shl(f.getDword(0x90), f.getDword(0x16c))
                     | shr(f.getDword(0x3c), f.getDword(0x170))));

  f.setDword(0x90, u32(f.getDword(0x54) & 0xfff));
  f.setDword(0x8c, u32(f.getDword(0x90) ^ 0xccc));

  // per-packet counters start at zero
  f.setDword(0x88, 0);
  f.setDword(0x94, 0);
  return f;
}

/** One direction's rolling key material. */
interface KeySet {
  b1: number;
  w2: number;
  b3: number;
  d4: number;
  s1: number;
  s2: number;
  s3: number;
  s4: number;
}

/**
 * Server-side twin of the client coder.
 *
 * The constructor runs the same schedule as the client so both sides agree on
 * the starting counters, then keeps only what it needs.
 */
export class ServerCoder {
  /** tag mask: skey ^ ckey, i.e. coder[+0x54]. */
  private readonly x: number;
  private readonly kEnc: KeySet;
  private readonly kDec: KeySet;
  /** client-side decode counter, starts at x */
  private ctrEnc: number;
  /** client-side encode counter, starts at x ^ 0xCCC */
  private ctrDec: number;

  constructor(skey: number, ckey: number) {
    const f = initInstance(skey, ckey);
    this.x = f.getDword(0x54);
    this.kEnc = {
      b1: f.getByte(0x74), w2: f.getWord(0x76), b3: f.getByte(0x78),
      d4: f.getDword(0x84),
      s1: f.getByte(0x10c), s2: f.getWord(0x10e), s3: f.getByte(0x114),
      s4: f.getDword(0x118),
    };
    this.kDec = {
      b1: f.getByte(0x5c), w2: f.getWord(0x5e), b3: f.getByte(0x64),
      d4: f.getDword(0x68),
      s1: f.getByte(0xf8), s2: f.getWord(0xfa), s3: f.getByte(0xfc),
      s4: f.getDword(0x108),
    };
    this.ctrEnc = u32(this.x & 0xfff);
    this.ctrDec = u32((this.x & 0xfff) ^ 0xccc);
  }

  /**
   * The key word the client's C->S length check is XORed with.
   *
   * The framer needs it to size an inbound frame before decoding it, and it
   * has to be read at the same moment the decoder will use it.
   */
  get inboundMaskWord(): number {
    return this.kDec.w2;
  }

  /** Build a server -> client frame. */
  srvEncode(num: number, body: Uint8Array): Uint8Array {
    const L = body.length;
    const k = this.kEnc;
    this.ctrEnc = u32(this.ctrEnc + 1);
    const T = u32(this.x ^ this.ctrEnc);
    const nv = u16(num ^ k.w2);
    const lv = u16(L ^ k.w2);

    const h = new Uint8Array(8);
    h[3] = u8(T);
    h[7] = u8(T >> 8);
    h[1] = u8(T >> 16);
    h[5] = u8(T >> 24);
    h[0] = u8(nv >> 8);
    h[6] = u8(nv);              // num: hi at B0, lo at B6
    h[2] = u8(lv);
    h[4] = u8(lv >> 8);         // len: lo at B2, hi at B4

    const out = new Uint8Array(8 + L);
    out.set(h, 0);
    out.set(body, 8);
    this.xorInPlace(out, 8, L, k);
    this.roll(k);
    return out;
  }

  /** XOR `len` bytes at `off` with key set `k`, block-wise, then the tail. */
  private xorInPlace(out: Uint8Array, off: number, len: number, k: KeySet): void {
    const d = k.d4;
    let i = off;
    let rem = len;
    while (rem >= 4) {
      out[i] = out[i]! ^ u8(d);
      out[i + 1] = out[i + 1]! ^ u8(d >> 8);
      out[i + 2] = out[i + 2]! ^ u8(d >> 16);
      out[i + 3] = out[i + 3]! ^ u8(d >> 24);
      i += 4;
      rem -= 4;
    }
    // The tail deliberately mixes a full u16 into a 2-byte remainder; that is
    // what the machine code does, not a byte-pair shortcut.
    if (rem === 1) {
      out[i] = out[i]! ^ k.b1;
    } else if (rem === 2) {
      out[i] = out[i]! ^ u8(k.w2);
      out[i + 1] = out[i + 1]! ^ u8(k.w2 >> 8);
    } else if (rem === 3) {
      out[i] = out[i]! ^ u8(k.w2);
      out[i + 1] = out[i + 1]! ^ u8(k.w2 >> 8);
      out[i + 2] = out[i + 2]! ^ k.b3;
    }
  }

  /** Advance the rolling key schedule by one step. */
  private roll(k: KeySet): void {
    k.b1 = u8(k.b1 + k.s1); k.s1 = u8(k.s1 + 1);
    k.w2 = u16(k.w2 + k.s2); k.s2 = u16(k.s2 + 1);
    k.b3 = u8(k.b3 + k.s3); k.s3 = u8(k.s3 + 1);
    k.d4 = u32(k.d4 + k.s4); k.s4 = u32(k.s4 + 1);
  }

  /**
   * Decode a client -> server frame.
   *
   * Returns null when the tag check fails.  The real client treats that as
   * fatal and drops the link, so callers should close the connection rather
   * than skip the frame.
   */
  srvDecode(frame: Uint8Array): { num: number; body: Uint8Array } | null {
    if (frame.length < 8) return null;
    const k = this.kDec;
    // client EncodePacket layout: tag = B0 | B3<<8 | B2<<16 | B5<<24
    const T = u32(frame[0]! | (frame[3]! << 8) | (frame[2]! << 16) | (frame[5]! << 24));
    this.ctrDec = u32(this.ctrDec + 1);
    if (this.ctrDec !== u32(this.x ^ T)) return null;

    const num = u16((frame[1]! | (frame[6]! << 8)) ^ k.w2);   // lo@B1 hi@B6
    const L = u16((frame[7]! | (frame[4]! << 8)) ^ k.w2);     // lo@B7 hi@B4
    if (frame.length < 8 + L) return null;

    const out = frame.slice(8, 8 + L);
    this.xorInPlace(out, 0, L, k);
    this.roll(k);
    return { num, body: out };
  }
}
