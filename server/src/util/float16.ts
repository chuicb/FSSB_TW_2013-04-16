/**
 * Custom FSSB float16 codec — `[1s | 4e (bias 7) | 11m]`.
 * Bit-exact port of encoder `sub_9A7F70` (0x009A7F70) and decoder `sub_A424B0`
 * (0x00A424B0); Vol 01 §4.1.
 *
 * Key properties (defect 92 — the old doc's masked encoder was wrong):
 *  - the encoder computes `e16 = ieee_exp - 7` and shifts it into bits 11..15
 *    with NO `& 0x0F`: `e16 >= 16` spills into the SIGN bit (512.0 -> 0x8000);
 *  - `e16 < 0` flushes to 0;
 *  - the decoder masks the exponent with `(h & 0x7FFF) >> 11` and takes the
 *    sign from bit 15, so spilled values decode as sign-flipped tiny magnitudes.
 *
 * Specimen table (Vol 01 §4.1, all verified):
 *   12.0 -> 0x5400   4.0 -> 0x4800   512.0 -> 0x8000 -> -0.0078125
 *   600.0 -> 0x8160  8191.0 -> 0x9FFF -> -0.124969
 */

export function encodeF16(v: number): number {
  if (v === 0) return 0;
  const dv = new DataView(new ArrayBuffer(4));
  dv.setFloat32(0, v, false);
  const be = dv.getUint32(0, false);
  const sign = be >>> 31;
  const e8 = ((be >>> 23) & 0xff) - 127;
  const mant11 = ((be & 0x7fffff) >>> 12) & 0x7ff; // truncating >>12
  const e4 = e8 + 7;
  if (e4 < 0) return 0; // flush below 2^-7
  // no mask on e4 — sign spill is by design
  return (((sign << 15) | (e4 << 11) | mant11) & 0xffff) >>> 0;
}

export function decodeF16(h: number): number {
  const sign = (h & 0x8000) ? -1 : 1;
  const e4 = (h & 0x7fff) >>> 11;
  const mant = h & 0x7ff;
  const exp = e4 - 7;
  return sign * (1 + mant / 2048) * Math.pow(2, exp);
}
