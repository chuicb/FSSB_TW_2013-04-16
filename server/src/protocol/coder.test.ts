import { describe, expect, test } from 'bun:test';
import { Coder } from './coder';

describe('CTCPPacketCoder handshake and cipher', () => {
  test('S2C 11 fixed offsets and masks', () => {
    const { coder, frame } = Coder.handshake(0x11223344, 0x55667788);
    expect([...frame]).toEqual([
      0,0,0,0,11,0,16,0, 0,0,0, 0xbd,0x81,0x18,0x54,0x9a,0x9d,0x18,0x42, 0,0,0,0,0,
    ]);
    const peer = Coder.fromHandshake(frame.subarray(8));
    expect(peer.skey).toBe(0x11223344);
    expect(peer.ckey).toBe(0x55667788);
    expect(coder.x).toBe(peer.x);
  });

  test('ciphers multiple packet sizes and advances key schedule in both directions', () => {
    const server = new Coder(); server.initKeys(0x11223344, 0x55667788);
    const client = new Coder(); client.initKeys(0x11223344, 0x55667788);
    server.codedC2S = client.codedC2S = true;
    server.codedS2C = client.codedS2C = true;
    for (const payload of [new Uint8Array(), Uint8Array.of(0x61), Uint8Array.of(1,2), Uint8Array.of(1,2,3), Uint8Array.from({length: 17}, (_,i)=>i*13)]) {
      const c2s = client.encodeC2S(15001, payload);
      expect(server.peekC2SFrameLen(c2s.subarray(0,8))).toBe(c2s.length);
      const [cop, cp] = server.decodeC2S(c2s);
      expect(cop).toBe(15001);
      expect([...cp]).toEqual([...payload]);
      const s2c = server.encodeS2C(0x1004, payload);
      expect(client.peekS2CFrameLen(s2c.subarray(0,8))).toBe(s2c.length);
      const [sop, sp] = client.decodeS2C(s2c);
      expect(sop).toBe(0x1004);
      expect([...sp]).toEqual([...payload]);
    }
  });

  test('rejects bad coded sequence tags', () => {
    const a = new Coder(); a.initKeys(1,2); a.codedC2S = true;
    const b = new Coder(); b.initKeys(1,2); b.codedC2S = true;
    const frame = a.encodeC2S(100, Uint8Array.of(7)); frame[0] ^= 1;
    expect(() => b.decodeC2S(frame)).toThrow(/sequence tag mismatch/);
  });
});
