/**
 * Little-endian binary reader/writer for the FSSB wire.
 * Fixed-width `char[N]` fields are NUL-padded cp950 (Big5) — Bun/Node's
 * TextDecoder supports 'big5' via full ICU; we fall back to latin1 if not.
 */

let big5ok = true;
try {
  new TextDecoder('big5', { fatal: false });
} catch {
  big5ok = false;
}
const dec = new TextDecoder(big5ok ? 'big5' : 'latin1');
const enc = new TextEncoder();

export function decodeStr(bytes: Uint8Array): string {
  // stop at first NUL
  let end = bytes.indexOf(0);
  if (end < 0) end = bytes.length;
  return dec.decode(bytes.subarray(0, end));
}

export function encodeStr(s: string, width: number): Uint8Array {
  const raw = enc.encode(s);
  const out = new Uint8Array(width);
  out.set(raw.subarray(0, Math.min(raw.length, width - 1))); // keep room for NUL when width>0
  return out;
}

export class BinWriter {
  private buf: number[] = [];

  u8(v: number) { this.buf.push(v & 0xff); return this; }
  i8(v: number) { this.buf.push(v & 0xff); return this; }
  u16(v: number) { this.buf.push(v & 0xff, (v >>> 8) & 0xff); return this; }
  i16(v: number) { return this.u16(v); }
  u32(v: number) { this.buf.push(v & 0xff, (v >>> 8) & 0xff, (v >>> 16) & 0xff, (v >>> 24) & 0xff); return this; }
  i32(v: number) { return this.u32(v); }
  f32(v: number) {
    const b = new Uint8Array(4);
    new DataView(b.buffer).setFloat32(0, v, true);
    for (const x of b) this.buf.push(x);
    return this;
  }
  bytes(b: ArrayLike<number>) { for (let i = 0; i < b.length; i++) this.buf.push(b[i] & 0xff); return this; }
  /** NUL-padded fixed char[N] (cp950). */
  str(s: string, width: number) { return this.bytes(encodeStr(s, width)); }
  /** uint8 length prefix + bytes (no NUL). */
  lpstr(s: string) {
    const raw = enc.encode(s);
    this.u8(raw.length);
    return this.bytes(raw);
  }
  get length() { return this.buf.length; }
  toUint8Array(): Uint8Array { return Uint8Array.from(this.buf); }
}

export class BinReader {
  pos = 0;
  constructor(private readonly data: Uint8Array) {}

  get remaining() { return this.data.length - this.pos; }
  private need(n: number) {
    if (this.pos + n > this.data.length) throw new RangeError(`packet underrun: need ${n} at ${this.pos}/${this.data.length}`);
  }
  u8() { this.need(1); return this.data[this.pos++]; }
  i8() { const v = this.u8(); return v > 127 ? v - 256 : v; }
  u16() { this.need(2); const v = this.data[this.pos] | (this.data[this.pos + 1] << 8); this.pos += 2; return v; }
  i16() { const v = this.u16(); return v > 32767 ? v - 65536 : v; }
  u32() {
    this.need(4);
    const v = (this.data[this.pos] | (this.data[this.pos + 1] << 8) | (this.data[this.pos + 2] << 16) | (this.data[this.pos + 3] << 24)) >>> 0;
    this.pos += 4;
    return v;
  }
  i32() { const v = this.u32(); return v > 0x7fffffff ? v - 0x100000000 : v; }
  f32() {
    this.need(4);
    const v = new DataView(this.data.buffer, this.data.byteOffset + this.pos, 4).getFloat32(0, true);
    this.pos += 4;
    return v;
  }
  bytes(n: number) { this.need(n); const v = this.data.subarray(this.pos, this.pos + n); this.pos += n; return v; }
  skip(n: number) { this.need(n); this.pos += n; return this; }
  str(width: number) { return decodeStr(this.bytes(width)); }
  rest() { return this.bytes(this.remaining); }
}
