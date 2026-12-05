/**
 * 內層封包的欄位編解碼。
 *
 * 對應 `PROTOCOL_SPEC.md` §2.1 的序列化原語，全部小端：
 *
 *   u8/i8   1 byte      u16/i16  2 bytes
 *   u32/i32 4 bytes     f32      4 bytes
 *   bytes   n bytes（長度由前一個欄位決定）   str  n bytes UTF-8
 *
 * ## 壓縮開關
 *
 * `dword_11B696C`（練習模式 1001）與 `dword_11B6A68`（對戰 1003/1004/1007…）
 * 為 0 時，位置欄位是 f32；不為 0 時換成 16-bit half-float（見 `half.ts`）。
 * 因此同一份欄位描述在兩種模式下產生兩種長度，這就是 spec 裡每個 op 都有
 * 「壓縮開 / 壓縮關」兩行的原因。
 */

import { decodeHalf, encodeHalf } from './half.ts';

export type FieldType =
  | 'u8' | 'i8' | 'u16' | 'i16' | 'u32' | 'i32'
  | 'f32'
  | 'half'
  | `bytes:${string}`      // 長度取自先前讀到的某欄位（變長）
  /**
   * 固定 N bytes 的緩衝區，例如 6633 的 15 bytes GUID。
   *
   * `bytes:15` 這種「ref 是數字」的形式就是固定長度；ref 不是數字時才當成
   * 「先前的某個欄位名」。這樣兩者可以共用同一個型別字串。
   */
  | `bytes:${number}`
  | `str:${string}`;

export interface Field {
  /** 欄位名稱（語意已知時有值，否則用 `f0`、`f1`…） */
  name: string;
  type: FieldType;
  /** 註解：原始反編譯碼的位置或用途 */
  note?: string;
}

export class Reader {
  private b: Uint8Array;
  private o = 0;
  private vars: Record<string, number> = {};
  /** 壓縮模式：f32 欄位改讀 half */
  compressed: boolean;

  constructor(b: Uint8Array, compressed = false) {
    this.b = b;
    this.compressed = compressed;
  }

  get offset() { return this.o; }
  get remaining() { return this.b.length - this.o; }

  private dv(): DataView {
    // DataView 從整段 buffer 起算，offset 由呼叫端的 index 決定；
    // 但若 b 是 subarray（有 byteOffset），必須把它算進去。
    return new DataView(this.b.buffer, this.b.byteOffset, this.b.byteLength);
  }

  u8() { const v = this.b[this.o++]; return v; }
  i8() { const v = new DataView(this.b.buffer, this.b.byteOffset).getInt8(this.o); this.o += 1; return v; }
  u16() { const v = this.dv().getUint16(this.o, true); this.o += 2; return v; }
  i16() { const v = this.dv().getInt16(this.o, true); this.o += 2; return v; }
  u32() { const v = this.dv().getUint32(this.o, true); this.o += 4; return v; }
  i32() { const v = this.dv().getInt32(this.o, true); this.o += 4; return v; }
  /** 讀 f32；壓縮模式開啟時自動改讀 16-bit half（與 Writer.f32 對稱）。 */
  f32() { return this.compressed ? this.half() : this.rawF32(); }
  /** 永遠讀 4 bytes 的 f32（不受壓縮旗標影響）。 */
  rawF32() { const v = this.dv().getFloat32(this.o, true); this.o += 4; return v; }
  /** 別名，語意更清楚。 */
  coord() { return this.f32(); }
  /** 讀 16-bit half（先用 u16 取出原始值，避免再走 DataView）。 */
  half() {
    const raw = this.b[this.o] | (this.b[this.o + 1] << 8);
    this.o += 2;
    return decodeHalf(raw);
  }

  bytes(n: number) { const v = this.b.subarray(this.o, this.o + n); this.o += n; return v; }
  str(n: number) { return new TextDecoder().decode(this.bytes(n)); }

  /** 依欄位描述讀一整個結構。回傳「名稱 → 值」物件。 */
  struct(fields: Field[]): Record<string, any> {
    const out: Record<string, any> = {};
    for (const f of fields) out[f.name] = this.readField(f);
    return out;
  }

  readField(f: Field): any {
    const [kind, ref] = f.type.split(':') as [string, string?];
    let v: any;
    switch (kind) {
      case 'u8': v = this.u8(); break;
      case 'i8': v = this.i8(); break;
      case 'u16': v = this.u16(); break;
      case 'i16': v = this.i16(); break;
      case 'u32': v = this.u32(); break;
      case 'i32': v = this.i32(); break;
      case 'f32': v = this.coord(); break;
      case 'half': v = this.half(); break;
      case 'bytes': {
        const n = /^\d+$/.test(ref ?? '') ? Number(ref) : (this.vars[ref!] ?? 0);
        v = this.bytes(n);
        break;
      }
      case 'str': v = this.str(this.vars[ref!] ?? 0); break;
      default: throw new Error(`unknown field type ${f.type}`);
    }
    this.vars[f.name] = typeof v === 'number' ? v : v.length;
    return v;
  }
}

export class Writer {
  private parts: Uint8Array[] = [];
  private len = 0;
  private vars: Record<string, number> = {};
  compressed: boolean;

  constructor(compressed = false) {
    this.compressed = compressed;
  }

  private push(b: Uint8Array) { this.parts.push(b); this.len += b.length; return this; }
  private num(n: number, bytes: number, signed = false) {
    const b = new Uint8Array(bytes);
    // 手動拆 byte，避免 DataView 端序差異造成的隱性錯誤
    const v = signed ? Math.trunc(n) : (n >>> 0);
    for (let i = 0; i < bytes; i++) b[i] = (signed ? (v >> (8 * i)) : (v >>> (8 * i))) & 0xff;
    return this.push(b);
  }

  u8(v: number) { return this.num(v & 0xff, 1); }
  i8(v: number) { return this.num(v, 1, true); }
  u16(v: number) { return this.num(v & 0xffff, 2); }
  i16(v: number) { return this.num(v, 2, true); }
  u32(v: number) { return this.num(v >>> 0, 4); }
  i32(v: number) { return this.num(v | 0, 4); }
  f32(v: number) {
    if (this.compressed) return this.u16(encodeHalf(v));
    const b = new Uint8Array(4);
    const dv = new DataView(b.buffer);
    dv.setFloat32(0, v, true);
    // 明確由 dv 取值再寫回，不依賴 buffer 端序假設
    const u = dv.getUint32(0, true);
    b[0] = u & 0xff; b[1] = (u >>> 8) & 0xff; b[2] = (u >>> 16) & 0xff; b[3] = (u >>> 24) & 0xff;
    return this.push(b);
  }
  half(v: number) { return this.u16(encodeHalf(v)); }
  bytes(v: Uint8Array) { return this.push(v); }
  str(v: string) { return this.push(new TextEncoder().encode(v)); }

  struct(fields: Field[], values: Record<string, any>): this {
    for (const f of fields) {
      const [kind, ref] = f.type.split(':') as [string, string?];
      const v = values[f.name];
      switch (kind) {
        case 'u8': this.u8(v); break;
        case 'i8': this.i8(v); break;
        case 'u16': this.u16(v); break;
        case 'i16': this.i16(v); break;
        case 'u32': this.u32(v); break;
        case 'i32': this.i32(v); break;
        case 'f32': this.f32(v); break;
        case 'half': this.half(v); break;
        case 'bytes': this.bytes(v); break;
        case 'str': this.str(v); break;
        default: throw new Error(`unknown field type ${f.type}`);
      }
      this.vars[f.name] = typeof v === 'number' ? v : v.length;
    }
    return this;
  }

  build(): Uint8Array {
    const o = new Uint8Array(this.len);
    let k = 0;
    for (const p of this.parts) { o.set(p, k); k += p.length; }
    return o;
  }
}
