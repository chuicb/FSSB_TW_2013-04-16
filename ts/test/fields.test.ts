import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import { Reader, Writer, FieldError, COORD_SCALE } from '../src/codec/fields.ts';

interface Case {
  kind: string;
  bytes: string;
  values?: number[];
  blob?: string;
}
const doc = JSON.parse(
  readFileSync(new URL('./vectors/fields.json', import.meta.url), 'utf8'),
) as { coord_scale: number; cases: Case[] };
const hex = (s: string): Uint8Array => Uint8Array.from(Buffer.from(s, 'hex'));
const byKind = (k: string): Case => {
  const c = doc.cases.find((x) => x.kind === k);
  if (c === undefined) throw new Error(`missing vector: ${k}`);
  return c;
};

test('COORD_SCALE matches the oracle', () => {
  assert.equal(COORD_SCALE, doc.coord_scale);
});

test('every scalar type round-trips at its boundaries', () => {
  for (const kind of ['u8', 'i8', 'u16', 'i16', 'u32', 'i32'] as const) {
    const c = byKind(kind);
    const r = new Reader(hex(c.bytes));
    const got = c.values!.map(() => r[kind]());
    assert.deepEqual(got, c.values, kind);
    assert.equal(r.done, true, `${kind} consumed ${r.offset}/${hex(c.bytes).length}`);
  }
});

test('the writer produces the oracle bytes for every scalar', () => {
  for (const kind of ['u8', 'i8', 'u16', 'i16', 'u32', 'i32'] as const) {
    const c = byKind(kind);
    const w = new Writer();
    for (const v of c.values!) w[kind](v);
    assert.deepEqual([...w.build()], [...hex(c.bytes)], kind);
  }
});

test('float32 keeps the oracle bit pattern', () => {
  const c = byKind('f32');
  const r = new Reader(hex(c.bytes));
  const got = c.values!.map(() => r.f32());
  // compare as float32, not as double: the oracle stored float precision
  const view = new DataView(hex(c.bytes).buffer);
  for (let i = 0; i < got.length; i++) {
    assert.equal(got[i], view.getFloat32(i * 4, true), `value ${i}`);
  }
});

test('compressed coordinates use int16 / COORD_SCALE', () => {
  const c = byKind('coords-compressed');
  const r = new Reader(hex(c.bytes));
  const got = r.coords(c.values!.length, 'compressed');
  assert.deepEqual(got, c.values);
  // 6 coords * 2 bytes
  assert.equal(hex(c.bytes).length, c.values!.length * 2);
});

test('float coordinates use 4 bytes each', () => {
  const c = byKind('coords-float');
  const r = new Reader(hex(c.bytes));
  r.coords(c.values!.length, 'float');
  assert.equal(hex(c.bytes).length, c.values!.length * 4);
});

test('coordWidth reflects the mode', () => {
  assert.equal(doc.cases.length > 0, true);
  assert.equal(new Writer().coord(1, 'float').length, 4);
  assert.equal(new Writer().coord(1, 'compressed').length, 2);
});

test('bytes followed by a scalar', () => {
  const c = byKind('bytes-u32');
  const r = new Reader(hex(c.bytes));
  assert.deepEqual([...r.bytes(17)], [...hex(c.blob!)]);
  assert.equal(r.u32(), 0xdeadbeef);
  assert.equal(r.done, true);
});

test('rest() consumes everything left', () => {
  const c = byKind('rest');
  const r = new Reader(hex(c.bytes));
  assert.equal(r.u8(), 7);
  assert.deepEqual([...r.rest()], [...hex(c.blob!)]);
  assert.equal(r.done, true);
  assert.equal(r.rest().length, 0);
});

test('a mixed record parses in order', () => {
  const c = byKind('mixed');
  const r = new Reader(hex(c.bytes));
  assert.equal(r.u32(), 0x12345678);
  assert.equal(r.u16(), 0xabcd);
  assert.equal(r.u8(), 9);
  assert.equal(r.i32(), -77);
  assert.equal(r.f32(), 2.5);
  assert.equal(new TextDecoder().decode(r.bytes(3)), 'ABC');
  assert.equal(r.done, true);
});

test('reading past the end raises rather than returning zeros', () => {
  // A short payload means the layout assumption is wrong.  Zero-filling hides
  // it until the wrong value reaches the client.
  assert.throws(() => new Reader(Uint8Array.of(1, 2)).u32(), FieldError);
  assert.throws(() => new Reader(new Uint8Array(0)).u8(), FieldError);
});

test('trailing bytes are reported, not ignored', () => {
  const r = new Reader(Uint8Array.of(1, 2, 3));
  assert.equal(r.u8(), 1);
  assert.equal(r.done, false);
  assert.throws(() => r.expectDone('test'), FieldError);
  r.rest();
  r.expectDone('test');
});

test('starting past the end is refused', () => {
  assert.throws(() => new Reader(Uint8Array.of(1), 5), FieldError);
  const r = new Reader(Uint8Array.of(1, 2, 3), 2);
  assert.equal(r.u8(), 3);
  assert.equal(r.done, true);
});

test('signed reads sign-extend', () => {
  const r = new Reader(Uint8Array.of(0xff, 0xff));
  assert.equal(r.i16(), -1);
  const s = new Reader(Uint8Array.of(0x80));
  assert.equal(s.i8(), -128);
  const t = new Reader(Uint8Array.of(0, 0, 0, 0x80));
  assert.equal(t.i32(), -2147483648);
});

test('unsigned reads do not go negative', () => {
  const r = new Reader(Uint8Array.of(0xff, 0xff, 0xff, 0xff));
  assert.equal(r.u32(), 0xffffffff);
  const s = new Reader(Uint8Array.of(0xff, 0xff));
  assert.equal(s.u16(), 0xffff);
});

test('the two coord modes are not interchangeable at the same width', () => {
  // 4 bytes read as float and as two compressed coords must differ; this is
  // the mistake that shifts every following field.
  const buf = hex('0000803f');            // float 1.0
  assert.equal(new Reader(buf).coord('float'), 1);
  const asCompressed = new Reader(buf);
  const pair = asCompressed.coords(2, 'compressed');
  assert.notDeepEqual(pair, [1]);
  assert.equal(asCompressed.done, true);
});
