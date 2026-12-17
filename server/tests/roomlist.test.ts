/**
 * 3002 room-list framing tests — sub_709E00 assignment map
 * (packet-layout-audit.md §8.6).
 */
import { describe, expect, test } from 'bun:test';
import {
  type Entry6030,
  type RoomRow3002,
  encode6017Op0or4,
  encode6017Op2,
  encode6017Op3,
  encode6030,
  encodeBoolSignal,
  encodeName6132,
  encodeRoomPass6054,
  encodeRoomRow3002,
  encodeUiRefresh6122,
} from '../src/roomlist';

function mkRow(nSlots: number): RoomRow3002 {
  return {
    v110: 0,
    stateIcon: 0,
    name: 'court',
    name17: '',
    roomNo: 7,
    slots: Array.from({ length: nSlots }, () => ({
      side: 0,
      slot84: 0,
      posIcon: 0,
    })),
    capacityIcon: 0,
    undec66: 0,
    practiceBranch: 0,
    watchFlag: 0,
    practiceIcon: 0,
    undec79: 0,
    undec83: 0,
    players: nSlots,
    watchers: 0,
  };
}

describe('encodeRoomRow3002 (correction #9: one room row per frame)', () => {
  test('size = 99+10n; case@4=1; name@12; roomNo@62; n@66', () => {
    const body = encodeRoomRow3002(mkRow(2));
    expect(body.length).toBe(99 + 20);
    const v = new DataView(body.buffer);
    expect(v.getUint32(4, true)).toBe(1); // case = 1 (row arm)
    expect(v.getUint32(62, true)).toBe(7); // 房號
    expect(v.getUint32(66, true)).toBe(2); // 人數 n
    let name = '';
    for (let i = 0; i < 33 && body[12 + i]; i++) {
      name += String.fromCharCode(body[12 + i]!);
    }
    expect(name).toBe('court'); // 房名 at wire@12
  });

  test('slot entries @99: [dw side][w2][dw posIcon] 10B wire', () => {
    const row = mkRow(1);
    row.slots[0] = { side: 1, slot84: 0, posIcon: 0 };
    const body = encodeRoomRow3002(row);
    const v = new DataView(body.buffer);
    expect(v.getUint32(99, true)).toBe(1); // 側 = team
    expect(v.getUint16(103, true)).toBe(0);
    expect(v.getUint32(105, true)).toBe(0); // 位置圖號
  });

  test('players/watchers w2 @95/97', () => {
    const body = encodeRoomRow3002(mkRow(3));
    const v = new DataView(body.buffer);
    expect(v.getUint16(95, true)).toBe(3);
    expect(v.getUint16(97, true)).toBe(0);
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
