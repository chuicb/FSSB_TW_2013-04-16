/**
 * Match settlement: C2S 7051 (4 B result flags, 0x270001 loss) →
 * S2C 7052/7053 result rows (31 B canonical, 40 B extended when opt_idx_168).
 * Vol 08 §6.5. Vol 10 §6: host sends 6608 end → each peer sends 7051.
 */
import { BinReader } from '../util/binary';
import { log } from '../log';
import type { Session } from '../net/session';
import type { GameState, RoomState } from '../game/state';
import { getDb, nowSec } from '../db';

export function handle7051(s: Session, gs: GameState, p: Uint8Array): void {
  const flags = p.length >= 4 ? new BinReader(p).u32() : 0;
  const room = s.room != null ? gs.rooms.get(s.room) ?? null : null;
  if (!room) return;
  const me = room.players.get(s.account!);
  if (me) me.loaded = true; // result submitted
  log.info('result', `room ${room.id} 7051 from ${me?.nickname ?? s.account} flags=0x${flags.toString(16)}`);
  // When every player has submitted, settle
  const allDone = [...room.players.values()].every((pl) => pl.loaded);
  if (allDone) settleMatch(room, gs);
}

function settleMatch(room: RoomState, gs: GameState): void {
  const db = getDb();
  const now = nowSec();
  const settle = db.transaction(() => {
    db.query(`INSERT INTO matches (channel_id, room_id, mode, stage_index, score_a, score_b, winner_team, started_at, ended_at)
              VALUES (?,?,?,?,?,?,?,?,?)`)
      .run(room.channel, room.id, room.kind, room.stageIndex, room.scores[0], room.scores[1],
        room.scores[0] >= room.scores[1] ? 0 : 1, room.startTime ?? now, now);
    const matchId = db.query<{ id: number }, []>('SELECT last_insert_rowid() id').get()!.id;
    for (const pl of room.players.values()) {
      const won = (room.scores[0] >= room.scores[1] ? 0 : 1) === pl.team;
      const expGain = won ? 30 : 10;
      const ptGain = won ? 5 : 1;
      db.query(`INSERT INTO match_players (match_id, character_id, team, exp_gain, point_gain, mvp)
                VALUES (?,?,?,?,?,?)`)
        .run(matchId, pl.character, pl.team, expGain, ptGain, 0);
      db.query('UPDATE characters SET exp=exp+?, points=points+?, wins=wins+?, losses=losses+? WHERE id=?')
        .run(expGain, ptGain, won ? 1 : 0, won ? 0 : 1, pl.character);
    }
    return matchId;
  });
  const matchId = settle();
  // Do not emit a guessed 7052 body: the retail schema requires a 73-byte
  // fixed prefix plus mode-dependent records/reward sections. Persist the match
  // transactionally and keep the incomplete response explicitly visible.
  log.warn('result', `match ${matchId} persisted; S2C 7052 suppressed until full schema is implemented`);
  room.state = 'closing';
  gs.rooms.delete(room.id);
  log.info('result', `match ${matchId} settled ${room.scores[0]}:${room.scores[1]}`);
}
