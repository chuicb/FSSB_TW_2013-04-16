/** Plaintext Observer TCP plane (Vol 08 §2.2). Primary and observer stream IDs
 * are two opaque u32 values; they are never treated as an integer match ID. */
import { BinReader, BinWriter } from '../util/binary';
import { cryptoRand32 } from '../protocol/coder';
import { decompose } from '../protocol/composer';
import { log } from '../log';
import type { Session } from '../net/session';

export interface ObserverStream {
  idA: number;
  idB: number;
  broadcaster: Session;
  ownerAccount: number | null;
  viewers: Set<Session>;
  startedAt: number;
}
const streams = new Map<string, ObserverStream>();
const broadcasterStream = new WeakMap<Session, ObserverStream>();
const keyOf = (a: number, b: number) => `${a >>> 0}:${b >>> 0}`;

/** C2S 9000 empty registration -> S2C 9001 [status, streamIdA, streamIdB]. */
export function handle9000(s: Session): void {
  const idA = cryptoRand32();
  const idB = cryptoRand32();
  const st: ObserverStream = { idA, idB, broadcaster: s, ownerAccount: null, viewers: new Set(), startedAt: Date.now() };
  streams.set(keyOf(idA, idB), st);
  broadcasterStream.set(s, st);
  const w = new BinWriter().u32(0).u32(idA).u32(idB);
  s.send(9001, w.toUint8Array());
  log.info('obs', `${s.remote} registered stream ${idA}:${idB}`);
}

/** Primary encrypted C2S 8061 advertises the observer-assigned IDs. */
export function registerPrimaryStream(s: Session, p: Uint8Array): void {
  if (p.length !== 8 || s.account == null) {
    log.warn('obs', `${s.remote} invalid 8061 stream registration (${p.length}B, account=${s.account})`);
    return;
  }
  const r = new BinReader(p);
  const st = streams.get(keyOf(r.u32(), r.u32()));
  if (!st) { log.warn('obs', `${s.remote} advertised unknown observer stream`); return; }
  st.ownerAccount = s.account;
  log.info('obs', `${s.remote} advertised observer stream for account ${s.account}`);
}

export function isAdvertisedStream(account: number, idA: number, idB: number): boolean {
  return streams.get(keyOf(idA, idB))?.ownerAccount === account;
}

/** C2S 9002 [streamIdA, streamIdB] -> initial buffer controls. */
export function handle9002(s: Session, p: Uint8Array): void {
  if (p.length !== 8) { log.warn('obs', `${s.remote} malformed 9002 (${p.length}B)`); return; }
  const r = new BinReader(p);
  const st = streams.get(keyOf(r.u32(), r.u32()));
  if (!st) { log.warn('obs', `${s.remote} requested unknown stream`); return; }
  st.viewers.add(s);
  // Client handlers for 9006/9007 are flag-only; payload is intentionally empty.
  s.send(9006, new Uint8Array());
  s.send(9007, new Uint8Array());
  log.info('obs', `${s.remote} subscribed stream ${st.idA}:${st.idB}`);
}

export function handle9003(s: Session): void {
  log.warn('obs', `${s.remote} sent reserved/absent opcode 9003`);
}

/** C2S 9004 is a complete inner CPacketComposer frame mirrored from the host. */
export function handle9004(s: Session, p: Uint8Array): void {
  const st = broadcasterStream.get(s);
  if (!st) { log.warn('obs', `${s.remote} sent 9004 before 9000 registration`); return; }
  if (!decompose(p)) { log.warn('obs', `${s.remote} 9004 invalid inner P2P frame`); return; }
  // S2C 9005 = category u8 + relative tick u32 + original inner frame.
  const w = new BinWriter().u8(0).u32(Date.now() - st.startedAt).bytes(p);
  const payload = w.toUint8Array();
  for (const viewer of st.viewers) if (!viewer.closed) viewer.send(9005, payload);
}

export function handle9005(s: Session, p: Uint8Array): void {
  // Server-side receive is not part of the documented client flow; validate defensively.
  if (p.length < 5 || !decompose(p.subarray(5))) log.warn('obs', `${s.remote} malformed 9005 payload`);
}

export function handle9009(s: Session, _p: Uint8Array): void {
  const st = broadcasterStream.get(s);
  if (st) {
    for (const viewer of st.viewers) if (!viewer.closed) viewer.send(9008, new Uint8Array());
    streams.delete(keyOf(st.idA, st.idB));
    broadcasterStream.delete(s);
    log.info('obs', `${s.remote} ended stream ${st.idA}:${st.idB}`);
    return;
  }
  // Viewer-side cleanup: remove from any subscribed streams.
  for (const stream of streams.values()) stream.viewers.delete(s);
}

/** Cleanup on TCP close, including disconnects that bypass C2S 9009. */
export function closeObserverSession(s: Session): void {
  const st = broadcasterStream.get(s);
  if (st) {
    for (const viewer of st.viewers) if (!viewer.closed) viewer.send(9008, new Uint8Array());
    streams.delete(keyOf(st.idA, st.idB));
    broadcasterStream.delete(s);
  }
  for (const stream of streams.values()) stream.viewers.delete(s);
}

export function grantStream(viewer: Session, _matchId: number): void {
  // Compatibility helper retained for in-process callers; actual stream IDs are
  // assigned only when a broadcaster performs the documented 9000 registration.
  log.warn('obs', `${viewer.remote} grantStream called without a broadcaster stream`);
}
