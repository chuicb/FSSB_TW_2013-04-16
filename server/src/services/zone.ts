/**
 * Zone-plane handlers (Vol 10 §4/§5):
 *  - C2S 1003/1002/1004 → Zone S2C 1004 (20 B: result, channelTypeOrFlags,
 *    lobbyEntryMode, eventFlagsA, eventFlagsB) — defect 90: zone variant is
 *    20 B, NOT the 190/247 B auth layout;
 *  - MD5 gate 3407 ↔ 3408 (8 + 84·N);
 *  - heartbeats 20000 / 6381→6382 / 6387 / 7071→7072.
 */
import { BinReader, BinWriter } from '../util/binary';
import { log } from '../log';
import { getDb } from '../db';
import type { Session } from '../net/session';

/** Zone S2C 1004 — exactly 20 B. */
export function buildZone1004(result: number, channelTypeOrFlags = 0, lobbyEntryMode = 0, eventA = 0, eventB = 0): Uint8Array {
  const w = new BinWriter();
  w.i32(result);
  w.i32(channelTypeOrFlags);
  w.i32(lobbyEntryMode);
  w.i32(eventA);
  w.i32(eventB);
  return w.toUint8Array();
}

export function handle1003(s: Session, p: Uint8Array): void {
  // Variant detection by length (Vol 10 §4.1): 246/226/176 include localIP[16].
  const hasLocalIP = p.length === 246 || p.length === 226 || p.length === 176;
  let ticket = '';
  if (p.length >= 21) {
    // ticket sits at the tail of variant 1 (205-header + localIP16 + netflag4 + ticket21)
    const off = p.length - 21;
    ticket = new BinReader(p.subarray(off)).str(21);
  }
  const db = ticket ? getDb() : null;
  if (db && ticket) {
    const row = db.query<{ id: number; ticket_expires: number | null }, [string]>(
      'SELECT id, ticket_expires FROM accounts WHERE auth_ticket = ?',
    ).get(ticket);
    if (!row || (row.ticket_expires ?? 0) < Math.floor(Date.now() / 1000)) {
      s.send(1004, buildZone1004(-2)); // duplicate/expired session
      return;
    }
    s.account = row.id;
  }
  log.info('zone', `${s.remote} zone enter 1003 len=${p.length} localIP=${hasLocalIP}`);
  // lobbyEntryMode: 0 = classic 2D lobby (Layer 2). 1023 (rollback) shares layout.
  s.send(1004, buildZone1004(0, 0, 0, 0, 0));
}

export function handle1004(s: Session, p: Uint8Array): void {
  const code = p.length >= 4 ? new BinReader(p).i32() : 0;
  log.debug('zone', `${s.remote} zone ping 1004 code=${code}`);
}

export function handle1002(s: Session): void {
  s.send(1004, buildZone1004(0));
}

export function handle1023(s: Session, p: Uint8Array): void {
  // inter-zone switch / rollback — same reply as 1003
  handle1003(s, p);
}

// ---- MD5 gate (Vol 10 §2.2/§3) -------------------------------------------

/** Seeded manifest: empty ⇒ N=0 releases login immediately (documented behavior). */
const MD5_MANIFEST: Array<[string, string]> = [];

export function handle3407(s: Session, p: Uint8Array): void {
  const count = p.length >= 4 ? new BinReader(p).u32() : 0;
  log.debug('zone', `${s.remote} 3407 verified=${count}`);
  const n = Math.min(MD5_MANIFEST.length, 780); // 65535-frame cap ÷ 84
  const w = new BinWriter();
  w.i32(0); // phase 0
  w.i32(n);
  for (let i = 0; i < n; i++) { w.str(MD5_MANIFEST[i][0], 51); w.str(MD5_MANIFEST[i][1], 33); }
  s.send(3408, w.toUint8Array());
}

// ---- Heartbeats -----------------------------------------------------------

const hbLast = new WeakMap<Session, number>();

export function handle6382(s: Session, p: Uint8Array): void {
  // C2S 6382 = u16 ackLen + ack[ackLen] → reply S2C 6387 (4 B)
  if (p.length >= 2) {
    const ackLen = new BinReader(p).u16();
    if (p.length < 2 + ackLen) log.warn('zone', `${s.remote} 6382 short ack ${p.length}<${2 + ackLen}`);
  }
  const w = new BinWriter();
  w.u32(0);
  s.send(6387, w.toUint8Array());
}

export function handle6387(_s: Session): void { /* error ack, no reply */ }

export function handle7072(s: Session, p: Uint8Array): void {
  // C2S 7072 = 80 B (20×i32) metrics — acknowledged implicitly; log anomalies
  if (p.length !== 80) log.warn('zone', `${s.remote} 7072 expected 80B got ${p.length}`);
}

/** Server keepalive: S2C 20000 (0 B) every 30 s per session. */
export function heartbeatTick(s: Session, now: number): void {
  // Observer sockets use the separate plaintext 9000-series transport, not CTCP.
  if (s.observerTransport) return;
  const last = hbLast.get(s) ?? 0;
  if (now - last > 30_000) {
    hbLast.set(s, now);
    s.send(20000, new Uint8Array(0));
  }
}
