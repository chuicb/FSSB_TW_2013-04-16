import { describe, expect, test } from 'bun:test';
import { decodeF16, encodeF16 } from './float16';

describe('client float16 bit codec', () => {
  test('matches pinned specimens', () => {
    expect(encodeF16(12)).toBe(0x5400);
    expect(encodeF16(4)).toBe(0x4800);
    expect(encodeF16(512)).toBe(0x8000);
    expect(encodeF16(600)).toBe(0x8160);
    expect(encodeF16(8191)).toBe(0x9fff);
    expect(decodeF16(0x8000)).toBe(-0.0078125);
    expect(decodeF16(0x9fff)).toBeCloseTo(-0.124969, 5);
  });
  test('flushes sub-range and preserves sign for representable values', () => {
    expect(encodeF16(0.003)).toBe(0);
    expect(encodeF16(-12)).toBe(0xd400);
  });
});
