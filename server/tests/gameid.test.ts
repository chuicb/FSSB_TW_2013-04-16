/**
 * R105 gameid rename flow — wire shapes, name rules, DB rename results.
 * Layout anchors (FreeStyleU_DEVM.exe.c): 8101 kind1 read order in
 * sub_6AE790 ([b kind][b sub][dw id][cp15 name][dw A][dw B]), 8103 in
 * sub_6AED50 ([dw result]), 8105 in sub_6AF160 ([b result]); 8102/8104
 * build sites @L543683/544469 ([dw id][cp15 name]).
 */
import { describe, expect, test } from 'bun:test';
import {
  bytesToDb,
  dbToBytes,
  encodeChangeResult,
  encodeGameidInfo,
  encodeGameidNone,
  encodeRenameResult,
  nameBytes,
  parseNameRequest,
  renameGameid,
  validateGameid,
} from '../src/gameid';
import { openDb } from '../src/db';

function dbUser(): { db: ReturnType<typeof openDb>; id: number } {
  const db = openDb(':memory:');
  db.query('INSERT INTO accounts (login_id, ukey_hash) VALUES (?1, ?2)').run('acct', 'u');
  const acct = db.query('SELECT id FROM accounts WHERE login_id = ?1').get('acct') as { id: number };
  db.query('INSERT INTO users (account_id, game_id) VALUES (?1, ?2)').run(acct.id, 'PlayerOne');
  const user = db.query('SELECT id FROM users WHERE game_id = ?1').get('PlayerOne') as { id: number };
  return { db, id: user.id };
}

describe('8101 encode (sub_6AE790 read order)', () => {
  test('kind0 is the single byte 0', () => {
    expect([...encodeGameidNone()]).toEqual([0]);
  });

  test('kind1 is 29B with id@2 / name@6 / A@21 / B@25', () => {
    const name = new Uint8Array(15);
    name.set(new TextEncoder().encode('PlayerOne'));
    const body = encodeGameidInfo(3, 0x01020304, name, 0x11223344, 0x55667788);
    expect(body.length).toBe(29);
    const dv = new DataView(body.buffer);
    expect(body[0]).toBe(1);
    expect(body[1]).toBe(3);
    expect(dv.getUint32(2, true)).toBe(0x01020304);
    expect(nameBytes(body.subarray(6, 21)).length).toBe(9);
    expect(dv.getUint32(21, true)).toBe(0x11223344);
    expect(dv.getUint32(25, true)).toBe(0x55667788);
    // trailing bytes of the 15B slot stay zero-padded
    expect(body[15]).toBe(0);
    expect(body[20]).toBe(0);
  });
});

describe('8103 / 8105 result bodies', () => {
  test('8103 is [dw result] — 1 / 0 / -1', () => {
    expect([...encodeRenameResult(1)]).toEqual([1, 0, 0, 0]);
    expect([...encodeRenameResult(0)]).toEqual([0, 0, 0, 0]);
    expect([...encodeRenameResult(-1)]).toEqual([0xff, 0xff, 0xff, 0xff]);
  });

  test('8105 is [b result] — 1 / 0', () => {
    expect([...encodeChangeResult(1)]).toEqual([1]);
    expect([...encodeChangeResult(0)]).toEqual([0]);
  });
});

describe('8102 / 8104 parse ([dw id][cp15 name], strict 19B)', () => {
  const name = new Uint8Array(15);
  name.set(new TextEncoder().encode('NewName'));
  const body = new Uint8Array(19);
  new DataView(body.buffer).setUint32(0, 42, true);
  body.set(name, 4);

  test('parses id and name slot', () => {
    const parsed = parseNameRequest(body);
    expect(parsed).not.toBeNull();
    expect(parsed!.id).toBe(42);
    expect(nameBytes(parsed!.name).length).toBe(7);
  });

  test('rejects any length other than 19B', () => {
    expect(parseNameRequest(new Uint8Array(18))).toBeNull();
    expect(parseNameRequest(new Uint8Array(20))).toBeNull();
    expect(parseNameRequest(new Uint8Array(0))).toBeNull();
  });
});

describe('name rules (T_MSG_RENAME_005/011 + T_MSG_CHAR_013)', () => {
  const b = (s: string) => new TextEncoder().encode(s);

  test('accepts 4+ letters/digits', () => {
    expect(validateGameid(b('Player'))).toBe('ok');
    expect(validateGameid(b('abc1'))).toBe('ok');
    expect(validateGameid(b('AB12'))).toBe('ok');
  });

  test('accepts 2+ Big5 CJK chars', () => {
    // 「測試」in Big5 (B4FA B8D5) — 2 chars is enough
    expect(validateGameid(new Uint8Array([0xb4, 0xfa, 0xb8, 0xd5]))).toBe('ok');
    // mixed: 1 CJK + 2 latin is short
    expect(validateGameid(new Uint8Array([0xb4, 0xfa, 0x61, 0x62]))).toBe('length');
  });

  test('rejects short/empty/oversize with length', () => {
    expect(validateGameid(b('abc'))).toBe('length');
    expect(validateGameid(b('a'))).toBe('length');
    expect(validateGameid(b(''))).toBe('length');
    expect(validateGameid(b('a'.repeat(16)))).toBe('length');
  });

  test('rejects non-charset bytes with charset', () => {
    expect(validateGameid(b('ab!d'))).toBe('charset');
    expect(validateGameid(b('ab d'))).toBe('charset');
    expect(validateGameid(new Uint8Array([0xb4, 0xfa, 0x21, 0x21]))).toBe('charset');
    // trailing Big5 lead byte with no trail byte
    expect(validateGameid(new Uint8Array([0x61, 0x62, 0x63, 0xb4]))).toBe('charset');
    // valid Big5 char + 'bc' is well-formed but under the minimum -> length
    expect(validateGameid(new Uint8Array([0xb4, 0x61, 0x62, 0x63]))).toBe('length');
  });
});

describe('renameGameid (users.game_id UNIQUE)', () => {
  test('1 on success, 0 on taken, -1 on rules, 0 on foreign id', () => {
    const { db, id } = dbUser();
    expect(renameGameid(db, id, new TextEncoder().encode('NewName'))).toBe(1);
    expect(
      db.query('SELECT game_id FROM users WHERE id = ?1').get(id),
    ).toEqual({ game_id: 'NewName' });
    // second user takes the same name -> UNIQUE violation -> 0
    db.query('INSERT INTO accounts (login_id, ukey_hash) VALUES (?1, ?2)').run('acct2', 'u');
    const acct2 = db.query('SELECT id FROM accounts WHERE login_id = ?1').get('acct2') as { id: number };
    db.query('INSERT INTO users (account_id, game_id) VALUES (?1, ?2)').run(acct2.id, 'Second');
    const id2 = (db.query('SELECT id FROM users WHERE game_id = ?1').get('Second') as { id: number }).id;
    expect(renameGameid(db, id2, new TextEncoder().encode('NewName'))).toBe(0);
    // rules failures
    expect(renameGameid(db, id2, new TextEncoder().encode('ab'))).toBe(-1);
    expect(renameGameid(db, id2, new TextEncoder().encode('a!b'))).toBe(-1);
    // foreign id: no row -> 0
    expect(renameGameid(db, 99999, new TextEncoder().encode('Whatever'))).toBe(0);
    db.close();
  });

  test('bytesToDb / dbToBytes round-trip Big5 bytes', () => {
    const raw = new Uint8Array([0xb4, 0xfa, 0xb8, 0xd5, 0x41]);
    expect(dbToBytes(bytesToDb(raw))).toEqual(raw);
  });
});
