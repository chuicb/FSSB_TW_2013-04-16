/**
 * Match settlement: C2S 7051 (4 B result flags, 0x270001 loss) →
 * S2C 7052/7053 result rows (31 B canonical, 40 B extended when opt_idx_168).
 * Vol 08 §6.5. Vol 10 §6: host sends 6608 end → each peer sends 7051.
 */
import { BinReader, BinWriter } from '../util/binary';
import { log } from '../log';
import type { Session } from '../net/session';
import type { GameState, RoomState } from '../game/state';
import { getDb, nowSec } from '../db';
import { sessionByAccount } from './lobby';

const RESULT_ROW = 31;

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
    // S2C 7052 per-player result rows (31 B each)
    const w = new BinWriter();
    w.i32(1); // rowCount
    w.str(pl.nickname, 16);
    w.i32(won ? 1 : 0);
    w.i32(room.scores[pl.team]);
    w.i32(expGain);
    w.i32(ptGain);
    w.u8(0); // mvp
    w.u8(0); w.u8(0); w.u8(0); // pad to 31
    const payload = w.toUint8Array();
    if (payload.length > RESULT_ROW) log.warn('result', `7052 row ${payload.length} > ${RESULT_ROW}`);
    sessionByAccount.get(pl.account)?.send(7052, payload);
  }
  room.state = 'closing';
  gs.rooms.delete(room.id);
  log.info('result', `match ${matchId} settled ${room.scores[0]}:${room.scores[1]}`);
}
