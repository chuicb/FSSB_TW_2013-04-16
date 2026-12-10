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
  test('encodes and decodes Traditional Chinese as cp950 without splitting DBCS characters', () => {
    const w = new BinWriter().str('中文', 5).toUint8Array();
    expect([...w]).toEqual([0xa4, 0xa4, 0xa4, 0xe5, 0]);
    expect(new BinReader(w).str(5)).toBe('中文');
    expect([...new BinWriter().str('中', 2).toUint8Array()]).toEqual([0, 0]);
    expect([...new BinWriter().str('中', 1).toUint8Array()]).toEqual([0]);
  });
  test('rejects too-long uint8 length-prefixed strings', () => {
    expect(() => new BinWriter().lpstr('中'.repeat(128))).toThrow(RangeError);
  });
  test('rejects packet underrun', () => expect(() => new BinReader(new Uint8Array()).u32()).toThrow(RangeError));
});
