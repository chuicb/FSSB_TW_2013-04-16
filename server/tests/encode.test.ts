/**
 * S→C encoder tests — read-sequence descriptors (R55 handler_reads).
 */
import { describe, expect, test } from 'bun:test';
import { encodeBody, layoutInfo } from '../src/encode';
import { S2C_LAYOUTS } from '../src/generated/encoders';

describe('encodeBody', () => {
  test('generated table covers 166 read-sequence codes (strict extraction)', () => {
    // R62 strict extraction = 73; dispatch-table expansions grew the set
    // (R102 +9, R103 +17, R104 hex sweep +7), R105 census fixes +60
    // (underscore-returning handler bodies were invisible; (_BYTE *) cast
    // reads had no width rule) — regen with tools/audit/gen_s2c.py.
    expect(Object.keys(S2C_LAYOUTS).length).toBe(166);
  });

  test('3002 room-list layout packs in wire order', () => {
    const sizes = S2C_LAYOUTS[3002]![0]!;
    const values = sizes.map((s) => (s === 4 ? 1 : s === 2 ? 2 : new Uint8Array(s)));
    const body = encodeBody(3002, 0, values);
    let total = 0;
    for (const s of sizes) total += s;
    expect(body.length).toBe(total);
    // first field is u32=1 (LE)
    expect(new DataView(body.buffer).getUint32(0, true)).toBe(1);
  });

  test('field count mismatch rejected', () => {
    expect(() => encodeBody(3002, 0, [1])).toThrow();
  });

  test('wrong byte length rejected', () => {
    const sizes = S2C_LAYOUTS[3002]![0]!;
    const values = sizes.map((s) => (s === 4 ? 1 : s === 2 ? 2 : new Uint8Array(s + 1)));
    expect(() => encodeBody(3002, 0, values)).toThrow();
  });

  test('unknown code rejected; layoutInfo reports name', () => {
    expect(() => encodeBody(99999, 0, [])).toThrow();
    const info = layoutInfo(3002);
    expect(info.name).toBe('S2C_ROOM_INFO');
    expect(info.variants.length).toBeGreaterThanOrEqual(1);
  });
});
