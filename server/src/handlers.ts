/**
 * opcode → handler 對照表。
 *
 * 起始只放一個示範：1001（進入大廳）。其餘 opcode 請依
 * `PROTOCOL_SPEC.md` §5 的欄位表逐一實作。
 */
import type { Socket } from 'node:net';
import type { Coder } from './coder.ts';

export interface Ctx {
  conn: { sid: string; coder: Coder; sock: Socket };
  op: number;
  payload: Uint8Array;
  /** 直接送出一個 S2C 封包（已自動加密） */
  reply: (op: number, body: Uint8Array) => void;
}

export type Handler = (ctx: Ctx) => void;

/** 讀取器：對應 §2.1 的序列化原語（小端）。 */
export class Reader {
  private b: Uint8Array;
  private o = 0;
  constructor(b: Uint8Array) { this.b = b; }
  get offset() { return this.o; }
  get remaining() { return this.b.length - this.o; }
  u8() { return this.b[this.o++]; }
  u16() { const v = this.b[this.o] | (this.b[this.o + 1] << 8); this.o += 2; return v; }
  u32() { const v = (this.b[this.o] | (this.b[this.o+1] << 8) | (this.b[this.o+2] << 16) | (this.b[this.o+3] << 24)) >>> 0; this.o += 4; return v; }
  f32() { const v = new DataView(this.b.buffer, this.b.byteOffset + this.o, 4).getFloat32(0, true); this.o += 4; return v; }
  bytes(n: number) { const v = this.b.subarray(this.o, this.o + n); this.o += n; return v; }
  str(n: number) { return new TextDecoder().decode(this.bytes(n)); }
}

/** 寫入器：對應 composer 的寫入序。 */
export class Writer {
  private parts: Uint8Array[] = [];
  private len = 0;
  private push(b: Uint8Array) { this.parts.push(b); this.len += b.length; return this; }
  u8(v: number) { return this.push(new Uint8Array([v & 0xff])); }
  u16(v: number) { return this.push(new Uint8Array([v & 0xff, (v >>> 8) & 0xff])); }
  u32(v: number) { const b = new Uint8Array(4); new DataView(b.buffer).setUint32(0, v >>> 0, true); return this.push(b); }
  f32(v: number) { const b = new Uint8Array(4); new DataView(b.buffer).setFloat32(0, v, true); return this.push(b); }
  bytes(v: Uint8Array) { return this.push(v); }
  build() { const o = new Uint8Array(this.len); let k = 0; for (const p of this.parts) { o.set(p, k); k += p.length; } return o; }
}

export const dispatch = new Map<number, Handler>();

// ---- 示範 handler ------------------------------------------------------
// 1001「進入大廳」：客戶端送 locale/版本等，這裡只記錄並回一包空的確認。
dispatch.set(1001, (ctx) => {
  const r = new Reader(ctx.payload);
  const fields: number[] = [];
  while (r.remaining >= 4) fields.push(r.u32());
  console.log(`[1001] ${ctx.conn.sid} 收到 ${fields.length} 個 u32: ${fields.map((v) => v.toString(16)).join(',')}`);
  // 真實伺服器需依 §5 的 1001 S2C 欄位回覆；此處留空。
});
