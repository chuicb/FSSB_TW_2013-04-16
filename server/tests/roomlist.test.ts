/**
 * 3002 room-list framing tests — sub_709E00 assignment map
 * (packet-layout-audit.md §8.6).
 */
import { describe, expect, test } from 'bun:test';
import {
  COUNT_OFFSET,
  ENTRY_LEN,
  HEADER_CHAIN_LEN,
  PREAMBLE_DWORDS,
  type Entry6030,
  encode6017Op0or4,
  encode6017Op2,
  encode6017Op3,
  encode6030,
  encodeBoolSignal,
  encodeName6132,
  encodeRoomList,
  encodeRoomPass6054,
  encodeUiRefresh6122,
  type RoomEntry,
} from '../src/roomlist';

function mkEntry(seed: number): RoomEntry {
  return {
    a: seed,
    b: seed & 0xffff,
    c: seed + 1,
  };
}

describe('encodeRoomList', () => {
  test('empty list = preamble + header only, count=0', () => {
    const body = encodeRoomList('', []);
    expect(body.length).toBe(PREAMBLE_DWORDS * 4 + HEADER_CHAIN_LEN);
    const view = new DataView(body.buffer, body.byteOffset);
    expect(view.getUint32(PREAMBLE_DWORDS * 4 + COUNT_OFFSET, true)).toBe(0);
  });

  test('name lands at chain@4 (33B NUL-padded)', () => {
    const body = encodeRoomList('hall', []);
    const off = PREAMBLE_DWORDS * 4 + 4;
    expect(body[off]).toBe('h'.charCodeAt(0));
    expect(body[off + 3]).toBe('l'.charCodeAt(0));
    expect(body[off + 4]).toBe(0);
    expect(body[off + 32]).toBe(0);
  });

  test('N entries: size formula + count + entry field offsets (10B each)', () => {
    const body = encodeRoomList('x', [mkEntry(5), mkEntry(9)]);
    expect(body.length).toBe(PREAMBLE_DWORDS * 4 + HEADER_CHAIN_LEN + 2 * ENTRY_LEN);
    const view = new DataView(body.buffer, body.byteOffset);
    expect(view.getUint32(PREAMBLE_DWORDS * 4 + COUNT_OFFSET, true)).toBe(2);
    const e0 = PREAMBLE_DWORDS * 4 + HEADER_CHAIN_LEN;
    expect(view.getUint32(e0, true)).toBe(5);
    expect(view.getUint16(e0 + 4, true)).toBe(5);
    expect(view.getUint32(e0 + 6, true)).toBe(6);
    // second entry starts exactly ENTRY_LEN (10B) later
    const e1 = e0 + ENTRY_LEN;
    expect(view.getUint32(e1, true)).toBe(9);
    expect(view.getUint32(e1 + 6, true)).toBe(10);
  });
});

describe('encode6030 (§8.18 room-user-state)', () => {
  test('entry layout: count + 121+8n bytes per entry', () => {
    const entry = {
      name: 'alice',
      flags: [1, 2] as [number, number],
      head4: [10, 20, 30, 40],
      mid1: 50,
      equip14: Array.from({ length: 14 }, (_, i) => i + 1),
      tail5: [7, 8, 9, 10, 11],
      items: [[100, 200] as [number, number], [300, 400] as [number, number]],
      final: 99,
    };
    const b = encode6030([entry]);
    expect(b.length).toBe(4 + 121 + 16);
    const v = new DataView(b.buffer);
    expect(v.getUint32(0, true)).toBe(1); // count
    expect(b[4]).toBe('a'.charCodeAt(0)); // name
    expect(b[19]).toBe(1); // flags[0]
    expect(v.getUint32(21, true)).toBe(10); // head4[0]
    expect(v.getUint32(37, true)).toBe(50); // mid1
    expect(v.getUint32(41, true)).toBe(1); // equip[0]
    expect(v.getUint32(97, true)).toBe(7); // tail5[0]
    expect(v.getUint32(117, true)).toBe(2); // item count
    expect(v.getUint32(121, true)).toBe(100); // item0.a
    expect(v.getUint32(137, true)).toBe(99); // final
  });

  test('invariants enforced', () => {
    const base = {
      name: 'a', flags: [0, 0] as [number, number], head4: [0, 0, 0, 0],
      mid1: 0, equip14: new Array(14).fill(0), tail5: [0, 0, 0, 0, 0],
      items: [], final: 0,
    };
    expect(() => encode6030([{ ...base, head4: [1] }])).toThrow();
    expect(() => encode6030([{ ...base, equip14: [1] }])).toThrow();
    expect(() => encode6030([{ ...base, tail5: [1] }])).toThrow();
  });
});

describe('6087/6090/6122/6132 small frames (§8.20, R93 codes)', () => {
  test('boolean signal: [dw bool@0] = 4B', () => {
    const on = encodeBoolSignal(true);
    expect(on.length).toBe(4);
    expect(new DataView(on.buffer).getUint32(0, true)).toBe(1);
    expect(new DataView(encodeBoolSignal(false).buffer).getUint32(0, true)).toBe(0);
  });

  test('6122 zero-wire refresh: empty body', () => {
    expect(encodeUiRefresh6122().length).toBe(0);
  });

  test('6132 name frame: [15B name@0]', () => {
    const b = encodeName6132('alice');
    expect(b.length).toBe(15);
    expect(b[0]).toBe('a'.charCodeAt(0));
    expect(b[4]).toBe('e'.charCodeAt(0));
    expect(b[5]).toBe(0); // NUL-padded
    const long = encodeName6132('x'.repeat(20));
    expect(long.length).toBe(15); // capped at 15B
  });
});

describe('encodeRoomPass6054 (§8.23 room-password)', () => {
  test('[17B password@0] with NUL padding', () => {
    const b = encodeRoomPass6054('secret');
    expect(b.length).toBe(17);
    expect(b[0]).toBe('s'.charCodeAt(0));
    expect(b[5]).toBe('t'.charCodeAt(0));
    expect(b[6]).toBe(0); // NUL-padded
    const long = encodeRoomPass6054('x'.repeat(20));
    expect(long.length).toBe(17); // capped at 17B
  });
});

describe('6017 op arms (room-roster.md)', () => {
  test('op0/4 header-only 8B, op3 name arm 23B', () => {
    for (const op of [0, 4] as const) {
      const body = encode6017Op0or4(op, 3);
      expect(body.length).toBe(8);
      const v = new DataView(body.buffer);
      expect(v.getUint32(0, true)).toBe(op);
      expect(v.getUint32(4, true)).toBe(3);
    }
    const op3 = encode6017Op3('B');
    expect(op3.length).toBe(23);
    expect(new DataView(op3.buffer).getUint32(0, true)).toBe(3);
    expect(op3[8]).toBe('B'.charCodeAt(0));
  });

  test('op2 hit arm = 43B with team/chief/slot updates', () => {
    const body = encode6017Op2({
      teamId: 0,
      gameId: 'B',
      chief: 2,
      slot704: 0,
      slot708: 0,
      slot710: 0,
      clubLogo: 0,
      slotNum: 1,
    });
    expect(body.length).toBe(43);
    const v = new DataView(body.buffer);
    expect(v.getUint32(0, true)).toBe(2); // op
    expect(v.getUint32(4, true)).toBe(0); // new team
    expect(body[8]).toBe('B'.charCodeAt(0));
    expect(v.getUint32(23, true)).toBe(2); // chief=2 (room.md example)
    expect(v.getUint32(39, true)).toBe(1); // slotNum
  });
});
