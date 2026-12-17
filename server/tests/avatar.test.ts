/**
 * Avatar body tests — 8036/8037/8038/8039 (§8.12, R67).
 */
import { describe, expect, test } from 'bun:test';
import {
  AVATAR_REQ_LENGTHS,
  AvatarStore,
  encodeAvatarDelRes8039,
  encodeAvatarRes8037,
  encodeSpecial8054,
  parseAvatarReq8036,
} from '../src/avatar';

describe('8036/8037', () => {
  test('five variant lengths accepted, others rejected', () => {
    for (const len of AVATAR_REQ_LENGTHS) {
      expect(parseAvatarReq8036(new Uint8Array(len))).not.toBeNull();
    }
    expect(parseAvatarReq8036(new Uint8Array(5))).toBeNull();
    expect(parseAvatarReq8036(new Uint8Array(0))).toBeNull();
  });

  test('8037 case-2 form: [dw kind=2][dw result]', () => {
    const ok = encodeAvatarRes8037(1);
    expect(ok.length).toBe(8);
    const v = new DataView(ok.buffer);
    expect(v.getUint32(0, true)).toBe(2); // subtype = create result
    expect(v.getInt32(4, true)).toBe(1); // success
    const err = encodeAvatarRes8037(-1);
    expect(new DataView(err.buffer).getInt32(4, true)).toBe(-1);
  });
});

describe('8038/8039', () => {
  test('8039: 3×dw form (4×3 trace)', () => {
    const b = encodeAvatarDelRes8039(0);
    expect(b.length).toBe(12);
    expect(new DataView(b.buffer).getUint32(0, true)).toBe(0);
  });

  test('AvatarStore put/delete/get round-trip', () => {
    const st = new AvatarStore();
    st.put(7, new Uint8Array([1, 2, 3]));
    expect(st.get(7)!.length).toBe(3);
    expect(st.delete(7)).toBe(true);
    expect(st.get(7)).toBeUndefined();
    expect(st.delete(7)).toBe(false);
  });

  test('8054: [dw][dw][12×dw] = 56B', () => {
    const b = encodeSpecial8054(1, 2, Array.from({ length: 12 }, (_, i) => i + 1));
    expect(b.length).toBe(56);
    const v = new DataView(b.buffer);
    expect(v.getUint32(0, true)).toBe(1);
    expect(v.getUint32(4, true)).toBe(2);
    expect(v.getUint32(8, true)).toBe(1);
    expect(v.getUint32(52, true)).toBe(12);
    expect(() => encodeSpecial8054(0, 0, [1])).toThrow(); // exactly 12
  });
});
