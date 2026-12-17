/**
 * Avatar body tests — 8036/8037/8038/8039 (§8.12, R67).
 */
import { describe, expect, test } from 'bun:test';
import {
  AVATAR_REQ_LENGTHS,
  AvatarStore,
  State8043Store,
  encode8043A,
  encode8043B,
  encode8043C,
  encodeAvatarDelRes8039,
  encodeAvatarRes8037,
  parseAvatarForm8036,
  encodeSpecial8044,
  encodeSpecial8044v2,
  encodeSpecial8052,
  encodeSpecial8054,
  parse8043,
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

  test('8044-Special2: variant-dispatched family (first dw keys)', () => {
    // variant 0: empty frame
    expect(encodeSpecial8044v2(0).length).toBe(4);
    // variant 1: [dw 1][3dw][dw n][n×dw]
    const v1 = encodeSpecial8044v2(1, { mid3: [7, 8, 9], loopValues: [10, 20] });
    expect(v1.length).toBe(4 + 12 + 4 + 8);
    const w1 = new DataView(v1.buffer);
    expect(w1.getUint32(0, true)).toBe(1);
    expect(w1.getUint32(4, true)).toBe(7);
    expect(w1.getUint32(16, true)).toBe(2);  // loop count
    expect(w1.getUint32(20, true)).toBe(10); // loop[0]
    // variant 2: [dw 2][dw v131] + (11 → 2 dw)
    const v2 = encodeSpecial8044v2(2, undefined, { v131: 11, pair2: [1, 2] });
    expect(v2.length).toBe(16);
    expect(new DataView(v2.buffer).getUint32(4, true)).toBe(11);
    const v2b = encodeSpecial8044v2(2, undefined, { v131: 5, pair2: [1, 2] });
    expect(v2b.length).toBe(8); // no pair when v131 != 11
    expect(() => encodeSpecial8044v2(1)).toThrow(); // variant 1 needs data
    expect(() => encodeSpecial8044v2(2)).toThrow();
  });

  test('8044-Special1: [guard][13dw][12dw] = 104B', () => {
    const params = Array.from({ length: 13 }, (_, i) => i + 1);
    const values = Array.from({ length: 12 }, (_, i) => 100 + i);
    const b = encodeSpecial8044(params, values);
    expect(b.length).toBe(104);
    const v = new DataView(b.buffer);
    expect(v.getUint32(0, true)).toBe(0); // guard
    expect(v.getUint32(4, true)).toBe(1); // param 0
    expect(v.getUint32(56, true)).toBe(100); // value 0
    expect(v.getUint32(100, true)).toBe(111); // value 11
    expect(() => encodeSpecial8044([1], values)).toThrow();
    expect(() => encodeSpecial8044(params, [1])).toThrow();
  });

  test('8052: [w2][dw count][count × 54B entries]', () => {
    const block = new Uint8Array(23);
    block[0] = 0x7f;
    const entry = { a: 1, block, b: 2, c: 3, d: 4, words: [5, 6, 7, 8, 9, 10, 11], flag: 0x2a };
    const b = encodeSpecial8052([entry, entry]);
    expect(b.length).toBe(6 + 108);
    const v = new DataView(b.buffer);
    expect(v.getUint32(2, true)).toBe(2); // count
    expect(v.getUint32(6, true)).toBe(1); // entry0 a
    expect(b[10]).toBe(0x7f); // block first byte
    expect(v.getUint16(6 + 39, true)).toBe(5); // word0
    expect(b[6 + 53]).toBe(0x2a); // flag
    expect(v.getUint32(6 + 54, true)).toBe(1); // entry1 starts at +54
    const bad = { ...entry, block: new Uint8Array(22) };
    expect(() => encodeSpecial8052([bad])).toThrow();
  });
});

describe('8043 family (§8.22) — three shapes round-trip', () => {
  const block = new Uint8Array(23).fill(0xab);

  test('variant A: 35B with -1 sentinel', () => {
    const b = encode8043A(block, 7);
    expect(b.length).toBe(35);
    const p = parse8043(b)!;
    expect(p.key).toBe(0);
    expect(p.variant.kind).toBe('A');
    if (p.variant.kind === 'A') {
      expect(p.variant.d27).toBe(7);
      expect(p.variant.d31).toBe(0xffffffff); // -1 sentinel
    }
    expect(p.block23[0]).toBe(0xab);
  });

  test('variant B: 47B with 5 params', () => {
    const b = encode8043B(block, [1, 2, 3, 4, 5]);
    expect(b.length).toBe(47);
    const p = parse8043(b)!;
    expect(p.variant.kind).toBe('B');
    if (p.variant.kind === 'B') expect(p.variant.params).toEqual([1, 2, 3, 4, 5]);
    expect(() => encode8043B(block, [1])).toThrow();
  });

  test('variant C: 82B with mode key and name', () => {
    const b = encode8043C(9, 'alice', block, [10, 20, 30, 40, 50, 60], 2, 0xffffffff, 1, 2);
    expect(b.length).toBe(82);
    const p = parse8043(b)!;
    expect(p.key).toBe(9);
    expect(p.variant.kind).toBe('C');
    if (p.variant.kind === 'C') {
      expect(p.variant.name).toBe('alice');
      expect(p.variant.mode).toBe(2);
      expect(p.variant.d70).toBe(0xffffffff);
      expect(p.variant.d62).toBe(60);
    }
  });

  test('parse rejects short bodies', () => {
    expect(parse8043(new Uint8Array(34))).toBeNull();
  });
});

describe('State8043Store (§8.22)', () => {
  test('per-user per-key storage', () => {
    const store = new State8043Store();
    const block = new Uint8Array(23);
    const a = parse8043(encode8043A(block, 1))!;
    const b = parse8043(encode8043B(block, [1, 2, 3, 4, 5]))!;
    store.put(7, a);
    store.put(7, b);
    store.put(8, a);
    expect(store.get(7, 0)?.variant.kind).toBe('A');
    expect(store.get(7, 1)?.variant.kind).toBe('B');
    expect(store.get(8, 0)?.variant.kind).toBe('A');
    expect(store.get(9, 0)).toBeUndefined();
    expect(store.keysOf(7).sort()).toEqual([0, 1]);
    // same key overwrites
    store.put(7, parse8043(encode8043A(block, 2))!);
    if (store.get(7, 0)!.variant.kind === 'A') {
      expect((store.get(7, 0)!.variant as { d27: number }).d27).toBe(2);
    }
  });
});

describe('8036 five-form parse (R99)', () => {
  test('key-2 create form decodes named slots', () => {
    const body = new Uint8Array(73);
    const v = new DataView(body.buffer);
    v.setUint32(0, 2, true); // key
    v.setUint32(4, 7, true); // state = this+252
    for (let i = 0; i < 4; i++) body[8 + i] = 'lane'.charCodeAt(i);
    v.setUint32(23, 1, true); // position = forward
    v.setUint32(27, 4, true); // charactertype = 女子1
    v.setUint32(31, 2, true); // skincolor
    v.setUint32(35, 180, true); // height
    v.setUint32(43, 3, true); // style
    v.setUint32(59, 1, true); // mode
    const form = parseAvatarForm8036(body)!;
    expect(form.key).toBe(2);
    expect(form.state).toBe(7);
    expect(form.name).toBe('lane');
    expect(form.position).toBe(1);
    expect(form.charactertype).toBe(4);
    expect(form.skincolor).toBe(2);
    expect(form.height).toBe(180);
    expect(form.style).toBe(3);
    expect(form.mode).toBe(1);
  });

  test('key 0/1/3/5 forms parse by length and key', () => {
    const k3 = new Uint8Array(4);
    new DataView(k3.buffer).setUint32(0, 3, true);
    expect(parseAvatarForm8036(k3)!.key).toBe(3);
    const k0 = new Uint8Array(24);
    new DataView(k0.buffer).setUint32(0, 0, true);
    expect(parseAvatarForm8036(k0)!.key).toBe(0);
    const k1 = new Uint8Array(34);
    new DataView(k1.buffer).setUint32(0, 1, true);
    expect(parseAvatarForm8036(k1)!.key).toBe(1);
    const k5 = new Uint8Array(20);
    new DataView(k5.buffer).setUint32(0, 5, true);
    expect(parseAvatarForm8036(k5)!.key).toBe(5);
    expect(parseAvatarForm8036(new Uint8Array(9))).toBeNull();
  });
});
