import { describe, expect, test } from 'bun:test';
import { BinWriter, decodeStr } from '../util/binary';
import { handle32103, handle32113, parse32103, startNat } from './nat';
import { createGameState, createRoom } from '../game/state';
import { registerSession, sessionByAccount } from './lobby';
import type { Session } from '../net/session';

function fakeSession(account: number, room: number): Session & { sent: Array<{ op: number; payload: Uint8Array }> } {
  const session = {
    account, room, remote: `nat-test:${account}`, closed: false, observerTransport: false,
    sent: [] as Array<{ op: number; payload: Uint8Array }>,
    send(op: number, payload: Uint8Array) { this.sent.push({ op, payload }); },
  };
  return session as unknown as Session & { sent: Array<{ op: number; payload: Uint8Array }> };
}

describe('C2S 32103 NAT report schema', () => {
  test('parses fields at documented offsets and requires the active token', () => {
    const packet = new BinWriter()
      .u32(0x12345678).i8(-2)
      .str('198.51.100.7', 16).u16(4567)
      .str('192.0.2.9', 16).u16(7654)
      .i32(31).i32(4).i32(0)
      .toUint8Array();
    expect(packet.length).toBe(53);
    expect(parse32103(packet, 0x12345678)).toEqual({
      result: -2,
      publicIP: '198.51.100.7', publicPort: 4567,
      localIP: '192.0.2.9', localPort: 7654,
    });
    expect(parse32103(packet, 0x12345679)).toBeNull();
    expect(parse32103(packet.subarray(0, 52), 0x12345678)).toBeNull();
  });

  test('host announcement is sent with each recipient session token and only on ready status', () => {
    const gs = createGameState();
    const room = createRoom(gs, 1, 'nat-test', null, 0, 71001, 6);
    const host = fakeSession(71001, room.id);
    const peer = fakeSession(71002, room.id);
    room.players.set(71001, { account: 71001, character: 0, team: 0, ready: true, loaded: false, loadingPct: 0, nickname: 'host' });
    room.players.set(71002, { account: 71002, character: 0, team: 1, ready: true, loaded: false, loadingPct: 0, nickname: 'peer' });
    registerSession(host);
    registerSession(peer);
    startNat(host, gs);
    startNat(peer, gs);
    const tokenFor = (s: typeof host) => new DataView(s.sent.find((x) => x.op === 32100)!.payload.buffer).getUint32(0, true);
    const hostToken = tokenFor(host);
    const peerToken = tokenFor(peer);
    const report = (token: number, ip: string) => new BinWriter()
      .u32(token).i8(0).str(ip, 16).u16(44000).str('192.0.2.4', 16).u16(44000)
      .i32(10).i32(3).i32(0).toUint8Array();
    handle32103(host, gs, report(hostToken, '198.51.100.40'));
    handle32103(peer, gs, report(peerToken, '198.51.100.41'));

    handle32113(host, gs, new BinWriter().u32(0).i32(-1).u16(0).toUint8Array());
    expect(peer.sent.some((x) => x.op === 32114)).toBe(false);
    handle32113(host, gs, new BinWriter().u32(0).i32(0).u16(0).toUint8Array());
    const hostNotice = peer.sent.find((x) => x.op === 32114)!.payload;
    const r = new DataView(hostNotice.buffer, hostNotice.byteOffset, hostNotice.byteLength);
    expect(r.getUint32(0, true)).toBe(peerToken);
    expect(decodeStr(hostNotice.subarray(4, 20))).toBe('198.51.100.40');
    expect(r.getUint16(20, true)).toBe(44000);
    sessionByAccount.delete(host.account!);
    sessionByAccount.delete(peer.account!);
  });
});
