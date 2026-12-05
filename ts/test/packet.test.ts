/** Game packet layer and bare framing, checked against the Python model. */
import { test } from 'node:test';
import assert from 'node:assert/strict';

import {
  buildGamePacket, parseGamePacket, HEADER_LEN, MAX_PACKET,
} from '../src/packet.ts';
import {
  encodeBare, decodeBare, bareFrameLength, inboundFrameLength, BARE_HEADER_LEN,
} from '../src/framing.ts';

test('a game packet carries id and length little-endian', () => {
  const p = buildGamePacket(3002, Uint8Array.from([0xaa, 0xbb]));
  assert.equal(p.length, HEADER_LEN + 2);
  assert.equal(p[1]! | (p[2]! << 8), 3002);
  assert.equal(p[3]! | (p[4]! << 8), 2);
  assert.deepEqual(Array.from(p.subarray(5)), [0xaa, 0xbb]);
});

test('the checksum is the sum of every other byte', () => {
  const p = buildGamePacket(0x1234, Uint8Array.from([1, 2, 3]));
  let s = 0;
  for (let i = 1; i < p.length; i++) s = (s + p[i]!) & 0xff;
  assert.equal(p[0], s);
});

test('an empty payload is legal', () => {
  const p = buildGamePacket(6167, new Uint8Array(0));
  assert.equal(p.length, HEADER_LEN);
  const back = parseGamePacket(p);
  assert.equal(back?.id, 6167);
  assert.equal(back?.payload.length, 0);
});

test('every length from 0 to 64 round-trips', () => {
  for (let n = 0; n <= 64; n++) {
    const body = Uint8Array.from({ length: n }, (_, i) => (i * 37) & 0xff);
    const back = parseGamePacket(buildGamePacket(4000, body));
    assert.notEqual(back, null, `len ${n}`);
    assert.equal(back!.payload.length, n);
    assert.deepEqual(Array.from(back!.payload), Array.from(body));
  }
});

test('the checksum byte position matters', () => {
  const p = buildGamePacket(3002, Uint8Array.from([1]));
  const bad = p.slice();
  bad[0] = bad[0]! ^ 0xff;
  assert.equal(parseGamePacket(bad), null);
});

test('a length that disagrees with the bytes present is rejected', () => {
  const p = buildGamePacket(3002, Uint8Array.from([1, 2, 3]));
  // claim more than we carry
  const bad = p.slice(0, p.length - 1);
  assert.equal(parseGamePacket(bad), null);
  // claim less
  const longer = new Uint8Array(p.length + 1);
  longer.set(p);
  assert.equal(parseGamePacket(longer), null);
});

test('an oversized payload is refused at build time', () => {
  assert.throws(
    () => buildGamePacket(1, new Uint8Array(MAX_PACKET)),
    /payload too long/,
  );
});

test('a bare frame puts num and len at bytes 4..7', () => {
  const f = encodeBare(10, new Uint8Array(0));
  assert.equal(f.length, BARE_HEADER_LEN);
  assert.deepEqual(Array.from(f.subarray(0, 4)), [0, 0, 0, 0]);
  assert.equal(f[4]! | (f[5]! << 8), 10);
  assert.equal(f[6]! | (f[7]! << 8), 0);
});

test('bare frames round-trip', () => {
  for (const [num, len] of [[10, 0], [11, 16], [12, 0], [65535, 40]] as const) {
    const body = Uint8Array.from({ length: len }, (_, i) => i & 0xff);
    const frame = encodeBare(num, body);
    assert.equal(bareFrameLength(frame), frame.length);
    const back = decodeBare(frame);
    assert.equal(back?.num, num);
    assert.deepEqual(Array.from(back!.body), Array.from(body));
  }
});

test('bareFrameLength refuses a short header', () => {
  assert.equal(bareFrameLength(new Uint8Array(7)), null);
});

test('inbound framed length reads B7/B4, not B2', () => {
  // This is the asymmetry that silences a wrong server: the outbound encoder
  // puts len at B2/B4, so a framer that used B2 would read the tag instead.
  const buf = new Uint8Array(8);
  buf[7] = 0x05;      // len lo
  buf[4] = 0x00;      // len hi
  assert.equal(inboundFrameLength(buf, 0), 8 + 5);

  buf[2] = 0xff;      // must be ignored
  assert.equal(inboundFrameLength(buf, 0), 8 + 5);
});

test('inbound framed length applies the mask word', () => {
  // len = (B7 | B4<<8) ^ mask, so the mask's LOW byte pairs with B7 and its
  // HIGH byte with B4.  Writing it the other way round is an easy slip and
  // turns a 5 into 9771.
  const mask = 0x1234;
  const want = 5;
  const buf = new Uint8Array(8);
  buf[7] = (want & 0xff) ^ (mask & 0xff);
  buf[4] = ((want >> 8) & 0xff) ^ (mask >> 8);
  assert.equal(inboundFrameLength(buf, mask), 8 + want);
});

test('an implausible inbound length is reported as -1', () => {
  const buf = new Uint8Array(8);
  const len = 0x9000;
  buf[7] = len & 0xff;
  buf[4] = (len >> 8) & 0xff;
  assert.equal(inboundFrameLength(buf, 0), -1);
});
