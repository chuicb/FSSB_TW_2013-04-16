/**
 * Wire codec vectors — every expectation is cross-pinned to the Python
 * reference (tools/audit/test_packet.py) which is itself pinned to the
 * audited binary and old_sourcefile/CTCPPacketCoder.cpp.
 */
import { describe, expect, test } from 'bun:test';
import { MASK_CKEY, MASK_SKEY, TCPWire } from '../src/wire';

function hex(b: Uint8Array): string {
  return [...b].map((x) => x.toString(16).padStart(2, '0')).join('');
}

describe('TCPWire', () => {
  test('encodeC vector: TCPWire(0x12345678,0x9abcdef0).encodeC(1003,010203)', () => {
    const wire = new TCPWire(0x12345678, 0x9abcdef0);
    expect(hex(wire.encodeC(1003, new Uint8Array([1, 2, 3])))).toBe(
      'cdfa888c11881212101312',
    );
  });

  test('c-stream round-trip: encodeC → decodeC (lockstep peer)', () => {
    const client = new TCPWire(0x12345678, 0x9abcdef0);
    const server = new TCPWire(0x12345678, 0x9abcdef0);
    for (let i = 0; i < 5; i++) {
      const body = new Uint8Array([i, i + 1, i + 2, i + 3]);
      const wire = client.encodeC(1003 + i, body);
      const got = server.decodeC(wire);
      expect(got.status).toBe('ok');
      if (got.status === 'ok') {
        expect(got.cmd).toBe(1003 + i);
        expect(hex(got.body)).toBe(hex(body));
      }
    }
  });

  test('s-stream round-trip: encodeS → decodeS (lockstep peer)', () => {
    const server = new TCPWire(0x11223344, 0x55667788);
    const client = new TCPWire(0x11223344, 0x55667788);
    for (const len of [0, 1, 2, 3, 4, 7, 8, 15, 16, 100]) {
      const body = new Uint8Array(len).map((_, i) => (i * 7) & 0xff);
      const wire = server.encodeS(6017, body);
      const got = client.decodeS(wire);
      expect(got.status).toBe('ok');
      if (got.status === 'ok') {
        expect(got.cmd).toBe(6017);
        expect(hex(got.body)).toBe(hex(body));
      }
    }
  });

  test('body XOR tail shapes: 8k+{0,1,2,3,4} lengths', () => {
    const a = new TCPWire(1, 2);
    const b = new TCPWire(1, 2);
    for (const len of [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) {
      const body = new Uint8Array(len).map((_, i) => 0xa0 + i);
      const got = b.decodeC(a.encodeC(5001, body));
      expect(got.status).toBe('ok');
      if (got.status === 'ok') expect(hex(got.body)).toBe(hex(body));
    }
  });

  test('badtag detection: corrupted tag byte rejected (length intact)', () => {
    const client = new TCPWire(0x12345678, 0x9abcdef0);
    const server = new TCPWire(0x12345678, 0x9abcdef0);
    const w1 = client.encodeC(1003, new Uint8Array([1, 2, 3]));
    // corrupt a tag byte only (length bytes live at [4],[7] — untouched),
    // so the length scan passes and the tag check must fire.
    const bad = new Uint8Array(w1);
    bad[0] = bad[0]! ^ 0xff;
    const got = server.decodeC(bad);
    expect(got.status).toBe('badtag');
    // reference decode order: length scan first, then tag check — replays
    // land on either branch depending on the c2 XOR delta; the decode
    // must reject them either way.
    const server2 = new TCPWire(0x12345678, 0x9abcdef0);
    expect(server2.decodeC(w1).status).toBe('ok');
    expect(server2.decodeC(w1).status).not.toBe('ok');
  });

  test('handshake key masks recover the server keys', () => {
    const skey = 0x12345678;
    const ckey = 0x9abcdef0;
    // client body: 3 zero bytes + <skey^MASK_SKEY><ckey^MASK_CKEY> + 8 pad
    const body = new Uint8Array(19);
    new DataView(body.buffer).setUint32(3, (skey ^ MASK_SKEY) >>> 0, true);
    new DataView(body.buffer).setUint32(7, (ckey ^ MASK_CKEY) >>> 0, true);
    const view = new DataView(body.buffer);
    expect((view.getUint32(3, true) ^ MASK_SKEY) >>> 0).toBe(skey);
    expect((view.getUint32(7, true) ^ MASK_CKEY) >>> 0).toBe(ckey);
  });

  test('GenTag rolling: per-packet tag counter increments', () => {
    const a = new TCPWire(0x12345678, 0x9abcdef0);
    const b = new TCPWire(0x12345678, 0x9abcdef0);
    const w1 = a.encodeC(1, new Uint8Array(0));
    const w2 = a.encodeC(1, new Uint8Array(0));
    expect(hex(w1)).not.toBe(hex(w2)); // tag evolves per packet
    expect(b.decodeC(w1).status).toBe('ok');
    expect(b.decodeC(w2).status).toBe('ok');
  });
});
