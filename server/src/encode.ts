/**
 * S→C body encoder driven by the generated read-sequence descriptors
 * (generated/encoders.ts — from the client's decode-side reads, R55).
 *
 * encodeBody packs field values in wire order (read order = wire order).
 * Numbers encode LE as u32 (size 4) or u16 (size 2); anything else must
 * be a Uint8Array of exactly the field size.
 */
import { S2C_LAYOUTS, S2C_NAMES } from './generated/encoders';

export type FieldValue = number | Uint8Array;

export function encodeBody(code: number, variant: number, values: FieldValue[]): Uint8Array {
  const layouts = S2C_LAYOUTS[code];
  if (!layouts || !layouts[variant]) {
    throw new Error(`no S2C layout for code ${code} variant ${variant}`);
  }
  const sizes = layouts[variant]!;
  if (values.length !== sizes.length) {
    throw new Error(
      `code ${code}: ${values.length} values for ${sizes.length} fields`,
    );
  }
  let total = 0;
  for (const s of sizes) total += s;
  const body = new Uint8Array(total);
  const view = new DataView(body.buffer);
  let off = 0;
  for (let i = 0; i < sizes.length; i++) {
    const size = sizes[i]!;
    const v = values[i]!;
    if (typeof v === 'number') {
      if (size === 4) view.setUint32(off, v >>> 0, true);
      else if (size === 2) view.setUint16(off, v & 0xffff, true);
      else throw new Error(`code ${code} field ${i}: number for size ${size}`);
    } else {
      if (v.length !== size) {
        throw new Error(`code ${code} field ${i}: ${v.length}B for size ${size}`);
      }
      body.set(v, off);
    }
    off += size;
  }
  return body;
}

export function layoutInfo(code: number): { name: string | undefined; variants: number[][] } {
  return { name: S2C_NAMES[code], variants: S2C_LAYOUTS[code] ?? [] };
}
