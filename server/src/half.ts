/**
 * 截斷式 half-float（原版 `sub_9A7F70` 編碼 / `sub_A424B0` 解碼）。
 *
 * **不是 IEEE binary16**：bias 是 7 而不是 15。
 *
 *   bit 15      sign
 *   bit 14..11  exponent，bias 7（1<<2<<2 = 4，再 eax+eax-1 → 7）
 *   bit 10..0   mantissa，取 f32 的 mantissa `sar 12`
 *
 * 編碼原版組語（`0x9A7F70`）：
 *   sign = bits >>> 31
 *   exp  = ((bits & 0x7F800000) >>> 23) - 127
 *   mant = bits & 0x7FFFFF
 *   if (exp < -7) return 0
 *   return (sign << 15) | ((exp + 7) << 11) | (mant >> 12)      // sar，截斷
 *
 * 解碼原版組語（`0xA424B0`，mantissa 遮罩 `(1<<10)*2-1 = 0x7FF`）：
 *   if (h == 0) return 0.0
 *   sign = (h & 0x8000) >> 15
 *   exp  = ((h & 0x7FFF) >> 11) - 7
 *   mant = h & 0x7FF
 *   bits = (sign << 31) | ((exp + 127) << 23) | (mant << 12)
 *
 * 因為是**截斷**而非四捨五入，伺服器必須用完全相同算法，
 * 否則往返後座標會差 1 個 LSB。
 */

const BIAS = 7;

export function encodeHalf(f: number): number {
  const dv = new DataView(new ArrayBuffer(4));
  dv.setFloat32(0, f, true);
  const bits = dv.getUint32(0, true);

  const sign = bits >>> 31;
  const exp = ((bits & 0x7f800000) >>> 23) - 127;
  const mant = bits & 0x7fffff;

  if (exp < -BIAS) return 0;                       // 含 0、denormal、極小值

  // 原版沒有做溢位保護；為了與客戶端位元一致也不加。
  return ((sign << 15) | ((exp + BIAS) << 11) | (mant >>> 12)) >>> 0;
}

export function decodeHalf(h: number): number {
  if (h === 0) return 0;
  const sign = (h & 0x8000) >>> 15;
  const exp = ((h & 0x7fff) >>> 11) - BIAS;
  const mant = h & 0x7ff;

  const bits = ((sign << 31) | ((exp + 127) << 23) | (mant << 12)) >>> 0;
  const dv = new DataView(new ArrayBuffer(4));
  dv.setUint32(0, bits, true);
  return dv.getFloat32(0, true);
}
