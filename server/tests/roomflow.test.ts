/**
 * Room-flow result body tests — §8.7 mechanical layouts.
 */
import { describe, expect, test } from 'bun:test';
import {
  RoomState,
  encodeCreateRoomResult,
  encodeJoinRoomResult,
} from '../src/roomflow';

describe('roomflow bodies', () => {
  test('3006: kind@0, slot@4, ErrorCode@8 (12B)', () => {
    const b = encodeCreateRoomResult(1, 7, 0);
    expect(b.length).toBe(12);
    const v = new DataView(b.buffer);
    expect(v.getUint32(0, true)).toBe(1);
    expect(v.getUint32(4, true)).toBe(7);
    expect(v.getUint32(8, true)).toBe(0);
  });

  test('3008: mode@0, seat@4, flag@8, ErrorCode@12 (16B)', () => {
    const ok = encodeJoinRoomResult(1, 2, 0, 0);
    expect(ok.length).toBe(16);
    const v = new DataView(ok.buffer);
    expect(v.getUint32(0, true)).toBe(1);
    expect(v.getUint32(4, true)).toBe(2);
    expect(v.getUint32(12, true)).toBe(0);
    // error form: seat −1 sentinel, ErrorCode −20 (§8.7 switch family)
    const err = encodeJoinRoomResult(0, -1, 0, -20);
    const v2 = new DataView(err.buffer);
    expect(v2.getUint32(4, true)).toBe(0xffffffff);
    expect(v2.getInt32(12, true)).toBe(-20);
  });
});

describe('RoomState', () => {
  test('create → list → join', () => {
    const st = new RoomState();
    const r = st.create('court', 100);
    expect(r.id).toBe(1);
    expect(st.list()).toHaveLength(1);
    const j = st.join(1, 200);
    expect(j!.members).toEqual([100, 200]);
    expect(st.join(99, 300)).toBeNull();
    expect(st.get(1)!.name).toBe('court');
  });
});
