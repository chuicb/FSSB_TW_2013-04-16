/**
 * Packet 3002 must match the Python oracle byte for byte.
 *
 * The oracle's offsets were pinned by running the real parser under unicorn
 * (analysis/verify_3002_rooms.py checks 14 fields and that the cursor stops at
 * payload+99+10n).  Regenerate the fixtures with:
 *   .venv/bin/python analysis/dump_3002_vectors.py
 */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import * as R from '../src/packets/roomList.ts';

const here = dirname(fileURLToPath(import.meta.url));
const doc = JSON.parse(
  readFileSync(join(here, 'vectors', 'room_list.json'), 'utf8'),
) as {
  cases: Array<{
    kind: string; payload: string; len: number;
    mode?: number; sub?: number; field?: number;
    roomKind?: number; n?: number; roomId?: number; name?: string; password?: string;
  }>;
  acks: Array<{ mode: number; byte: string }>;
};

const toHex = (b: Uint8Array): string => Buffer.from(b).toString('hex');
const fromHex = (s: string): Uint8Array => Uint8Array.from(Buffer.from(s, 'hex'));

test('channel lists match the oracle at every (mode, sub)', () => {
  const cases = doc.cases.filter((c) => c.kind === 'channel');
  assert.equal(cases.length, 16);
  for (const c of cases) {
    const got = R.build({
      type: 'channel', mode: c.mode!, sub: c.sub!, field: c.field!,
    });
    assert.equal(got.length, c.len, `channel m=${c.mode} s=${c.sub} length`);
    assert.equal(toHex(got), c.payload, `channel m=${c.mode} s=${c.sub}`);
  }
});

test('channel payloads are always 16 bytes, even for views 2 and 10', () => {
  // A 12-byte payload is accepted for those views but buys nothing, and for
  // the views that do read the field it corrupts this+572 silently - the
  // handler never checks the length (analysis/verify_3002_len.py).
  for (const mode of [0, 1]) {
    for (let sub = 0; sub < 4; sub++) {
      assert.equal(
        R.build({ type: 'channel', mode, sub, field: 0 }).length,
        R.CHANNEL_SIZE,
        `mode=${mode} sub=${sub}`,
      );
    }
  }
  assert.equal(R.viewReadsField(R.viewState(0, 1)!), false);   // view 2
  assert.equal(R.viewReadsField(R.viewState(1, 1)!), false);   // view 10
});

test('the view table matches this+648', () => {
  const want: Array<[number, number, number]> = [
    [0, 0, 1], [0, 1, 2], [0, 2, 3], [0, 3, 4],
    [1, 0, 9], [1, 1, 10], [1, 2, 11], [1, 3, 12],
  ];
  for (const [mode, sub, view] of want) {
    assert.equal(R.viewState(mode, sub), view, `mode=${mode} sub=${sub}`);
  }
});

test('room payloads match the oracle for n = 0..3, both kinds', () => {
  const cases = doc.cases.filter((c) => c.kind === 'rooms');
  assert.equal(cases.length, 8);
  for (const c of cases) {
    const n = c.n!;
    const got = R.build({
      type: 'rooms',
      kind: c.roomKind!,
      rooms: [{
        roomId: c.roomId!,
        name: c.name!,
        password: c.password!,
        items: Array.from({ length: n }, (_, i) => ({ a: i * 3 + 1, b: i * 3 + 2, c: i * 3 + 3 })),
        field15: n,
        field16: 0xBB + n,
        field17: 0xCC + n,
        field42: 0xDD + n,
        field39: 0x5,
        field40: 0x66,
        field41: 0x77,
        field19: 0x88,
        field18Lo: 0x99,
        field18Hi: 0xAA,
      }],
    });
    assert.equal(got.length, c.len, `rooms kind=${c.roomKind} n=${n} length`);
    assert.equal(toHex(got), c.payload, `rooms kind=${c.roomKind} n=${n}`);
  }
});

test('the room length is 99 + 10n', () => {
  for (let n = 0; n <= 3; n++) {
    const p = R.buildRoom({
      roomId: 1, name: 'x', password: '', items: Array.from({ length: n }, () => ({ a: 1, b: 2, c: 3 })),
    }, n, 1);
    assert.equal(p.length, 99 + 10 * n, `n=${n}`);
  }
});

test('roomId travels at offset 62, after the name and password', () => {
  // This is the offset that was wrong once already.  The old builder put it at
  // 8, before the name; its own parser agreed, so nothing caught it.
  const p = R.buildRoom({
    roomId: 0x11223344, name: 'A', password: 'B', items: [],
  }, 0, 1);
  assert.equal(toHex(p.subarray(62, 66)), '44332211');
  assert.equal(Buffer.from(p.subarray(12, 13)).toString('latin1'), 'A');
  assert.equal(Buffer.from(p.subarray(45, 46)).toString('latin1'), 'B');
});

test('delete and refresh match the oracle', () => {
  const del = doc.cases.find((c) => c.kind === 'delete')!;
  assert.equal(toHex(R.build({ type: 'delete', roomId: del.roomId! })), del.payload);
  const ref = doc.cases.find((c) => c.kind === 'refresh')!;
  assert.equal(toHex(R.build({ type: 'refresh' })), ref.payload);
});

test('every built payload parses back to the same shape', () => {
  for (const c of doc.cases) {
    const back = R.parse(fromHex(c.payload));
    assert.notEqual(back, null, `parse failed for ${c.kind}`);
    assert.equal(back!.type, c.kind === 'rooms' ? 'rooms' : c.kind);
  }
});

test('a room with field15 disagreeing with items is refused', () => {
  assert.throws(
    () => R.buildRoom({ roomId: 1, name: '', password: '', items: [{ a: 1, b: 2, c: 3 }], field15: 5 }, 1, 1),
    /field15/,
  );
});

test('a truncated room payload is rejected', () => {
  const good = fromHex(doc.cases.find((c) => c.kind === 'rooms' && c.n === 2)!.payload);
  assert.equal(R.parse(good.subarray(0, good.length - 1)), null);
  assert.equal(R.parse(good.subarray(0, 50)), null);
});

test('3450 carries (mode + 1) & 0xFF', () => {
  for (const a of doc.acks) {
    assert.equal(toHex(R.ackPayload(a.mode)), a.byte, `mode ${a.mode}`);
    assert.equal(R.parseAck(fromHex(a.byte)), a.mode);
  }
});

test('3450 rejects a wrong length or an out-of-range byte', () => {
  assert.equal(R.parseAck(new Uint8Array(0)), null);
  assert.equal(R.parseAck(Uint8Array.of(1, 2)), null);
  assert.equal(R.parseAck(Uint8Array.of(4)), null);   // would mean mode 3
});
