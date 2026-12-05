/**
 * Typed field readers/writers for game payloads.
 *
 * Mirrors the client's decomposer (analysis/04) and composer (analysis/03) so
 * a packet layout can be written once and used in both directions.
 *
 *   client reader              here     width
 *   sub_C6F0E0 / sub_C6F320    u8       1
 *   sub_C6F140                 u16      2
 *   sub_C6F1A0 / sub_C6F260    u32      4
 *   sub_C6F2C0                 f32      4   (i16 when coords are compressed)
 *   sub_C6F080                 bytes    n
 *
 * ★ Coordinate compression.  When the client's global dword_11B6A68 is
 *   non-zero, coordinates travel as an int16 divided by COORD_SCALE instead
 *   of a float32, produced by sub_9A7F70.  A server must pick a layout per
 *   packet; the two differ in size, so the declared payload length is the
 *   reliable clue.  Both are implemented here; `CoordMode` makes the choice
 *   explicit rather than implicit, because getting it wrong silently shifts
 *   every following field.
 */

/** Quantisation step used by sub_9A7F70 (analysis/03 section 3.2). */
export const COORD_SCALE = 32;

export type CoordMode = 'float' | 'compressed';

/** Bytes one coordinate occupies in the given mode. */
export function coordWidth(mode: CoordMode): number {
  return mode === 'compressed' ? 2 : 4;
}

/**
 * Thrown when a payload ends before a field is complete, or when bytes are
 * left over after parsing.  Never swallowed: a short payload means the layout
 * assumption is wrong, and guessing past it produces garbage that looks valid.
 */
export class FieldError extends Error {
  override readonly name = 'FieldError';
}

/** Sequential payload reader, mirroring the client's decomposer cursor. */
export class Reader {
  private readonly buf: Uint8Array;
  private pos = 0;

  constructor(buf: Uint8Array, pos = 0) {
    if (pos > buf.length) throw new FieldError(`start ${pos} past end ${buf.length}`);
    this.buf = buf;
    this.pos = pos;
  }

  get offset(): number {
    return this.pos;
  }

  get remaining(): number {
    return this.buf.length - this.pos;
  }

  private take(n: number): Uint8Array {
    if (this.pos + n > this.buf.length) {
      throw new FieldError(
        `payload underrun: need ${n} at ${this.pos}, have ${this.buf.length - this.pos}`,
      );
    }
    const v = this.buf.subarray(this.pos, this.pos + n);
    this.pos += n;
    return v;
  }

  u8(): number {
    return this.take(1)[0]!;
  }

  i8(): number {
    const v = this.take(1)[0]!;
    return v < 0x80 ? v : v - 0x100;
  }

  u16(): number {
    const b = this.take(2);
    return b[0]! | (b[1]! << 8);
  }

  i16(): number {
    const v = this.u16();
    return v < 0x8000 ? v : v - 0x10000;
  }

  u32(): number {
    const b = this.take(4);
    return (b[0]! | (b[1]! << 8) | (b[2]! << 16) | (b[3]! << 24)) >>> 0;
  }

  i32(): number {
    return this.u32() | 0;
  }

  f32(): number {
    const b = this.take(4);
    const view = new DataView(b.buffer, b.byteOffset, 4);
    return view.getFloat32(0, true);
  }

  bytes(n: number): Uint8Array {
    return this.take(n).slice();
  }

  rest(): Uint8Array {
    const v = this.buf.slice(this.pos);
    this.pos = this.buf.length;
    return v;
  }

  /** One coordinate in whichever layout the client used. */
  coord(mode: CoordMode): number {
    return mode === 'compressed' ? this.i16() / COORD_SCALE : this.f32();
  }

  coords(n: number, mode: CoordMode): number[] {
    const out: number[] = [];
    for (let i = 0; i < n; i++) out.push(this.coord(mode));
    return out;
  }

  /** True when every byte has been consumed. */
  get done(): boolean {
    return this.pos === this.buf.length;
  }

  /**
   * Throw unless the whole payload was consumed.
   *
   * Trailing bytes mean the layout is wrong - usually a field that is wider
   * than assumed, or one the client never sends.  Accepting them silently is
   * how a wrong offset survives testing.
   */
  expectDone(what = 'payload'): void {
    if (!this.done) {
      throw new FieldError(`${what}: ${this.remaining} trailing byte(s) at ${this.pos}`);
    }
  }
}

/** Sequential payload writer. */
export class Writer {
  private readonly parts: Uint8Array[] = [];
  private len = 0;

  get length(): number {
    return this.len;
  }

  private put(b: Uint8Array): this {
    this.parts.push(b);
    this.len += b.length;
    return this;
  }

  u8(v: number): this {
    return this.put(Uint8Array.of(v & 0xff));
  }

  i8(v: number): this {
    return this.put(Uint8Array.of(v & 0xff));
  }

  u16(v: number): this {
    const x = v & 0xffff;
    return this.put(Uint8Array.of(x & 0xff, (x >>> 8) & 0xff));
  }

  i16(v: number): this {
    return this.u16(v & 0xffff);
  }

  u32(v: number): this {
    const x = v >>> 0;
    return this.put(Uint8Array.of(x & 0xff, (x >>> 8) & 0xff, (x >>> 16) & 0xff, (x >>> 24) & 0xff));
  }

  i32(v: number): this {
    return this.u32(v >>> 0);
  }

  f32(v: number): this {
    const b = new Uint8Array(4);
    new DataView(b.buffer).setFloat32(0, v, true);
    return this.put(b);
  }

  bytes(v: Uint8Array): this {
    return this.put(v.slice());
  }

  coord(v: number, mode: CoordMode): this {
    return mode === 'compressed' ? this.i16(Math.round(v * COORD_SCALE)) : this.f32(v);
  }

  coords(vs: readonly number[], mode: CoordMode): this {
    for (const v of vs) this.coord(v, mode);
    return this;
  }

  build(): Uint8Array {
    const out = new Uint8Array(this.len);
    let off = 0;
    for (const p of this.parts) {
      out.set(p, off);
      off += p.length;
    }
    return out;
  }
}
