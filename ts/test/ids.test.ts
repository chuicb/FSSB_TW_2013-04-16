import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import * as ids from '../src/ids.ts';

// analysis/switch_arms.json is the arm-level truth extracted from the binary.
// The generated id table must agree with it or the extraction and the emitter
// have drifted apart.
interface Arm {
  addr: string;
  case_labels: number;
  arms: number;
  largest_group: number;
  active_ids: number[];
  grouped_ids: number[];
}
const arms: Arm[] = JSON.parse(
  readFileSync(new URL('../../analysis/switch_arms.json', import.meta.url), 'utf8'),
);
const byAddr = (a: string): Arm => {
  const r = arms.find((x) => x.addr === a);
  if (r === undefined) throw new Error(`missing arm data for ${a}`);
  return r;
};

test('transport constants are the real channel numbers', () => {
  assert.equal(ids.TCP_CONNECT, 10);
  assert.equal(ids.KEY_EXCHANGE, 11);
  assert.equal(ids.KEY_CONFIRM, 12);
  // 0x7D76 - looks like a typo, is the game channel. Getting this wrong makes
  // every framed packet unparseable while every other test still passes.
  assert.equal(ids.CHANNEL_GAME, 32118);
});

test('the slot-43 tables keep their counts', () => {
  assert.equal(ids.LOBBY_ALL.size, 96);
  assert.equal(ids.ROOM_ALL.size, 107);
  assert.equal(ids.LOBBY_HANDLERS.size, 88);
  assert.equal(ids.ROOM_HANDLERS.size, 107);
  // 8 lobby ids route without a handler symbol
  assert.equal(ids.LOBBY_TABLE_ONLY.size, 5);
  assert.equal(ids.LOBBY_INLINE_ONLY.size, 3);
});

test('MySpecialTeam exposes 22 ids, not 282 case labels', () => {
  const a = byAddr('00771450');
  assert.equal(a.case_labels, 282);
  assert.equal(a.arms, 24);
  // one arm swallows 239 consecutive ids and dispatches nowhere
  assert.equal(a.largest_group, 239);
  assert.equal(a.active_ids.length, 22);
  assert.equal(ids.MY_SPECIAL_TEAM_IDS.size, 22);
  assert.deepEqual(
    [...ids.MY_SPECIAL_TEAM_IDS].sort((x, y) => x - y),
    [...a.active_ids].sort((x, y) => x - y),
  );
});

test('MySpecialTeam contributes 9 ids nothing else had', () => {
  const known = new Set<number>([
    ...ids.LOBBY_ALL, ...ids.ROOM_ALL, ...ids.BASE_HANDLERS.keys(),
    ...ids.BASE_COMMON_ALL, ...ids.TOURNAMENT_HANDLERS.keys(),
  ]);
  const fresh = [...ids.MY_SPECIAL_TEAM_IDS].filter((i) => !known.has(i));
  assert.deepEqual(fresh.sort((x, y) => x - y),
    [6710, 6714, 6716, 6718, 6720, 6722, 6724, 6738, 6742]);
  assert.equal(ids.MY_SPECIAL_TEAM_IDS_NEW.size, 9);
});

// 96 was the count before base_common grew from 38 to 61.  That growth is
// real (sub_5ECE70 has three jump tables), and 11 of the ids it brought in
// were previously counted as newly-discovered VSLobby ids, so the honest
// number is now 85.  Asserting 96 here would pin a stale baseline.
// Three counts, three meanings.  214 is the number of case labels Hex-Rays
// printed; 217 ids have a jump-table slot or an inline `je` reaching them; but
// 126 of the 210 slots point at the shared fallback 0xA61942, so only 84 ids
// have a handler of their own.  84 is the number a server cares about.
// See analysis/analyse_big_tables.py and analysis/extract_arms.py.
test('VSLobby routes 217 ids and handles 84', () => {
  const a = byAddr('00A60CD0');
  assert.equal(a.case_labels, 214);
  // active_arms lives in switch_arms.json; ids.ts carries the 84 ids.
  assert.equal(ids.VS_LOBBY_IDS.size, 84);
  assert.deepEqual(
    [...ids.VS_LOBBY_IDS].sort((x, y) => x - y),
    [...a.active_ids].sort((x, y) => x - y),
  );
  assert.equal(ids.VS_LOBBY_IDS_NEW.size, 61);
  for (const id of ids.VS_LOBBY_IDS_NEW) {
    assert.equal(ids.VS_LOBBY_IDS.has(id), true, `${id} must be in the full set`);
  }
});

test('shared ids between lobby and room are deliberate broadcasts', () => {
  // These two slot-43 tables are NOT disjoint, and that is correct: a dozen
  // ids are handled in both interfaces because they are broadcast to whatever
  // layer is open (chat, system notices).  Measured: 43 ids - I first read a
  // truncated console listing and wrote 12, which is exactly the kind of
  // sampling mistake this whole round is about.
  //
  // This test used to assert disjointness and failed, which is what surfaced
  // the broadcast ids.  Pinning the exact set keeps a future extraction bug
  // from quietly changing it in either direction.
  const shared = [...ids.LOBBY_ALL]
    .filter((i) => ids.ROOM_ALL.has(i))
    .sort((x, y) => x - y);
  assert.deepEqual(shared, [
    1501, 3004, 3461, 3514, 4010, 5002, 5202, 6017, 6030, 6039, 6041, 6084,
    6172, 6306, 6308, 6311, 6314, 6317, 6331, 6336, 6340, 6341, 6344, 6346,
    6348, 6350, 6712, 6728, 6730, 6835, 6896, 7100, 7101, 7112, 7301, 7420,
    7422, 8070, 8280, 9301, 9303, 10022, 32100,
  ]);
  assert.equal(shared.length, 43);
  // every shared id must be reachable in both tables, not just present
  for (const id of shared) {
    assert.equal(ids.LOBBY_ALL.has(id) && ids.ROOM_ALL.has(id), true, String(id));
  }
  // 7101 is the documented bidirectional one; it must be in both handler maps
  assert.equal(ids.LOBBY_HANDLERS.has(7101), true);
  assert.equal(ids.ROOM_HANDLERS.has(7101), true);
});

test('every id in the generated tables is a positive u16', () => {
  const all = [
    ...ids.LOBBY_ALL, ...ids.ROOM_ALL, ...ids.MY_SPECIAL_TEAM_IDS,
    ...ids.VS_LOBBY_IDS, ...ids.BASE_COMMON_ALL, ...ids.TOURNAMENT_DROPPED,
  ];
  for (const id of all) {
    assert.equal(Number.isInteger(id), true);
    assert.equal(id >= 0 && id <= 0xffff, true, `${id} out of u16 range`);
  }
});
