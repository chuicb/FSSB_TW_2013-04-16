import { afterEach, describe, expect, test } from 'bun:test';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { getDb, closeDb } from '../db';
import type { GameState, RoomState } from '../game/state';
import { handle7051 } from './result';
import { sessionByAccount } from './lobby';

let tempDir: string | null = null;
afterEach(() => {
  sessionByAccount.clear();
  closeDb();
  if (tempDir) rmSync(tempDir, { recursive: true, force: true });
  tempDir = null;
});

describe('transactional match settlement', () => {
  test('persists match and rewards atomically without emitting incomplete result wire', () => {
    tempDir = mkdtempSync(join(tmpdir(), 'fssb-result-test-'));
    const db = getDb(join(tempDir, 'result.db'));
    db.query('INSERT INTO accounts (username,password,created_at) VALUES (?,?,?)').run('player','x',1);
    db.query('INSERT INTO characters (account_id,nickname,created_at) VALUES (?,?,?)').run(1,'Player',1);
    const room: RoomState = {
      id: 9, name: 'test', channel: 1, password: null, kind: 0, stageIndex: 1,
      maxPlayers: 6, players: new Map([[1, { account: 1, character: 1, team: 0, ready: true, loaded: true, loadingPct: 100, nickname: 'Player' }]]),
      state: 'in-match', gameId: 'test-game', host: 1, scores: [2,1], startTime: 100,
    };
    const gs: GameState = { channels: new Map(), rooms: new Map([[room.id, room]]), nextRoomId: 10 };
    const sent: Array<{ op: number; payload: Uint8Array }> = [];
    sessionByAccount.set(1, { closed: false, send(op: number, payload: Uint8Array) { sent.push({ op, payload }); } } as any);
    const sender = { room: 9, account: 1, remote: 'player' } as any;
    handle7051(sender, gs, new Uint8Array(4));
    expect(db.query<{ n: number }, []>('SELECT COUNT(*) n FROM matches').get()!.n).toBe(1);
    expect(db.query<{ n: number }, []>('SELECT COUNT(*) n FROM match_players').get()!.n).toBe(1);
    expect(db.query<{ exp: number; points: number; wins: number }, []>('SELECT exp,points,wins FROM characters WHERE id=1').get()).toEqual({ exp: 30, points: 5, wins: 1 });
    expect(sent).toHaveLength(0); // never emit the known-incomplete 7052 envelope
    expect(gs.rooms.has(9)).toBe(false);
  });
});
