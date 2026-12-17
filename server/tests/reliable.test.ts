/**
 * Reliable-endpoint tests — 32118 delivery reports (tcp.md L44, R69).
 */
import { describe, expect, test } from 'bun:test';
import { ReportCounter, parseReport32118 } from '../src/reliable';
import { encodeAvatarItemList8037Case1 } from '../src/avatar';

describe('parseReport32118', () => {
  test('body 2,4,4: u16 id + 2 × u32 args', () => {
    const body = new Uint8Array(10);
    const view = new DataView(body.buffer);
    view.setUint16(0, 5001, true);
    view.setUint32(2, 0xdeadbeef, true);
    view.setUint32(6, 7, true);
    const got = parseReport32118(body);
    expect(got!.reportedId).toBe(5001);
    expect(got!.arg1).toBe(0xdeadbeef);
    expect(got!.arg2).toBe(7);
  });

  test('short body rejected; counter aggregates', () => {
    expect(parseReport32118(new Uint8Array(9))).toBeNull();
    const counter = new ReportCounter();
    const body = new Uint8Array(10);
    new DataView(body.buffer).setUint16(0, 42, true);
    counter.add(parseReport32118(body)!);
    counter.add(parseReport32118(body)!);
    expect(counter.countOf(42)).toBe(2);
    expect(counter.countOf(99)).toBe(0);
    expect(counter.total()).toBe(2);
  });
});

describe('encodeAvatarItemList8037Case1', () => {
  test('[dw×4][dw count][count × dw IDs]', () => {
    const b = encodeAvatarItemList8037Case1([1, 2, 3, 4], [100, 200]);
    expect(b.length).toBe(20 + 8);
    const v = new DataView(b.buffer);
    expect(v.getUint32(0, true)).toBe(1);
    expect(v.getUint32(12, true)).toBe(4);
    expect(v.getUint32(16, true)).toBe(2); // count
    expect(v.getUint32(20, true)).toBe(100);
    expect(v.getUint32(24, true)).toBe(200);
  });

  test('empty list = 20B header only', () => {
    const b = encodeAvatarItemList8037Case1([0, 0, 0, 0], []);
    expect(b.length).toBe(20);
    expect(new DataView(b.buffer).getUint32(16, true)).toBe(0);
  });
});
