import { describe, expect, test } from 'bun:test';
import { buildZone1004, heartbeatTick } from './zone';
import { BinReader } from '../util/binary';

describe('zone wire schemas', () => {
  test('primary keepalive never leaks onto plaintext observer transport', () => {
    const sent: number[] = [];
    const observer = { observerTransport: true, send(op: number) { sent.push(op); } } as never;
    const primary = { observerTransport: false, send(op: number) { sent.push(op); } } as never;
    heartbeatTick(observer, 60_000);
    heartbeatTick(primary, 60_000);
    expect(sent).toEqual([20000]);
  });

  test('S2C 1004 is the distinct 20-byte zone response', () => {
    const payload = buildZone1004(-4, 1, 2, 3, 4);
    expect(payload.length).toBe(20);
    const r = new BinReader(payload);
    expect([r.i32(), r.i32(), r.i32(), r.i32(), r.i32()]).toEqual([-4, 1, 2, 3, 4]);
    expect(r.remaining).toBe(0);
  });
});
