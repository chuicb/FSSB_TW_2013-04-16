/**
 * 3002 (S2C_ROOM_INFO) list framing — the full sub_709E00 assignment map
 * (packet-layout-audit.md §8.6):
 *
 *   [branch preamble: 2–4 dwords, conditional]  ← zeroed here (kept length)
 *   [header object chain 91B]:
 *     dw4@0; cp33 name@4; cp17@37; dw4@54; dw4 COUNT@58; dw4@62; dw4@66;
 *     dw4@70; byte1@74; dw4@78; dw4@82; dw4@86; w2@90; w2@92
 *   [N × entry 10B]: dw4 →v109[3i+20]; w2 →v109[3i+21]; dw4 →v109[3i+22]
 *
 * Count field = L464881 (`v109[15] = *(_DWORD *)Src` → for-cond).
 * The 172B blocks seen near the loop are qmemcpy UI-internal transfers
 * (widget sync), NOT wire data — the entry is exactly 10B (R62
 * correction of the earlier 1,046B claim).
 * The preamble width is branch-dependent in the client (2–4 dwords); the
 * encoder emits the maximal 4-dword form zeroed (the client's first three
 * reads v110/v111/v112 are unconditional; the 4th is the either-branch
 * state dword — exactly one is consumed).
 */
export const PREAMBLE_DWORDS = 4;
export const HEADER_CHAIN_LEN = 91;
export const ENTRY_LEN = 10;
export const COUNT_OFFSET = 58; // within the header chain

export interface RoomEntry {
  a: number; // dw4 → v109[3i+20]
  b: number; // w2 → v109[3i+21]
  c: number; // dw4 → v109[3i+22]
}

/** Real-data header fills (§8.6/§8.21 TRUE offsets) — the no-zero-fill
 * directive: every value is real (IDs, counts) or an honest empty. */
export interface RoomHeaderStats {
  channelId: number; // dw@54 = v109[14] ID slot (proven, §8.21)
  name17: string; // cp17@37 second name block (17B)
  counts: [number, number, number]; // dw@62/66/75 — real server counts
  players: number; // w2@87 (v109[18] lo — real count)
  watchers: number; // w2@89 (v109[18] hi — 0 = none, truthful)
}

export function encodeRoomList(
  name: string,
  entries: RoomEntry[],
  stats?: RoomHeaderStats,
): Uint8Array {
  const total =
    PREAMBLE_DWORDS * 4 + HEADER_CHAIN_LEN + entries.length * ENTRY_LEN;
  const body = new Uint8Array(total);
  const view = new DataView(body.buffer);
  const headerOff = PREAMBLE_DWORDS * 4;
  // name: NUL-padded 33B at chain@4
  for (let i = 0; i < Math.min(name.length, 32); i++) {
    body[headerOff + 4 + i] = name.charCodeAt(i);
  }
  if (stats) {
    // TRUE chain offsets (sub_709E00 Src advances verbatim, §8.21):
    // dw@54 = the ID slot (v109[14]) — real channel ID, never a stat.
    view.setUint32(headerOff + 54, stats.channelId >>> 0, true);
    view.setUint32(headerOff + 62, stats.counts[0] >>> 0, true);
    view.setUint32(headerOff + 66, stats.counts[1] >>> 0, true);
    view.setUint32(headerOff + 75, stats.counts[2] >>> 0, true);
    for (let k = 0; k < 17 && k < stats.name17.length; k++) {
      body[headerOff + 37 + k] = stats.name17.charCodeAt(k) & 0xff;
    }
    view.setUint16(headerOff + 87, stats.players & 0xffff, true);
    view.setUint16(headerOff + 89, stats.watchers & 0xffff, true);
  }
  view.setUint32(headerOff + COUNT_OFFSET, entries.length, true);
  let off = headerOff + HEADER_CHAIN_LEN;
  for (const e of entries) {
    view.setUint32(off, e.a >>> 0, true);
    view.setUint16(off + 4, e.b & 0xffff, true);
    view.setUint32(off + 6, e.c >>> 0, true);
    off += ENTRY_LEN;
  }
  return body;
}

// --- 6030 room-user-state frame (§8.18, sub_816B00) -------------------

export interface Entry6030 {
  name: string;
  flags: [number, number]; // 2 bytes
  head4: number[]; // exactly 4 dw
  mid1: number; // dw
  equip14: number[]; // exactly 14 dw (equipment slots — real values)
  tail5: number[]; // exactly 5 dw
  items: Array<[number, number]>; // n × 2dw
  final: number; // dw
}

/** [dw count@0] + per entry [15B name][2b][4dw][dw][14 × dw equip]
 * [5 dw][dw n][n × 2dw items][dw] = 121 + 8n bytes per entry (§8.18).
 * Names/equipment/items come from real user data — no zero-fills where
 * the caller has real values. */
export function encode6030(entries: Entry6030[]): Uint8Array {
  const inner = (e: Entry6030): number =>
    15 + 2 + 16 + 4 + 56 + 20 + 4 + e.items.length * 8 + 4;
  const total = 4 + entries.reduce((s, e) => s + inner(e), 0);
  const body = new Uint8Array(total);
  const view = new DataView(body.buffer);
  view.setUint32(0, entries.length, true);
  let off = 4;
  for (const e of entries) {
    if (e.head4.length !== 4) throw new Error('6030: need exactly 4 head dw');
    if (e.equip14.length !== 14) throw new Error('6030: need exactly 14 equip dw');
    if (e.tail5.length !== 5) throw new Error('6030: need exactly 5 tail dw');
    for (let i = 0; i < 15; i++) {
      body[off + i] = i < e.name.length ? e.name.charCodeAt(i) & 0xff : 0;
    }
    body[off + 15] = e.flags[0] & 0xff;
    body[off + 16] = e.flags[1] & 0xff;
    let p = off + 17;
    for (const v of e.head4) { view.setUint32(p, v >>> 0, true); p += 4; }
    view.setUint32(p, e.mid1 >>> 0, true); p += 4;
    for (const v of e.equip14) { view.setUint32(p, v >>> 0, true); p += 4; }
    for (const v of e.tail5) { view.setUint32(p, v >>> 0, true); p += 4; }
    view.setUint32(p, e.items.length, true); p += 4;
    for (const [a, b] of e.items) {
      view.setUint32(p, a >>> 0, true);
      view.setUint32(p + 4, b >>> 0, true);
      p += 8;
    }
    view.setUint32(p, e.final >>> 0, true); p += 4;
    off = p;
  }
  return body;
}

// --- 6084/6087/6090/6122 small room frames (§8.20) --------------------

/** 6087/6090 boolean signal frames: [dw bool@0] = 4B (verified: the
 * receiver sets a single UI flag from *a2 != 0; R93 code fix). */
export function encodeBoolSignal(on: boolean): Uint8Array {
  const body = new Uint8Array(4);
  new DataView(body.buffer).setUint32(0, on ? 1 : 0, true);
  return body;
}

/** 6122 zero-wire UI refresh: the receiver reads nothing from the body
 * (§8.20 — same class as 3014; R93 code fix). Empty = faithful frame. */
export function encodeUiRefresh6122(): Uint8Array {
  return new Uint8Array(0);
}

/** 6132 name frame: [15B name@0] (cp15 → this+1703; R93 code fix —
 * the player-match key frame). */
export function encodeName6132(name: string): Uint8Array {
  const body = new Uint8Array(15);
  for (let i = 0; i < 15 && i < name.length; i++) {
    body[i] = name.charCodeAt(i) & 0xff;
  }
  return body;
}

/** 6054 room-password frame (§8.23, sub_836CC0): [17B password@0] —
 * feeds the textinput_roompass widget; the verified prefix is the 17B
 * block (the tail after Src=a2+17 is helper-mediated, red-line). */
export function encodeRoomPass6054(password: string): Uint8Array {
  const body = new Uint8Array(17);
  for (let i = 0; i < 17 && i < password.length; i++) {
    body[i] = password.charCodeAt(i) & 0xff;
  }
  return body;
}

/** 6017 op-1 member record (§8.18 + docs/generated/room-roster.md 38-point
 * map, sub_813C60). Frame = [dw op@0=1][dw iTeamID@4] + op-1 fields;
 * total 150+4n (n = catalog keys). Field values follow the no-zero-fill
 * directive: real where the server has data, honest 0/empty where the
 * semantic slot is red-line or has no decoded source. */
export interface Member6017 {
  teamId: number; // dw@4 -> R+16 (roster team slot)
  gameId: string; // 15B@8 -> name lookup key (GameID)
  chief: number; // dw@23 -> R+736 iChief (0 member / 1 host / 2 alt)
  readyFlag: number; // dw@27 -> R+704 (ready toggle slot, room-ready.md)
  slot708: number; // w2@31 -> R+708 (undecoded, honest 0)
  slot710: number; // w2@33 -> R+710 (undecoded, honest 0)
  sex: number; // b@35 btUserSex
  inPcRoom: number; // b@36 btInPCRoom (0 outside PC rooms, truthful)
  level: number; // dw@37 iLevel
  slot976: number; // dw@41 -> R+976 (undecoded)
  slot692: number; // dw@45 -> R+692 (undecoded)
  position: number; // dw@49 iPosition
  characterType: number; // dw@53 iCharacterType
  face: number; // dw@57 iFace
  height: number; // dw@61 iHeight
  catalog: number[]; // n dws@69 -> R+36 catalog keys (inventory red-line)
  clubNum: number; // dw@69+4n iClubNum
  emblemNum: number; // dw@73+4n iEmblemNum
  clubGrade: number; // dw@77+4n iClubGrade
  uniformNum: number; // dw@81+4n iUniformNum
  clubName: string; // 17B@85+4n ClubName
  mission: number[]; // 6 dws@102+4n Mission%d (R+928+4j)
  clubLogo: number; // dw@126+4n iClubLogo
  slotNum: number; // dw@130+4n iSlotNum
  slot920: number; // dw@134+4n (undecoded)
  slot924: number; // dw@138+4n (undecoded)
  slot992: number; // dw@142+4n (undecoded)
  slot996: number; // dw@146+4n (undecoded)
}

export function encode6017Op1(m: Member6017): Uint8Array {
  const n = m.catalog.length;
  const body = new Uint8Array(150 + 4 * n);
  const view = new DataView(body.buffer);
  view.setUint32(0, 1, true); // op = 1 (member record arm)
  view.setUint32(4, m.teamId >>> 0, true);
  for (let i = 0; i < 15 && i < m.gameId.length; i++) {
    body[8 + i] = m.gameId.charCodeAt(i) & 0xff;
  }
  view.setUint32(23, m.chief >>> 0, true);
  view.setUint32(27, m.readyFlag >>> 0, true);
  view.setUint16(31, m.slot708 & 0xffff, true);
  view.setUint16(33, m.slot710 & 0xffff, true);
  body[35] = m.sex & 0xff;
  body[36] = m.inPcRoom & 0xff;
  view.setUint32(37, m.level >>> 0, true);
  view.setUint32(41, m.slot976 >>> 0, true);
  view.setUint32(45, m.slot692 >>> 0, true);
  view.setUint32(49, m.position >>> 0, true);
  view.setUint32(53, m.characterType >>> 0, true);
  view.setUint32(57, m.face >>> 0, true);
  view.setUint32(61, m.height >>> 0, true);
  view.setUint32(65, n, true);
  for (let i = 0; i < n; i++) {
    view.setUint32(69 + 4 * i, m.catalog[i]! >>> 0, true);
  }
  view.setUint32(69 + 4 * n, m.clubNum >>> 0, true);
  view.setUint32(73 + 4 * n, m.emblemNum >>> 0, true);
  view.setUint32(77 + 4 * n, m.clubGrade >>> 0, true);
  view.setUint32(81 + 4 * n, m.uniformNum >>> 0, true);
  for (let i = 0; i < 17 && i < m.clubName.length; i++) {
    body[85 + 4 * n + i] = m.clubName.charCodeAt(i) & 0xff;
  }
  for (let j = 0; j < 6; j++) {
    view.setUint32(102 + 4 * n + 4 * j, (m.mission[j] ?? 0) >>> 0, true);
  }
  view.setUint32(126 + 4 * n, m.clubLogo >>> 0, true);
  view.setUint32(130 + 4 * n, m.slotNum >>> 0, true);
  view.setUint32(134 + 4 * n, m.slot920 >>> 0, true);
  view.setUint32(138 + 4 * n, m.slot924 >>> 0, true);
  view.setUint32(142 + 4 * n, m.slot992 >>> 0, true);
  view.setUint32(146 + 4 * n, m.slot996 >>> 0, true);
  return body;
}

/** 6017 op arm frames (room-roster.md): op 0/4 = 8B header-only arms
 * ([dw op@0][dw iTeamID@4], mark / mark-clear semantics, room.md L111
 * example); op 3 = 23B ([15B name@8] lookup arm). The mark machinery is
 * behavior-level — the server sends these as documented forms. */
export function encode6017Op0or4(op: 0 | 4, teamId: number): Uint8Array {
  const body = new Uint8Array(8);
  const view = new DataView(body.buffer);
  view.setUint32(0, op, true);
  view.setUint32(4, teamId >>> 0, true);
  return body;
}

export function encode6017Op3(gameId: string): Uint8Array {
  const body = new Uint8Array(23);
  new DataView(body.buffer).setUint32(0, 3, true);
  for (let i = 0; i < 15 && i < gameId.length; i++) {
    body[8 + i] = gameId.charCodeAt(i) & 0xff;
  }
  return body;
}

/** 6017 op-2 hit arm (43B): name lookup hit updates team/slot/chief
 * (room.md L107: 命中才再讀 16B，可改隊、槽和 chief). The server only
 * emits the hit form — it always knows the member. */
export interface Op2Update {
  teamId: number; // dw@4 -> R+16 (new team)
  gameId: string; // 15B@8 lookup key
  chief: number; // dw@23 -> R+736 (0/1/2)
  slot704: number; // dw@27 -> R+704 ready slot
  slot708: number; // w2@31 -> R+708
  slot710: number; // w2@33 -> R+710
  clubLogo: number; // dw@35 -> R+48
  slotNum: number; // dw@39 -> R+696
}

export function encode6017Op2(u: Op2Update): Uint8Array {
  const body = new Uint8Array(43);
  const view = new DataView(body.buffer);
  view.setUint32(0, 2, true);
  view.setUint32(4, u.teamId >>> 0, true);
  for (let i = 0; i < 15 && i < u.gameId.length; i++) {
    body[8 + i] = u.gameId.charCodeAt(i) & 0xff;
  }
  view.setUint32(23, u.chief >>> 0, true);
  view.setUint32(27, u.slot704 >>> 0, true);
  view.setUint16(31, u.slot708 & 0xffff, true);
  view.setUint16(33, u.slot710 & 0xffff, true);
  view.setUint32(35, u.clubLogo >>> 0, true);
  view.setUint32(39, u.slotNum >>> 0, true);
  return body;
}
