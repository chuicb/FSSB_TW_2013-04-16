import { describe, expect, test } from 'bun:test';
import { buildZone1004 } from './zone';
import { BinReader } from '../util/binary';

describe('zone wire schemas', () => {
  test('S2C 1004 is the distinct 20-byte zone response', () => {
    const payload = buildZone1004(-4, 1, 2, 3, 4);
    expect(payload.length).toBe(20);
    const r = new BinReader(payload);
    expect([r.i32(), r.i32(), r.i32(), r.i32(), r.i32()]).toEqual([-4, 1, 2, 3, 4]);
    expect(r.remaining).toBe(0);
  });
});
