import { describe, expect, test } from 'bun:test';
import { createGameState, createRoom } from '../game/state';
import type { Session } from '../net/session';
import { disconnectSession, handle6006, handleChannelSelect, registerSession, sessionByAccount } from './lobby';

function fakeSession(account: number, room: number | null = null): Session {
  const s = {
    account, room, channel: 1, closed: false, remote: `test:${account}`,
    send() {}, close() { s.closed = true; },
  };
  return s as unknown as Session;
}

describe('lobby session lifecycle', () => {
  test('C2S 6006 requires the documented zero int32 before returning 6007', () => {
    const gs = createGameState();
    const s = fakeSession(9812299);
    const sent: Array<{ op: number; payload: Uint8Array }> = [];
    (s as unknown as { send(op: number, payload: Uint8Array): void }).send = (op, payload) => sent.push({ op, payload });
    handle6006(s, gs, new Uint8Array(4));
    expect(sent).toHaveLength(1);
    expect(sent[0].op).toBe(6007);
    expect(sent[0].payload.length).toBe(8 + gs.channels.size * 65);
    sent.length = 0;
    handle6006(s, gs, Uint8Array.of(1, 0, 0, 0));
    handle6006(s, gs, new Uint8Array());
    expect(sent).toHaveLength(0);
  });
  test('unverified 6008 cannot mutate channel membership or fake a 6007 response', () => {
    const gs = createGameState();
    const s = fakeSession(9812300);
    const sent: number[] = [];
    (s as unknown as { send(op: number): void }).send = (op) => sent.push(op);
    gs.channels.get(1)!.users.add(s.account!);
    const payload = new Uint8Array(4);
    new DataView(payload.buffer).setInt32(0, 2, true);
    handleChannelSelect(s, gs, payload);
    expect(s.channel).toBe(1);
    expect(gs.channels.get(1)!.users.has(s.account!)).toBe(true);
    expect(gs.channels.get(2)!.users.has(s.account!)).toBe(false);
    expect(sent).toEqual([]);
  });
  test('disconnect releases account, channel and room membership', () => {
    const gs = createGameState();
    const s = fakeSession(9812301);
    const room = createRoom(gs, 1, 'test', null, 0, 9812301, 6);
    room.players.set(s.account!, {
      account: s.account!, character: 0, team: 0, ready: false,
      loaded: false, loadingPct: 0, nickname: 'test',
    });
    s.room = room.id;
    gs.channels.get(1)!.users.add(s.account!);
    registerSession(s);

    disconnectSession(s, gs);
    expect(sessionByAccount.has(s.account!)).toBe(false);
    expect(gs.channels.get(1)!.users.has(s.account!)).toBe(false);
    expect(gs.rooms.has(room.id)).toBe(false);
  });

  test('stale disconnect does not unregister a newer session for the same account', () => {
    const gs = createGameState();
    const oldSession = fakeSession(9812302);
    const newSession = fakeSession(9812302);
    registerSession(oldSession);
    registerSession(newSession);
    disconnectSession(oldSession, gs);
    expect(sessionByAccount.get(newSession.account!)).toBe(newSession);
    sessionByAccount.delete(newSession.account!);
  });
});
