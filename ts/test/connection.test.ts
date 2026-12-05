import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import {
  Connection, StrictFramer, ProtocolError,
  DEFAULT_SKEY, DEFAULT_CKEY,
} from '../src/connection.ts';
import { ServerCoder } from '../src/coder.ts';
import { encodeBare } from '../src/framing.ts';
import * as ids from '../src/ids.ts';

// The inbound bytes come from analysis/dump_conn_vectors.py, which drives the
// model's own client-encode path.  Hand-building a "client" here would be a
// guess: if the server and the fake client shared a mistake the test would
// pass and the real client would still fail.
interface Vectors {
  skey: number;
  ckey: number;
  cases: Record<string, string>;
}
const v: Vectors = JSON.parse(
  readFileSync(new URL('./vectors/connection.json', import.meta.url), 'utf8'),
);
const bytes = (name: string): Uint8Array => {
  const hex = v.cases[name];
  if (typeof hex !== 'string') throw new Error(`missing vector: ${name}`);
  return Uint8Array.from(Buffer.from(hex, 'hex'));
};

function sink() {
  const out: Uint8Array[] = [];
  return { out, write: (b: Uint8Array) => { out.push(b); } };
}

/** A connection that has already been handed #10 and #12. */
function established(write: (b: Uint8Array) => void, handlers = new Map<number, never>()) {
  const conn = new Connection({ write, handlers });
  conn.feed(bytes('connect_request'));
  conn.feed(bytes('key_confirm'));
  assert.equal(conn.currentPhase, 'GAME');
  return conn;
}

test('the vectors were generated with the keys the server defaults to', () => {
  assert.equal(v.skey, DEFAULT_SKEY);
  assert.equal(v.ckey, DEFAULT_CKEY);
});

test('#10 is answered with the exact #11 frame', () => {
  const s = sink();
  const conn = new Connection({ write: s.write });
  assert.equal(conn.currentPhase, 'CONNECTED');

  conn.feed(bytes('connect_request'));
  assert.equal(conn.currentPhase, 'HANDSHAKING');
  assert.equal(s.out.length, 1);
  // the vector is the *payload*; the frame carries the 8-byte bare header
  const frameOut = s.out[0]!;
  assert.deepEqual([...frameOut.subarray(0, 4)], [0, 0, 0, 0], 'bare header pad');
  assert.equal(frameOut[4]! | (frameOut[5]! << 8), ids.KEY_EXCHANGE);
  assert.equal(frameOut[6]! | (frameOut[7]! << 8), 16);
  assert.deepEqual([...frameOut.subarray(8)], [...bytes('expected_key_exchange')]);
  assert.equal(frameOut.length, 8 + 16);
});

test('#12 completes the handshake and fires onReady once', () => {
  let ready = 0;
  const s = sink();
  const conn = new Connection({ write: s.write, onReady: () => { ready++; } });
  conn.feed(bytes('connect_request'));
  assert.equal(ready, 0);
  conn.feed(bytes('key_confirm'));
  assert.equal(conn.currentPhase, 'GAME');
  assert.equal(ready, 1);
});

test('a framed game packet decodes and reaches its handler', () => {
  // `framed_*` vectors are each the FIRST frame of their own connection, so
  // each gets a fresh Connection.  Reusing one would advance the counter and
  // the second frame would (correctly) fail the tag check.
  const run = (vector: string): Array<[number, number[]]> => {
    const seen: Array<[number, number[]]> = [];
    const handlers = new Map<number, (c: Connection, id: number, p: Uint8Array) => void>();
    handlers.set(3450, (_c, id, p) => { seen.push([id, [...p]]); });
    const conn = established(sink().write, handlers as never);
    conn.feed(bytes(vector));
    return seen;
  };
  assert.deepEqual(run('framed_empty'), [[3450, []]]);
  assert.deepEqual(run('framed_one_byte'), [[3450, [7]]]);
  assert.deepEqual(run('framed_multi'), [[3450, [1, 2, 3, 4, 5]]]);
});

test('a second frame on a live connection is decoded in sequence', () => {
  const seen: number[] = [];
  const handlers = new Map<number, (c: Connection, id: number) => void>();
  handlers.set(3450, (_c, id) => { seen.push(id); });
  const conn = established(sink().write, handlers as never);
  conn.feed(bytes('framed_one_byte'));    // counter tick 1
  conn.feed(bytes('framed_second'));      // counter tick 2
  assert.deepEqual(seen, [3450, 3450]);
  assert.equal(conn.stats.packetsIn, 2);
});

test('#12 pipelined with the first game packet is not lost', () => {
  // The client may write both in one syscall; the bytes after #12 are already
  // framed, so nothing may be discarded at the coder switch.
  const seen: number[] = [];
  const s = sink();
  const handlers = new Map<number, (c: Connection, id: number) => void>();
  handlers.set(3450, (_c, id) => { seen.push(id); });
  const conn = new Connection({ write: s.write, handlers: handlers as never });
  conn.feed(bytes('connect_request'));
  conn.feed(bytes('pipelined'));
  assert.equal(conn.currentPhase, 'GAME');
  assert.deepEqual(seen, [3450]);
});

test('frames split across feeds are reassembled', () => {
  const seen: number[] = [];
  const s = sink();
  const handlers = new Map<number, (c: Connection, id: number) => void>();
  handlers.set(3450, (_c, id) => { seen.push(id); });
  const conn = established(s.write, handlers as never);
  const frame = bytes('framed_one_byte');
  for (let i = 0; i < frame.length; i++) conn.feed(frame.subarray(i, i + 1));
  assert.deepEqual(seen, [3450]);
  // one byte at a time must not be mistaken for a complete short frame
  assert.equal(conn.stats.packetsIn, 1);
});

test('a corrupted frame is fatal, not skipped', () => {
  // Skipping would leave the stream desynchronised and every later frame
  // garbage; the client drops the link on a tag mismatch for the same reason.
  const s = sink();
  const conn = established(s.write);
  assert.throws(() => conn.feed(bytes('corrupted_first_game_frame')), ProtocolError);
});

test('a game frame before the handshake is refused', () => {
  const s = sink();
  const conn = new Connection({ write: s.write });
  assert.throws(() => conn.feed(encodeBare(ids.CHANNEL_GAME, new Uint8Array(0))), ProtocolError);
});

test('the handshake states are not interchangeable', () => {
  const s = sink();
  const a = new Connection({ write: s.write });
  assert.throws(() => a.feed(bytes('key_confirm')), ProtocolError, '#12 without #10');

  const b = new Connection({ write: s.write });
  b.feed(bytes('connect_request'));
  assert.throws(() => b.feed(bytes('connect_request')), ProtocolError, 'second #10');

  const c = new Connection({ write: s.write });
  assert.throws(() => c.feed(encodeBare(ids.KEY_EXCHANGE, new Uint8Array(0))),
    ProtocolError, 'client sent #11');
});

test('outbound packets after the handshake are framed S->C', () => {
  // ★ Do not verify this by feeding the output back into srvDecode.  The S->C
  //   encoder and the C->S decoder are NOT inverses: different header layouts
  //   and different key sets.  The Python oracle returns None for exactly the
  //   same bytes, so a round-trip assertion would be testing nothing.
  //   Compare against an oracle-generated frame instead.
  const s = sink();
  const conn = established(s.write);
  s.out.length = 0;
  conn.sendPacket(3450, new Uint8Array(0));
  assert.equal(s.out.length, 1);
  assert.deepEqual([...s.out[0]!], [...bytes('server_framed_3450_empty')]);
});

test('an unhandled packet is counted, not fatal', () => {
  const s = sink();
  const conn = established(s.write);
  conn.feed(bytes('framed_unknown_id'));
  assert.equal(conn.stats.unknown, 1);
  assert.equal(conn.stats.packetsIn, 1);
});

test('the framer waits rather than guessing when the header is incomplete', () => {
  // A half header is indistinguishable from a corrupt one, so the framer must
  // return null and wait.  The real validation is the tag check in srvDecode,
  // which catches corruption once the frame is whole - see the corrupted-frame
  // test above.
  const f = new StrictFramer();
  f.setCoder(new ServerCoder(DEFAULT_SKEY, DEFAULT_CKEY));
  f.feed(new Uint8Array([1, 2, 3]));
  assert.equal(f.next(), null);
  assert.equal(f.pending, 3);
});
