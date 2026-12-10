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
}

interface PeerReg { token: number; addr: string; port: number; expiresAt: number; }
interface RelayReg { partner: string | null; expiresAt: number; }

const MAX_UDP_REGISTRATIONS = 1024;
const UDP_REGISTRATION_TTL_MS = 60_000;
const tokenPeers = new Map<number, PeerReg[]>();
const relayPairs = new Map<string, RelayReg>(); // addr:port → partner addr:port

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

  // 0x35 relay ticket → [0x35, u16 port]; pair with the waiting registrant
  if (first === 0x35 && data.length === 45) {
    const now = Date.now();
    for (const [k, v] of relayPairs) if (v.expiresAt <= now) relayPairs.delete(k);
    if (!relayPairs.has(key)) {
      while (relayPairs.size >= MAX_UDP_REGISTRATIONS) {
        const oldest = relayPairs.keys().next().value;
        if (oldest === undefined) break;
        relayPairs.delete(oldest);
      }
    }
    const previous = relayPairs.get(key);
    if (previous?.partner) {
      const peer = relayPairs.get(previous.partner);
      if (peer?.partner === key) relayPairs.set(previous.partner, { partner: null, expiresAt: peer.expiresAt });
    }
    relayPairs.set(key, { partner: null, expiresAt: now + UDP_REGISTRATION_TTL_MS });
    for (const [k, v] of relayPairs) {
      if (k !== key && v.partner === null && v.expiresAt > now) {
        relayPairs.set(key, { partner: k, expiresAt: now + UDP_REGISTRATION_TTL_MS });
        relayPairs.set(k, { partner: key, expiresAt: now + UDP_REGISTRATION_TTL_MS });
        break;
      }
    }
    // The ACK advertises this relay listener's port, not the client's ephemeral source port.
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

  // 0xD2 relay frame: VERBATIM forward to paired partner (U7)
  if (first === 0xd2) return forward(key, data);

  log.debug('udp', `ignored ${data.length}B from ${key} first=0x${first.toString(16)}`);
  return { payload: null };
}

function forward(key: string, data: Uint8Array): UdpReply {
  const registration = relayPairs.get(key);
  if (!registration || registration.expiresAt <= Date.now() || !registration.partner) {
    if (registration?.expiresAt && registration.expiresAt <= Date.now()) relayPairs.delete(key);
    return { payload: null };
  }
  const idx = registration.partner.lastIndexOf(':');
  return { payload: data, to: { address: registration.partner.slice(0, idx), port: Number(registration.partner.slice(idx + 1)) } };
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
