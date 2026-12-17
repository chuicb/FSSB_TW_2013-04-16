/**
 * Runtime body decoder driven by the generated descriptors
 * (generated/parsers.ts — from the outbound-fills mechanical census).
 *
 * decodeBody picks the variant whose fields best fit the body length
 * (all fields within bounds, maximal field count), then slices values.
 * Codes without a generated descriptor decode as raw-only.
 */
import { CODE_NAMES, PARSERS, type BodyVariant, type FieldSpec } from './generated/parsers';

export interface DecodedField {
  off: number;
  len: number;
  kind: FieldSpec['kind'];
  /** unsigned LE value for u32/u16; hex string for bytes. */
  value: number | string;
}

export interface DecodedBody {
  code: number;
  name: string | undefined;
  variant: BodyVariant | null;
  fields: DecodedField[];
  raw: Uint8Array;
}

function sliceValue(body: Uint8Array, f: FieldSpec): number | string {
  const view = new DataView(body.buffer, body.byteOffset + f.off, f.len);
  if (f.kind === 'u32') return view.getUint32(0, true);
  if (f.kind === 'u16') return view.getUint16(0, true);
  let hex = '';
  for (let i = 0; i < f.len; i++) {
    hex += body[f.off + i]!.toString(16).padStart(2, '0');
  }
  return hex;
}

function fitScore(v: BodyVariant, bodyLen: number): [number, number] {
  let n = 0;
  let extent = 0;
  for (const f of v.fields) {
    if (f.off + f.len > bodyLen) return [-1, -1];
    n++;
    extent = Math.max(extent, f.off + f.len);
  }
  return [n, extent];
}

export function decodeBody(code: number, body: Uint8Array): DecodedBody {
  const candidates = PARSERS[code];
  let best: BodyVariant | null = null;
  let bestScore: [number, number] = [-1, -1];
  if (candidates) {
    for (const v of candidates) {
      const s = fitScore(v, body.length);
      if (s[0] > bestScore[0] || (s[0] === bestScore[0] && s[1] > bestScore[1])) {
        best = v;
        bestScore = s;
      }
    }
  }
  const bestN = bestScore[0];
  const fields: DecodedField[] = [];
  if (best && bestN > 0) {
    for (const f of best.fields) {
      if (f.off + f.len > body.length) continue;
      fields.push({ ...f, value: sliceValue(body, f) });
    }
  }
  return {
    code,
    name: CODE_NAMES[code],
    variant: bestN > 0 ? best : null,
    fields,
    raw: body,
  };
}
