/**
 * The coder must reproduce the Python oracle byte for byte.
 *
 * The oracle itself was checked 300/300 against the real client's
 * EncodePacket/DecodePacket under unicorn (analysis/verify_coder.py), so a
 * mismatch here means the TypeScript port is wrong - not the fixture.
 *
 * Fixtures are regenerated with:
 *   .venv/bin/python analysis/dump_coder_vectors.py
 */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import { ServerCoder } from '../src/coder.ts';

const here = dirname(fileURLToPath(import.meta.url));
const vectors = JSON.parse(
  readFileSync(join(here, 'vectors', 'coder.json'), 'utf8'),
) as {
  masks: { skey: number; ckey: number; tagMask_x: number; inboundMaskWord_before_any_frame: number };
  s2c: Array<{ num: number; body: string; frame: string }>;
  c2s: Array<{ num: number; body: string; frame: string }>;
};

const fromHex = (s: string): Uint8Array => Uint8Array.from(Buffer.from(s, 'hex'));
const toHex = (b: Uint8Array): string => Buffer.from(b).toString('hex');

test('the key schedule matches the oracle', () => {
  const c = new ServerCoder(vectors.masks.skey, vectors.masks.ckey);
  // x is private, but the inbound mask is enough to catch a schedule drift
  assert.equal(c.inboundMaskWord, vectors.masks.inboundMaskWord_before_any_frame);
});

test('srvEncode reproduces every server -> client frame', () => {
  const c = new ServerCoder(vectors.masks.skey, vectors.masks.ckey);
  for (const [i, v] of vectors.s2c.entries()) {
    const got = c.srvEncode(v.num, fromHex(v.body));
    assert.equal(toHex(got), v.frame, `s2c vector ${i} (len=${v.body.length / 2})`);
  }
});

test('srvDecode round-trips every client -> server frame', () => {
  const c = new ServerCoder(vectors.masks.skey, vectors.masks.ckey);
  for (const [i, v] of vectors.c2s.entries()) {
    const got = c.srvDecode(fromHex(v.frame));
    assert.notEqual(got, null, `c2s vector ${i} failed to decode`);
    assert.equal(got!.num, v.num, `c2s vector ${i} num`);
    assert.equal(toHex(got!.body), v.body, `c2s vector ${i} body (len=${v.body.length / 2})`);
  }
});

test('a tampered frame is rejected rather than misparsed', () => {
  const c = new ServerCoder(vectors.masks.skey, vectors.masks.ckey);
  const frame = fromHex(vectors.c2s[0]!.frame);
  const bad = frame.slice();
  bad[0] = bad[0]! ^ 0xff;            // corrupt the tag
  assert.equal(c.srvDecode(bad), null);
});

test('a truncated body is rejected', () => {
  const c = new ServerCoder(vectors.masks.skey, vectors.masks.ckey);
  const frame = fromHex(vectors.c2s[5]!.frame);
  assert.equal(c.srvDecode(frame.subarray(0, frame.length - 1)), null);
});
