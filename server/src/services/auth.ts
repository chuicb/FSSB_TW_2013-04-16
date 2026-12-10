/**
 * Auth-plane handlers: C2S 15001 (TW login) → Auth S2C 1004, C2S 1001/1005.
 * Layouts byte-exact from Vol 10 §3 (defect 90: 15001 = 197 B):
 *   15001: token[17]@0, zeros@17(36), siteCode u32@53, partnerSubID[21]@57,
 *          loginFlags@78, billingIdx@82, userID[41]@86, password[33]@127, sso[37]@160
 *   1004 : result i32@0, ticket[21]@4, billing i32@25, flags i32@29, age u8@33,
 *          gender u8@34, entryCount i32@35, N×{u32,i32}@39, sessionKey[37]@39+8N,
 *          subFlag u8@76+8N
 */
import { BinReader, BinWriter } from '../util/binary';
import { randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
import { getDb, nowSec, type AccountRow } from '../db';
import { log } from '../log';
import type { Session } from '../net/session';
import { PROTOCOL } from '../config';

export interface LoginRequest {
  buildToken: string;
  siteCode: number;
  partnerSubID: string;
  loginFlags: number;
  billingIdx: number;
  userID: string;
  password: string;
  ssoToken: string;
}

export function parse15001(p: Uint8Array): LoginRequest {
  if (p.length < 197) throw new Error(`C2S 15001 must be >=197B, got ${p.length}`);
  const r = new BinReader(p);
  const buildToken = r.str(17);        // @0
  r.skip(36);                          // @17 reserved zeros → @53
  const siteCode = r.u32();            // @53
  const partnerSubID = r.str(21);      // @57
  const loginFlags = r.u32();          // @78
  const billingIdx = r.u32();          // @82
  const userID = r.str(41);            // @86
  const password = r.str(33);          // @127
  const ssoToken = r.str(37);          // @160
  return { buildToken, siteCode, partnerSubID, loginFlags, billingIdx, userID, password, ssoToken };
}

/** Auth S2C 1004 success frame (~116 B with N=1; caller patches nothing else). */
export function buildAuth1004(opts: {
  ticket: string;
  sessionKey: string;
  age: number;
  gender: number;
  flags: number;
  billingType: number;
  entries: Array<{ idx: number; pop: number }>;
}): Uint8Array {
  const w = new BinWriter();
  w.i32(0);
  w.str(opts.ticket, 21);
  w.i32(opts.billingType);
  w.i32(opts.flags);
  w.u8(opts.age);
  w.u8(opts.gender);
  w.i32(opts.entries.length);          // entryCount is int32 (Vol 10 §3.2)
  for (const e of opts.entries) { w.u32(e.idx); w.i32(e.pop); }
  w.str(opts.sessionKey, 37);
  w.u8(0);
  return w.toUint8Array();
}

export function buildAuth1004Error(code: number, custom?: string): Uint8Array {
  if (code === -50) {
    const w = new BinWriter();
    w.i32(-50);
    w.str(custom ?? '', 128);
    return w.toUint8Array();
  }
  const w = new BinWriter();
  w.i32(code);
  w.str('', 21);
  w.i32(0); w.i32(0); w.u8(15); w.u8(1); w.i32(0);
  w.str('', 37); w.u8(0);
  return w.toUint8Array();
}

export function handle15001(s: Session, p: Uint8Array): void {
  let req: LoginRequest;
  try {
    req = parse15001(p);
  } catch (e) {
    log.warn('auth', `${s.remote} malformed 15001: ${e}`);
    s.close();
    return;
  }
  if (req.buildToken.replace(/\0+$/, '') !== PROTOCOL.BUILD_TOKEN) {
    s.send(1004, buildAuth1004Error(-11));
    return;
  }
  const db = getDb();
  const now = nowSec();
  let row = db.query<AccountRow, [string]>('SELECT * FROM accounts WHERE username = ?').get(req.userID);
  if (!req.userID || !req.password) {
    s.send(1004, buildAuth1004Error(-3));
    return;
  }
  if (!row) {
    db.query('INSERT INTO accounts (username, password, created_at) VALUES (?,?,?)')
      .run(req.userID, hashPassword(req.password), now);
    row = db.query<AccountRow, [string]>('SELECT * FROM accounts WHERE username = ?').get(req.userID)!;
    log.info('auth', `auto-registered account ${req.userID}`);
  } else if (!verifyPassword(req.password, row.password)) {
    s.send(1004, buildAuth1004Error(-3));
    return;
  } else if (row.banned) {
    s.send(1004, buildAuth1004Error(-51));
    return;
  }
  // Migrate legacy v1 plaintext rows after successful authentication.
  if (!row.password.startsWith('scrypt$')) {
    db.query('UPDATE accounts SET password=? WHERE id=?').run(hashPassword(req.password), row.id);
  }
  const ticket = randomHex(21);
  const sessionKey = randomHex(37);
  db.query('UPDATE accounts SET session_key=?, auth_ticket=?, ticket_expires=?, last_login=? WHERE id=?')
    .run(sessionKey, ticket, now + 600, now, row.id);
  s.account = row.id;
  const charCount = db.query<{ n: number }, [number]>('SELECT COUNT(*) n FROM characters WHERE account_id=?').get(row.id)!;
  s.send(1004, buildAuth1004({
    ticket, sessionKey, age: row.age, gender: row.gender, flags: row.flags,
    billingType: row.billing_type,
    entries: [{ idx: 0, pop: charCount.n }],
  }));
  log.info('auth', `${s.remote} login ok user=${req.userID} acct=${row.id}`);
}

export function handle1001(s: Session): void {
  s.send(1004, buildAuth1004({
    ticket: randomHex(21), sessionKey: randomHex(37),
    age: 15, gender: 1, flags: 0, billingType: 0, entries: [{ idx: 0, pop: 0 }],
  }));
}

export function handle1005(s: Session): void {
  // auto-login with stored ticket → S2C 1005 (result + ticket/sessionKey echo)
  const db = getDb();
  const row = s.account != null
    ? db.query<AccountRow, [number]>('SELECT * FROM accounts WHERE id=?').get(s.account)
    : null;
  const w = new BinWriter();
  if (row && row.auth_ticket && (row.ticket_expires ?? 0) > nowSec()) {
    w.i32(0);
    w.str(row.auth_ticket, 21);
    w.str(row.session_key ?? '', 37);
    w.u8(0);
    s.send(1005, w.toUint8Array());
    s.send(1004, buildAuth1004({
      ticket: row.auth_ticket, sessionKey: row.session_key ?? '',
      age: row.age, gender: row.gender, flags: row.flags, billingType: row.billing_type,
      entries: [{ idx: 0, pop: 0 }],
    }));
  } else {
    w.i32(-3);
    w.str('', 21); w.str('', 37); w.u8(0);
    s.send(1005, w.toUint8Array());
  }
}

/** Store local passwords as salted scrypt hashes; accept and migrate legacy plaintext rows. */
export function hashPassword(password: string): string {
  const salt = randomBytes(16);
  const key = scryptSync(password, salt, 64);
  return `scrypt$${salt.toString('hex')}$${key.toString('hex')}`;
}

export function verifyPassword(password: string, encoded: string): boolean {
  if (!encoded.startsWith('scrypt$')) return constantTextEqual(password, encoded);
  const parts = encoded.split('$');
  if (parts.length !== 3 || !/^[0-9a-f]{32}$/i.test(parts[1]) || !/^[0-9a-f]{128}$/i.test(parts[2])) return false;
  const expected = Buffer.from(parts[2], 'hex');
  const actual = scryptSync(password, Buffer.from(parts[1], 'hex'), expected.length);
  return timingSafeEqual(actual, expected);
}

function constantTextEqual(a: string, b: string): boolean {
  const aa = Buffer.from(a);
  const bb = Buffer.from(b);
  if (aa.length !== bb.length) return false;
  return timingSafeEqual(aa, bb);
}

function randomHex(len: number): string {
  const b = new Uint8Array(Math.ceil(len / 2));
  crypto.getRandomValues(b);
  return [...b].map((x) => x.toString(16).padStart(2, '0')).join('').slice(0, len);
}
