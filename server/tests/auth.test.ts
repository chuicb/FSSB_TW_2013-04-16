/**
 * Auth-body parser tests — dual assembly shapes from the
 * outbound-fills census (lines 343255ff / 407616).
 */
import { describe, expect, test } from 'bun:test';
import { parseAuthBody } from '../src/auth';

function mkBody205(userId: string, ukey: string): Uint8Array {
  const b = new Uint8Array(205);
  new DataView(b.buffer).setUint32(66, 7, true);
  const enc = (s: string, off: number, len: number) => {
    for (let i = 0; i < Math.min(s.length, len - 1); i++) {
      b[off + i] = s.charCodeAt(i);
    }
  };
  enc(userId, 70, 15);
  enc(ukey, 85, 33);
  return b;
}

describe('parseAuthBody', () => {
  test('205B shape: R54 order UserID[15]@70 → UKey[33]@85', () => {
    const a = parseAuthBody(mkBody205('tester', 'KEY0123456789ABCDEF'));
    expect(a).not.toBeNull();
    expect(a!.shape).toBe('205B');
    expect(a!.userId).toBe('tester');
    expect(a!.uKey).toBe('KEY0123456789ABCDEF');
    expect(a!.slot).toBe(7);
    expect(a!.gamekeyBlock).toBeNull();
    expect(a!.raw.length).toBe(205);
  });

  test('135B shape: GAMEKEY 41B block + UserID@66/UKey37@81', () => {
    const b = new Uint8Array(135);
    b[0] = 0xaa; // gamekey first byte
    for (let i = 0; i < 5; i++) b[66 + i] = 'alice'.charCodeAt(i);
    for (let i = 0; i < 3; i++) b[81 + i] = 'K12'.charCodeAt(i);
    const a = parseAuthBody(b);
    expect(a!.shape).toBe('135B');
    expect(a!.userId).toBe('alice');
    expect(a!.uKey).toBe('K12');
    expect(a!.gamekeyBlock![0]).toBe(0xaa);
    expect(a!.gamekeyBlock!.length).toBe(41);
    expect(a!.raw.length).toBe(135);
  });

  test('short body rejected', () => {
    expect(parseAuthBody(new Uint8Array(20))).toBeNull();
  });

  test('long body: 205B shape wins with raw trimmed to 205', () => {
    const b = mkBody205('x', 'y');
    const long = new Uint8Array(300);
    long.set(b);
    const a = parseAuthBody(long);
    expect(a!.shape).toBe('205B');
    expect(a!.raw.length).toBe(205);
  });
});
