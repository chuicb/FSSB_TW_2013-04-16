import { describe, expect, test } from 'bun:test';
import { BinReader, BinWriter } from './binary';

describe('binary LE primitives', () => {
  test('round-trips signed, unsigned, float and fixed strings', () => {
    const bytes = new BinWriter().u8(255).i16(-2).u32(0xfedcba98).f32(12.5).str('abc', 5).toUint8Array();
    const r = new BinReader(bytes);
    expect(r.u8()).toBe(255);
    expect(r.i16()).toBe(-2);
    expect(r.u32()).toBe(0xfedcba98);
    expect(r.f32()).toBe(12.5);
    expect(r.str(5)).toBe('abc');
    expect(r.remaining).toBe(0);
  });
  test('rejects packet underrun', () => expect(() => new BinReader(new Uint8Array()).u32()).toThrow(RangeError));
});
