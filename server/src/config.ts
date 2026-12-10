/**
 * Server configuration — every hardcoded client constant this server must honour
 * is pinned here with its provenance (see docs/protocol/AUDIT-gap-register.md §3
 * and docs/protocol/AUDIT-server-coverage.md).
 */

export const PROTOCOL = {
  /** `szClientProtocolToken` — C2S 15001 +0x00 / C2S 1003 +0xBC, Vol 10 §3.1/§4.1. */
  BUILD_TOKEN: 'A187FC0631150D53',
  /** C2S 11 payload key masks (sub_5C8D60): skey ^ 0x453AB2F9, ckey ^ 0x177EEA12. */
  SKEY_MASK: 0x453ab2f9,
  CKEY_MASK: 0x177eea12,
  /** Skin version reported by ui_login.pak/skin.bml ("Ver4.12"). */
  SKIN_VERSION: '4.12',
  /** Patch manifest build (Fullfileinfo.patch pw2). */
  PATCH_BUILD: '23514',
  /** AhnLab HackShield gamekey (Vol 02 §1.1; must be 1017 for S2C 6381 interlock). */
  HSHIELD_GAMEKEY: 1017,
} as const;

export interface Endpoint {
  host: string;
  port: number;
}

export interface ServerConfig {
  /** Auth TCP — default client target 203.73.22.71:10001 (Option.ini [GAME]). */
  auth: Endpoint;
  /** Channel / Lobby / Room / Match TCP (S2C 9185 / channel-list handoff target). */
  zone: Endpoint;
  /** Observer broadcast TCP (plaintext Lurker 8-byte header). */
  observer: Endpoint;
  /** P2P UDP: Lurker relay (0xD1/0xD2) + FSGameStartProcessMgr probes (0x30/0x31/0x61/0x35). */
  p2pUdp: Endpoint;
  /** STUN server advertised to clients; deployment default is only a placeholder. */
  stun: Endpoint;
  /** Patch/bootstrap HTTP (FSLauncherVck_TWN.vck / Fullfileinfo.patch static). */
  http: Endpoint;
  /** SQLite database path. */
  dbPath: string;
  /** Channel table served by S2C 6007. */
  channels: { id: number; name: string; type: number; minLv: number; maxLv: number; maxUsers: number; port: number; status: number; flags: number }[];
  /** Auth S2C 1004 serverEntryCount rows { serverIdx, populationWeight }. */
  serverEntries: { idx: number; weight: number }[];
}

export function parseWireHost(name: string, raw: string | undefined, fallback: string, width: number): string {
  const value = raw?.trim() || fallback;
  if (value.includes('\\0') || new TextEncoder().encode(value).length >= width) {
    throw new Error(`${name} must fit in a NUL-terminated ${width}-byte wire field`);
  }
  return value;
}

export function parsePort(name: string, raw: string | undefined, fallback: number): number {
  if (raw == null || raw.trim() === '') return fallback;
  const value = Number(raw);
  if (!Number.isInteger(value) || value < 1 || value > 65535) {
    throw new Error(`${name} must be an integer TCP/UDP port in 1..65535; got ${JSON.stringify(raw)}`);
  }
  return value;
}

const zonePort = parsePort('FSSB_ZONE_PORT', process.env.FSSB_ZONE_PORT, 10002);
const channelPort = zonePort;

export const CONFIG: ServerConfig = {
  auth: { host: '0.0.0.0', port: parsePort('FSSB_AUTH_PORT', process.env.FSSB_AUTH_PORT, 10001) },
  zone: { host: '0.0.0.0', port: zonePort },
  observer: { host: '0.0.0.0', port: parsePort('FSSB_OBS_PORT', process.env.FSSB_OBS_PORT, 10003) },
  p2pUdp: { host: '0.0.0.0', port: parsePort('FSSB_P2P_PORT', process.env.FSSB_P2P_PORT, 10004) },
  // Historical TW endpoint from the notes; override for deployment. It is not live-verified.
  stun: { host: parseWireHost('FSSB_STUN_HOST', process.env.FSSB_STUN_HOST, '203.73.22.71', 16), port: parsePort('FSSB_STUN_PORT', process.env.FSSB_STUN_PORT, 3478) },
  http: { host: '0.0.0.0', port: parsePort('FSSB_HTTP_PORT', process.env.FSSB_HTTP_PORT, 8080) },
  dbPath: process.env.FSSB_DB ?? new URL('../data/fssb.db', import.meta.url).pathname,
  channels: [
    { id: 1, name: '新手頻道 1', type: 0, minLv: 1, maxLv: 10, maxUsers: 200, port: channelPort, status: 0, flags: 0 },
    { id: 2, name: '一般頻道 1', type: 1, minLv: 1, maxLv: 30, maxUsers: 300, port: channelPort, status: 0, flags: 0 },
    { id: 3, name: '高手頻道 1', type: 2, minLv: 20, maxLv: 99, maxUsers: 300, port: channelPort, status: 0, flags: 0 },
    { id: 4, name: '自由頻道 1', type: 3, minLv: 1, maxLv: 99, maxUsers: 300, port: channelPort, status: 0, flags: 0 },
  ],
  serverEntries: [
    { idx: 0, weight: 1 },
    { idx: 1, weight: 1 },
  ],
};
