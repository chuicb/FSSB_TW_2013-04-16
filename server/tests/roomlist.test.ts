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
  encodeRoomList,
  type RoomEntry,
} from '../src/roomlist';

function mkEntry(seed: number): RoomEntry {
  return {
    a: seed,
    b: seed & 0xffff,
    c: seed + 1,
    d: seed + 2,
    blocks: Array.from({ length: 6 }, (_, i) => {
      const b = new Uint8Array(172);
      b[0] = (seed + i) & 0xff;
      return b;
    }),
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

  test('N entries: size formula + count + entry field offsets', () => {
    const body = encodeRoomList('x', [mkEntry(5), mkEntry(9)]);
    expect(body.length).toBe(PREAMBLE_DWORDS * 4 + HEADER_CHAIN_LEN + 2 * ENTRY_LEN);
    const view = new DataView(body.buffer, body.byteOffset);
    expect(view.getUint32(PREAMBLE_DWORDS * 4 + COUNT_OFFSET, true)).toBe(2);
    const e0 = PREAMBLE_DWORDS * 4 + HEADER_CHAIN_LEN;
    expect(view.getUint32(e0, true)).toBe(5);
    expect(view.getUint16(e0 + 4, true)).toBe(5);
    expect(view.getUint32(e0 + 6, true)).toBe(6);
    expect(body[e0 + 10]).toBe(5); // first 172B block first byte
    expect(body[e0 + 10 + 4 * 172 + 4]).toBe(9); // tail block (5+4=9)
    // second entry starts exactly ENTRY_LEN later
    const e1 = e0 + ENTRY_LEN;
    expect(view.getUint32(e1, true)).toBe(9);
  });

  test('bad entry shape rejected', () => {
    const bad = mkEntry(1);
    bad.blocks = bad.blocks.slice(0, 5);
    expect(() => encodeRoomList('x', [bad])).toThrow();
  });
});
