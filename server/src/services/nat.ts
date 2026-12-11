/**
 * NAT mesh handlers C2S/S2C 32100–32115 (Vol 10 §5.2, Vol 08 §1.3).
 * Even opcodes flow S2C, odd flow C2S. The server coordinates: engine choice,
 * STUN target, peer endpoint exchange, host election, relay/direct binding.
 */
import { BinReader, BinWriter } from '../util/binary';
import { log } from '../log';
import type { Session } from '../net/session';
import type { GameState, RoomState } from '../game/state';
import { cryptoRand32 } from '../protocol/coder';
import { CONFIG } from '../config';

interface NatBinding {
  sessionToken: number;
  engine: number;         // 0=RakNet 1=UDP 2=ENet
  publicIP: string;
  publicPort: number;
  localIP: string;
  localPort: number;
  hostAccount: number | null;
  relayMode: boolean;
  bound: boolean;
}

const natBindings = new WeakMap<Session, NatBinding>();

function room(s: Session, gs: GameState): RoomState | null {
  return s.room != null ? gs.rooms.get(s.room) ?? null : null;
}

export function startNat(s: Session, gs: GameState): void {
  const r = room(s, gs);
  if (!r) return;
  const token = cryptoRand32();
  const binding: NatBinding = {
    sessionToken: token, engine: 0,
    publicIP: '', publicPort: 0, localIP: '', localPort: 0,
    hostAccount: r.host, relayMode: false, bound: false,
  };
  natBindings.set(s, binding);
  // 32100: [sessionToken, echoParam, p2pNetEngine] (12 B)
  const w = new BinWriter();
  w.u32(token);
  w.u32(0);
  w.i32(0); // RakNet default
  s.send(32100, w.toUint8Array());
  log.debug('nat', `${s.remote} 32100 token=${token}`);
}

export function handle32101(s: Session, gs: GameState, p: Uint8Array): void {
  const b = natBindings.get(s);
  if (!b || p.length !== 12) return;
  const r = new BinReader(p);
  const echoedToken = r.u32();
  if (echoedToken !== b.sessionToken) {
    log.warn('nat', `${s.remote} 32101 invalid session token`);
    return;
  }
  r.u32();
  b.engine = r.i32();
  // 32102: [sessionToken, stunIP[16], stunPort] (22 B)
  const w = new BinWriter();
  w.u32(b.sessionToken);
  w.str(CONFIG.stun.host, 16);
  w.u16(CONFIG.stun.port);
  s.send(32102, w.toUint8Array());
}

export function parse32103(p: Uint8Array, expectedToken: number): { result: number; publicIP: string; publicPort: number; localIP: string; localPort: number } | null {
  if (p.length !== 53) return null;
  const r = new BinReader(p);
  if (r.u32() !== expectedToken) return null;
  const result = r.i8();
  const publicIP = r.str(16);
  const publicPort = r.u16();
  const localIP = r.str(16);
  const localPort = r.u16();
  r.skip(12); // avg RTT, probe count, error code
  return { result, publicIP, publicPort, localIP, localPort };
}

export function handle32103(s: Session, gs: GameState, p: Uint8Array): void {
  // 53 B STUN report: [token, pubIP[16], pubPort u16, locIP[16], locPort u16, rtt, probes]
  const b = natBindings.get(s);
  if (!b) return;
  // Vol 04: normal report is token[4], result[i8], publicIP[16], publicPort[u16],
  // localIP[16], localPort[u16], avgRTT[i32], probes[i32], error[i32]. A
  // 5-byte packet is the documented error notification, not a partial report.
  if (p.length === 5) {
    const error = new BinReader(p).skip(4).i8();
    log.warn('nat', `${s.remote} 32103 client reported discovery error ${error}`);
    return;
  }
  const report = parse32103(p, b.sessionToken);
  if (!report) {
    log.warn('nat', `${s.remote} malformed 32103 or invalid session token (${p.length}B)`);
    return;
  }
  const { result, publicIP, publicPort, localIP, localPort } = report;
  b.publicIP = publicIP;
  b.publicPort = publicPort;
  b.localIP = localIP;
  b.localPort = localPort;
  log.info('nat', `${s.remote} discovery=${result} public=${b.publicIP}:${b.publicPort}`);
  sendPeerExchange(s, gs, b);
}

function sendPeerExchange(s: Session, gs: GameState, b: NatBinding): void {
  const r = room(s, gs);
  if (!r) return;
  const peers = [...r.players.values()].filter((pl) => pl.account !== s.account);
  const n = Math.min(peers.length, 10);
  // 32106: [token, u32 count, count × 51 B endpoint]  (8 + 51N)
  const w = new BinWriter();
  w.u32(b.sessionToken);
  w.u32(n);
  for (let i = 0; i < n; i++) {
    const pl = peers[i];
    // endpoint slot: pubIP[16] pubPort u16 locIP[16] locPort u16 grade u8 … pad to 51
    w.str('', 16); w.u16(0); w.str('', 16); w.u16(0); w.u8(5);
    // fill remaining to 51 bytes total per slot
    const written = 16 + 2 + 16 + 2 + 1;
    for (let k = written; k < 51; k++) w.u8(0);
    void pl;
  }
  s.send(32106, w.toUint8Array());
  // 32108: [token, targetKbps] (8 B)
  const w8 = new BinWriter();
  w8.u32(b.sessionToken);
  w8.u32(512);
  s.send(32108, w8.toUint8Array());
}

export function handle32107(_s: Session, _gs: GameState, p: Uint8Array): void {
  // per-peer RTT report 12+41N — informational
  log.debug('nat', `32107 len=${p.length}`);
}

export function handle32109(_s: Session, _gs: GameState, p: Uint8Array): void {
  log.debug('nat', `32109 len=${p.length}`);
}

export function handle32113(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 32113: [token i32, status i32 (0=ready, -1=failed), port u16].
  if (p.length !== 10) { log.warn('nat', `${s.remote} malformed 32113 (${p.length}B)`); return; }
  const r = new BinReader(p);
  r.skip(4); // this sender variant writes zero here; association is the Session
  const status = r.i32();
  r.u16(); // sender reports 0 in the documented ready variant
  const b = natBindings.get(s);
  const roomState = room(s, gs);
  if (!b || !roomState) return;
  if (status !== 0) {
    log.warn('nat', `${s.remote} 32113 binding status=${status}; host announcement suppressed`);
    return;
  }
  b.bound = true;
  if (b.hostAccount === s.account) {
    for (const pl of roomState.players.values()) {
      if (pl.account === s.account) continue;
      const peerSession = sessionFor(pl.account);
      const peerBinding = peerSession ? natBindings.get(peerSession) : undefined;
      if (!peerSession || !peerBinding) continue;
      // S2C 32114 handler checks the recipient's own 32100 session token.
      const w = new BinWriter();
      w.u32(peerBinding.sessionToken);
      w.str(b.publicIP || '0.0.0.0', 16);
      w.u16(b.publicPort || 0);
      peerSession.send(32114, w.toUint8Array());
    }
    log.info('nat', `room ${roomState.id} host bound direct ${b.publicIP}:${b.publicPort}`);
  }
}

export function handle32115(s: Session, gs: GameState, p: Uint8Array): void {
  // C2S 32115 (8 B): peer confirmed host connection → room may start loading
  const r = room(s, gs);
  log.debug('nat', `${s.remote} peer-connected to host (room ${r?.id})`);
}

import { sessionByAccount } from './lobby';

function sessionFor(account: number): Session | undefined {
  return sessionByAccount.get(account);
}
