import { describe, expect, test } from 'bun:test';
import { BinWriter } from '../util/binary';
import { parse32103 } from './nat';

describe('C2S 32103 NAT report schema', () => {
  test('parses fields at documented offsets and requires the active token', () => {
    const packet = new BinWriter()
      .u32(0x12345678).i8(-2)
      .str('198.51.100.7', 16).u16(4567)
      .str('192.0.2.9', 16).u16(7654)
      .i32(31).i32(4).i32(0)
      .toUint8Array();
    expect(packet.length).toBe(53);
    expect(parse32103(packet, 0x12345678)).toEqual({
      result: -2,
      publicIP: '198.51.100.7', publicPort: 4567,
      localIP: '192.0.2.9', localPort: 7654,
    });
    expect(parse32103(packet, 0x12345679)).toBeNull();
    expect(parse32103(packet.subarray(0, 52), 0x12345678)).toBeNull();
  });
});
