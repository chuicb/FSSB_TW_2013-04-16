import { describe, expect, test } from 'bun:test';
import { compose, decompose } from './composer';

describe('5-byte inner frame', () => {
  test('round-trips payload/opcode', () => {
    const p = Uint8Array.from([1, 2, 3, 255]);
    const frame = compose(0x1234, p);
    expect([...frame.slice(0, 5)]).toEqual([79, 0x34, 0x12, 4, 0]);
    const decoded = decompose(frame);
    expect(decoded?.[0]).toBe(0x1234);
    expect([...decoded![1]]).toEqual([...p]);
  });
  test('enforces inclusive total-frame bounds and checksum', () => {
    expect(compose(1, new Uint8Array(16379)).length).toBe(16384);
    expect(() => compose(1, new Uint8Array(16380))).toThrow();
    expect(decompose(new Uint8Array(4))).toBeNull();
    expect(decompose(new Uint8Array(16385))).toBeNull();
    const malformed = compose(1, new Uint8Array()); malformed[0] ^= 1;
    expect(decompose(malformed)).toBeNull();
    expect(decompose(compose(1, new Uint8Array()))?.[0]).toBe(1);
  });
});
