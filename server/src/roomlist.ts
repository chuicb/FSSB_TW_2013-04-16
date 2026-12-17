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

/** Real-data header fills (§8.6 offsets) — the no-zero-fill directive:
 * names/points come from the actual DB users where available. */
export interface RoomHeaderStats {
  topNames: [string, string, string]; // 15B names @38/53/68
  topPoints: [number, number, number]; // dw stats @22/26/30
  players: number; // w2 @88 (real count)
  watchers: number; // w2 @96 (0 = none, truthful)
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
    // TRUE chain offsets (sub_709E00 Src advances verbatim, §8.6
    // corrected): dw@54/62/66 are the three stat slots around COUNT@58.
    view.setUint32(headerOff + 54, stats.topPoints[0] >>> 0, true);
    view.setUint32(headerOff + 62, stats.topPoints[1] >>> 0, true);
    view.setUint32(headerOff + 66, stats.topPoints[2] >>> 0, true);
    // Second name block = cp17@37 (17B); the third name has no slot in
    // the 91B chain — topNames[2] is API-only, never written.
    for (let k = 0; k < 17 && k < stats.topNames[1].length; k++) {
      body[headerOff + 37 + k] = stats.topNames[1].charCodeAt(k) & 0xff;
    }
    // User word pair = v109[18] lo/hi at w2@87 + w2@89 (the old 8B
    // user-entry claim was wrong — it is a 4B word pair).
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

/** 6084/6087 boolean signal frames: [dw bool@0] = 4B (verified: the
 * receiver sets a single UI flag from *a2 != 0). */
export function encodeBoolSignal(on: boolean): Uint8Array {
  const body = new Uint8Array(4);
  new DataView(body.buffer).setUint32(0, on ? 1 : 0, true);
  return body;
}

/** 6090 zero-wire UI refresh: the receiver reads nothing from the body
 * (§8.20 — same class as 3014). Empty body is the faithful frame. */
export function encodeUiRefresh6090(): Uint8Array {
  return new Uint8Array(0);
}

/** 6122 name frame: [15B name@0] (cp15 → this+1703). */
export function encodeName6122(name: string): Uint8Array {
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
