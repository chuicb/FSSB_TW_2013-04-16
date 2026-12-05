import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import {
  build, parse, describe, loginFields, LoginEncodeError,
  SIZE, ACCOUNT_LEN, PASSWORD_LEN, ACCEPTED_LENGTHS, type LoginFields,
} from '../src/codec/login.ts';

interface Case {
  name: string;
  fields: LoginFields;
  bytes: string;
  parses_back: boolean;
}
const doc = JSON.parse(
  readFileSync(new URL('./vectors/login.json', import.meta.url), 'utf8'),
) as { size: number; account_len: number; password_len: number;
       accepted_lengths: number[]; cases: Case[] };

const hex = (s: string): Uint8Array => Uint8Array.from(Buffer.from(s, 'hex'));
const isAscii = (s: string): boolean => /^[\x00-\x7f]*$/.test(s);

test('the constants match the oracle', () => {
  assert.equal(SIZE, doc.size);
  assert.equal(ACCOUNT_LEN, doc.account_len);
  assert.equal(PASSWORD_LEN, doc.password_len);
  assert.deepEqual([...ACCEPTED_LENGTHS], doc.accepted_lengths);
});

test('every ASCII case encodes to the oracle bytes', () => {
  const ascii = doc.cases.filter((c) => c.name !== 'v0 big5');
  assert.equal(ascii.length >= 9, true, 'vector file lost cases');
  for (const c of ascii) {
    assert.equal(isAscii(c.fields.account) && isAscii(c.fields.password), true);
    const got = build(c.fields);
    assert.equal(got.length, SIZE, c.name);
    assert.deepEqual([...got], [...hex(c.bytes)], c.name);
  }
});

/** What a fixed-width NUL-padded field stores, i.e. what parses back out. */
function stored(s: string, size: number): string {
  const b = new TextEncoder().encode(s);
  return b.length >= size
    ? new TextDecoder().decode(b.subarray(0, size - 1))
    : s;
}

test('every case parses back to the fields it was built from', () => {
  for (const c of doc.cases) {
    if (!isAscii(c.fields.account) || !isAscii(c.fields.password)) continue;
    const got = parse(hex(c.bytes));
    assert.notEqual(got, null, c.name);
    assert.equal(got!.variant, c.fields.variant, c.name);
    // An over-long field is truncated with a terminator, so what comes back is
    // the stored prefix - not the value that was passed in.
    assert.equal(got!.account, stored(c.fields.account, ACCOUNT_LEN), `${c.name} account`);
    assert.equal(got!.password, stored(c.fields.password, PASSWORD_LEN), `${c.name} password`);
    assert.equal(got!.a3, c.fields.a3 >>> 0, c.name);
    assert.equal(got!.a4, c.fields.a4 >>> 0, c.name);
    if (c.fields.variant === 1) {
      assert.equal(got!.a5, c.fields.a5 >>> 0, c.name);
      assert.equal(got!.a6, c.fields.a6 >>> 0, c.name);
      assert.equal(got!.a7, c.fields.a7 >>> 0, c.name);
    }
  }
});

test('variant 0 writes a zero dword at 4..7, not stack trash', () => {
  // The client leaves uninitialised stack there (0x1007DFD0 on the reference
  // build).  The server must ignore it; the builder zeroes it so two encodes
  // of the same login are equal.
  const buf = build(loginFields({ account: 'a' }));
  assert.deepEqual([...buf.subarray(4, 8)], [0, 0, 0, 0]);
  // and the tail is two -1 dwords
  assert.deepEqual([...buf.subarray(66, 74)], [0xff, 0xff, 0xff, 0xff,
                                               0xff, 0xff, 0xff, 0xff]);
});

test('variant 1 puts a7 at 4 and a5/a6 at 66/70', () => {
  const buf = build(loginFields({ variant: 1, a5: 0x11223344, a6: 0x55667788, a7: 0x99aabbcc }));
  const u32 = (o: number): number =>
    (buf[o]! | (buf[o + 1]! << 8) | (buf[o + 2]! << 16) | (buf[o + 3]! << 24)) >>> 0;
  assert.equal(u32(4), 0x99aabbcc);
  assert.equal(u32(66), 0x11223344);
  assert.equal(u32(70), 0x55667788);
});

test('over-long strings keep one byte for the terminator', () => {
  const acct = 'x'.repeat(40);
  const buf = build(loginFields({ account: acct }));
  const stored = buf.subarray(8, 8 + ACCOUNT_LEN);
  assert.equal(stored[ACCOUNT_LEN - 1], 0, 'last byte is the terminator');
  assert.equal(new TextDecoder().decode(stored.subarray(0, ACCOUNT_LEN - 1)),
    'x'.repeat(ACCOUNT_LEN - 1));
});

test('a 17-byte password becomes 16 bytes plus a terminator', () => {
  const buf = build(loginFields({ password: 'p'.repeat(17) }));
  const stored = buf.subarray(41, 41 + PASSWORD_LEN);
  assert.equal(stored[PASSWORD_LEN - 1], 0);
  assert.equal(parse(buf)!.password, 'p'.repeat(PASSWORD_LEN - 1));
});

test('parse rejects shapes the client never sends', () => {
  assert.equal(parse(new Uint8Array(0)), null);
  assert.equal(parse(new Uint8Array(65)), null);
  assert.equal(parse(new Uint8Array(68)), null);
  assert.equal(parse(new Uint8Array(100)), null);
  // a valid length but an impossible variant tag
  const bad = build(loginFields({ account: 'a' }));
  bad[0] = 7;
  assert.equal(parse(bad), null);
});

test('66 and 67 byte payloads are tolerated for variant 0 only', () => {
  const full = build(loginFields({ account: 'ab', a3: 5, a4: 6 }));
  for (const n of [66, 67]) {
    const short = full.slice(0, n);
    const got = parse(short);
    assert.notEqual(got, null, `${n} bytes`);
    assert.equal(got!.variant, 0);
    assert.equal(got!.account, 'ab');
    assert.equal(got!.a3, 5);
    // a5/a6 do not exist in a short payload
    assert.equal(got!.a5, 0);
    assert.equal(got!.a6, 0);
  }
  // variant 1 cannot fit a5/a6 in 66 bytes, so it is refused
  const v1 = build(loginFields({ variant: 1, account: 'ab' })).slice(0, 66);
  assert.equal(parse(v1), null);
});

test('a Big5 account decodes the way the model decodes it', () => {
  const c = doc.cases.find((x) => x.name === 'v0 big5');
  if (c === undefined) throw new Error('missing big5 vector');
  const got = parse(hex(c.bytes));
  assert.notEqual(got, null);
  // Decoding is real Big5 via TextDecoder; compare against the oracle's own
  // round-trip value so a table difference shows up as a mismatch here.
  assert.equal(got!.account, c.fields.account);
  assert.equal(got!.password, c.fields.password);
});

test('encoding a non-ASCII field is refused, not mangled', () => {
  // TextEncoder has no Big5.  Silently writing UTF-8 would put bytes on the
  // wire that the client's Big5 reader turns into mojibake - a wrong password
  // that looks like a working login.  Refuse instead.
  assert.throws(() => build(loginFields({ account: '\u4e00' })), LoginEncodeError);
  assert.throws(() => build(loginFields({ password: '\u597d' })), LoginEncodeError);
});

test('describe summarises without throwing on junk', () => {
  assert.equal(describe(new Uint8Array(3)), 'unparsed 3005 (3 bytes)');
  const s = describe(build(loginFields({ account: 'bob', a3: 9 })));
  assert.equal(s.includes('v0'), true);
  assert.equal(s.includes('bob'), true);
  assert.equal(s.includes('a3=9'), true);
});
