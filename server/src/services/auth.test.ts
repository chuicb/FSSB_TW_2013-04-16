import { describe, expect, test } from 'bun:test';
import { hashPassword, handle15001, verifyPassword } from './auth';
import { getDb, closeDb } from '../db';
import { BinReader, BinWriter } from '../util/binary';
import { PROTOCOL } from '../config';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

describe('local credential storage', () => {
  test('uses salted non-reversible scrypt hashes', () => {
    const a = hashPassword('demo-secret');
    const b = hashPassword('demo-secret');
    expect(a.startsWith('scrypt$')).toBe(true);
    expect(a).not.toBe('demo-secret');
    expect(a).not.toBe(b);
    expect(verifyPassword('demo-secret', a)).toBe(true);
    expect(verifyPassword('wrong', a)).toBe(false);
  });
  test('accepts legacy plaintext only for migration after successful login', () => {
    expect(verifyPassword('old-secret', 'old-secret')).toBe(true);
    expect(verifyPassword('wrong', 'old-secret')).toBe(false);
  });
  test('login creates salted credentials and rejects a later wrong password', () => {
    const dir = mkdtempSync(join(tmpdir(), 'fssb-auth-test-'));
    const dbPath = join(dir, 'auth.db');
    try {
      const db = getDb(dbPath);
      const sent: Array<{ op: number; payload: Uint8Array }> = [];
      const session = {
        remote: 'test', account: null, closed: false,
        send(op: number, payload: Uint8Array) { sent.push({ op, payload }); },
        close() { this.closed = true; },
      } as any;
      const login = (password: string) => new BinWriter()
        .str(PROTOCOL.BUILD_TOKEN, 17).bytes(new Uint8Array(36)).u32(0)
        .str('', 21).u32(0).u32(0).str('integration-user', 41)
        .str(password, 33).str('', 37).toUint8Array();
      handle15001(session, login('correct-horse'));
      expect(sent.at(-1)?.op).toBe(1004);
      expect(new BinReader(sent.at(-1)!.payload).i32()).toBe(0);
      expect(session.account).not.toBeNull();
      const stored = db.query<{ password: string }, [string]>('SELECT password FROM accounts WHERE username=?').get('integration-user')!;
      expect(stored.password.startsWith('scrypt$')).toBe(true);
      sent.length = 0;
      handle15001(session, login('incorrect'));
      expect(sent.at(-1)?.op).toBe(1004);
      expect(new BinReader(sent.at(-1)!.payload).i32()).toBe(-3);
    } finally {
      closeDb();
      rmSync(dir, { recursive: true, force: true });
    }
  });
});
