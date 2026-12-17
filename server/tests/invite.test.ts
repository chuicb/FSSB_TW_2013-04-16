/**
 * Room-invite body tests — 4003/3012 (sub_825E40 assembly / §8.10
 * receiver forms, R65).
 */
import { describe, expect, test } from 'bun:test';
import { encodeInvite3012Form1, encodeInvite3012Form2, parseInvite4003 } from '../src/invite';

describe('parseInvite4003', () => {
  test('19B body: kind@0, target@4 NUL-trimmed', () => {
    const body = new Uint8Array(19);
    new DataView(body.buffer).setUint32(0, 1, true);
    for (let i = 0; i < 3; i++) body[4 + i] = 'bob'.charCodeAt(i);
    const got = parseInvite4003(body);
    expect(got!.kind).toBe(1);
    expect(got!.target).toBe('bob');
  });

  test('−1 sentinel and short bodies rejected', () => {
    const body = new Uint8Array(19);
    new DataView(body.buffer).setInt32(0, -1, true);
    expect(parseInvite4003(body)).toBeNull();
    expect(parseInvite4003(new Uint8Array(18))).toBeNull();
  });
});

describe('encodeInvite3012Form2', () => {
  test('23B: kind@0, sender@4, roomID@19', () => {
    const b = encodeInvite3012Form2(0, 'alice', 42);
    expect(b.length).toBe(23);
    const v = new DataView(b.buffer);
    expect(v.getUint32(0, true)).toBe(0);
    expect(b[4]).toBe('a'.charCodeAt(0));
    expect(b[9]).toBe(0); // NUL-padded
    expect(v.getUint32(19, true)).toBe(42);
  });
});

describe('encodeInvite3012Form1 (§8.11 extended — 63B verbatim)', () => {
  test('[dw 1][cp33][dw][w2][5×w2][5×w2] = 63B', () => {
    const rowA = [1, 2, 3, 4, 5];
    const rowB = [10, 20, 30, 40, 50];
    const b = encodeInvite3012Form1('alice', 7, 9, rowA, rowB);
    expect(b.length).toBe(63);
    const v = new DataView(b.buffer);
    expect(v.getUint32(0, true)).toBe(1); // form key
    expect(b[4]).toBe('a'.charCodeAt(0)); // cp33 name
    expect(v.getUint32(37, true)).toBe(7);
    expect(v.getUint16(41, true)).toBe(9);
    expect(v.getUint16(43, true)).toBe(1); // rowA[0]
    expect(v.getUint16(53, true)).toBe(10); // rowB[0]
    expect(v.getUint16(61, true)).toBe(50); // rowB[4]
    expect(() => encodeInvite3012Form1('a', 0, 0, [1], [1, 2, 3, 4, 5])).toThrow();
    expect(() => encodeInvite3012Form1('a', 0, 0, [1, 2, 3, 4, 5], [1])).toThrow();
  });
});
