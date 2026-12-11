/**
 * Game UDP service (port 10004): Lurker envelopes, FSGameStartProcessMgr probes,
 * D1 mesh forwarding between room peers, D2 relay (verbatim forward per U7),
 * P2P 1019 host-echo (catalogue §4.3).
 *
 * The server is a coordinator/relay here, not a game simulator: P2P gameplay
 * frames (1000–20006) flow peer-to-peer; the server only:
 *  - answers 0x30 STUN probes with the observed endpoint,
 *  - answers 0x35 relay tickets and pairs D2 senders,
 *  - forwards D1/D2 frames between ticket-paired endpoints (verbatim — never
 *    re-serialised, so the D2 header ambiguity U7 cannot corrupt frames),
 *  - echoes P2P 1019 to the sender (host-echo semantics).
 */
import { parseD1, buildStunEcho, buildRelayTicketReply } from '../protocol/lurker';
import { decompose } from '../protocol/composer';
import { log } from '../log';
import { CONFIG } from '../config';

export interface UdpReply {
  payload: Uint8Array | null;
  to?: { address: string; port: number };
  toMany?: Array<{ address: string; port: number }>;
}

interface PeerReg { token: number; addr: string; port: number; expiresAt: number; }
interface RelayReg { address: string; port: number; expiresAt: number; }
interface RelayGroup { expectedPlayers: number; endpoints: Map<string, RelayReg>; }

const MAX_UDP_REGISTRATIONS = 1024;
const UDP_REGISTRATION_TTL_MS = 60_000;
const tokenPeers = new Map<number, PeerReg[]>();
const relaySessions = new Map<number, RelayGroup>(); // documented relaySessionID -> bounded endpoint cohort

export function handleUdp(data: Uint8Array, rinfo: { address: string; port: number }): UdpReply {
  if (data.length === 0) return { payload: null };
  const first = data[0];
  const key = `${rinfo.address}:${rinfo.port}`;

  // 0x30 STUN/echo probe → 27 B echo with observed endpoint
  if (first === 0x30 && (data.length === 9 || data.length === 27)) {
    const token = readU32(data, 1);
    const tick = readU32(data, 5);
    return { payload: buildStunEcho(token, tick, rinfo.address, rinfo.port) };
  }

  // 0x31 hole-punch probe: forward to the other registered endpoint of the token
  if (first === 0x31 && data.length === 24) {
    const token = readU32(data, 1);
    const now = Date.now();
    const peers = (tokenPeers.get(token) ?? []).filter((p) => p.expiresAt > now);
    tokenPeers.set(token, peers);
    for (const p of peers) {
      if (p.addr === rinfo.address && p.port === rinfo.port) continue;
      return { payload: data, to: { address: p.addr, port: p.port } };
    }
    return { payload: null };
  }

  // 0x35 ticket begins with documented relaySessionID and playerCount; only
  // endpoints carrying the same session ID may share relayed D2 traffic.
  if (first === 0x35 && data.length === 45) {
    const ticket = new DataView(data.buffer, data.byteOffset, data.byteLength);
    const relaySessionId = ticket.getUint32(1, true);
    const playerCount = ticket.getUint32(5, true);
    if (relaySessionId === 0 || playerCount < 1 || playerCount > 10) return { payload: null };
    const now = Date.now();
    for (const [id, group] of relaySessions) {
      for (const [endpoint, reg] of group.endpoints) if (reg.expiresAt <= now) group.endpoints.delete(endpoint);
      if (group.endpoints.size === 0) relaySessions.delete(id);
    }
    let group = relaySessions.get(relaySessionId);
    if (group && group.expectedPlayers !== playerCount) return { payload: null };
    if (!group) {
      group = { expectedPlayers: playerCount, endpoints: new Map() };
      relaySessions.set(relaySessionId, group);
    }
    if (!group.endpoints.has(key) && group.endpoints.size >= group.expectedPlayers) return { payload: null };
    group.endpoints.set(key, { address: rinfo.address, port: rinfo.port, expiresAt: now + UDP_REGISTRATION_TTL_MS });
    // Bound aggregate endpoints while preserving the current session entry.
    while ([...relaySessions.values()].reduce((n, cohort) => n + cohort.endpoints.size, 0) > MAX_UDP_REGISTRATIONS) {
      const [oldestId, oldestGroup] = relaySessions.entries().next().value ?? [];
      if (!oldestGroup || oldestId === undefined) break;
      const oldestEndpoint = oldestGroup.endpoints.keys().next().value;
      if (oldestEndpoint === undefined) { relaySessions.delete(oldestId); continue; }
      oldestGroup.endpoints.delete(oldestEndpoint);
      if (oldestGroup.endpoints.size === 0) relaySessions.delete(oldestId);
    }
    // ACK advertises this relay listener's port, never the client's ephemeral port.
    return { payload: buildRelayTicketReply(CONFIG.p2pUdp.port) };
  }

  // 0xD1 direct frame: 1019 host-echo, else forward to relay partner if any
  if (first === 0xd1) {
    const parsed = parseD1(data);
    if (!parsed) return { payload: null };
    const inner = decompose(parsed.inner);
    if (inner && inner[0] === 1019) {
      return { payload: data }; // host echo back to sender
    }
    return forward(key, data);
  }

  // 0xD2 relay frame: route only within the ticket's relaySessionID cohort.
  if (first === 0xd2) return forward(key, data);

  log.debug('udp', `ignored ${data.length}B from ${key} first=0x${first.toString(16)}`);
  return { payload: null };
}

function forward(key: string, data: Uint8Array): UdpReply {
  const now = Date.now();
  for (const [sessionId, group] of relaySessions) {
    if (!group.endpoints.has(key)) continue;
    const destinations: Array<{ address: string; port: number }> = [];
    for (const [endpoint, peer] of group.endpoints) {
      if (peer.expiresAt <= now) { group.endpoints.delete(endpoint); continue; }
      if (endpoint !== key) destinations.push({ address: peer.address, port: peer.port });
    }
    if (group.endpoints.size === 0) relaySessions.delete(sessionId);
    return destinations.length ? { payload: data, toMany: destinations } : { payload: null };
  }
  return { payload: null };
}

export function registerUdpPeer(token: number, addr: string, port: number): void {
  const now = Date.now();
  let list = (tokenPeers.get(token) ?? []).filter((p) => p.expiresAt > now);
  const existing = list.find((p) => p.addr === addr && p.port === port);
  if (existing) existing.expiresAt = now + UDP_REGISTRATION_TTL_MS;
  else {
    if (list.length >= MAX_UDP_REGISTRATIONS) list = list.slice(-MAX_UDP_REGISTRATIONS + 1);
    list.push({ token, addr, port, expiresAt: now + UDP_REGISTRATION_TTL_MS });
  }
  tokenPeers.set(token, list);
  while (tokenPeers.size > MAX_UDP_REGISTRATIONS) {
    const oldest = tokenPeers.keys().next().value;
    if (oldest === undefined) break;
    tokenPeers.delete(oldest);
  }
}

function readU32(b: Uint8Array, off: number): number {
  return (b[off] | (b[off + 1] << 8) | (b[off + 2] << 16) | (b[off + 3] << 24)) >>> 0;
}
