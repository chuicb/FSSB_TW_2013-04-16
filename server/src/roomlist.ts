/**
 * 3002 (S2C_ROOM_INFO) list framing — the full sub_709E00 assignment map
 * (packet-layout-audit.md §8.6):
 *
 *   [branch preamble: 2–4 dwords, conditional]  ← zeroed here (kept length)
 *   [header object chain 91B]:
 *     dw4@0; cp33 name@4; cp17@37; dw4@54; dw4 COUNT@58; dw4@62; dw4@66;
 *     dw4@70; byte1@74; dw4@78; dw4@82; dw4@86; w2@90; w2@92
 *   [N × entry 1,046B]: dw4; w2; dw4; cp172×4; dw4; cp172×2
 *
 * Count field = L464881 (`v109[15] = *(_DWORD *)Src` → for-cond).
 * The preamble width is branch-dependent in the client (2–4 dwords); the
 * encoder emits the maximal 4-dword form zeroed (the client's first three
 * reads v110/v111/v112 are unconditional; the 4th is the either-branch
 * state dword — exactly one is consumed).
 */
export const PREAMBLE_DWORDS = 4;
export const HEADER_CHAIN_LEN = 91;
export const ENTRY_LEN = 1046;
export const COUNT_OFFSET = 58; // within the header chain

export interface RoomEntry {
  /** 172B blocks × 4 + tail dw + 172B × 2 (raw slots — game semantics red-line). */
  blocks: Uint8Array[]; // exactly 6 blocks of 172B
  a: number; // dw4 first
  b: number; // w2
  c: number; // dw4
  d: number; // dw4 before tail blocks
}

export function encodeRoomList(name: string, entries: RoomEntry[]): Uint8Array {
  const total =
    PREAMBLE_DWORDS * 4 + HEADER_CHAIN_LEN + entries.length * ENTRY_LEN;
  const body = new Uint8Array(total);
  const view = new DataView(body.buffer);
  const headerOff = PREAMBLE_DWORDS * 4;
  // name: NUL-padded 33B at chain@4
  for (let i = 0; i < Math.min(name.length, 32); i++) {
    body[headerOff + 4 + i] = name.charCodeAt(i);
  }
  view.setUint32(headerOff + COUNT_OFFSET, entries.length, true);
  let off = headerOff + HEADER_CHAIN_LEN;
  for (const e of entries) {
    if (e.blocks.length !== 6 || e.blocks.some((b) => b.length !== 172)) {
      throw new Error('room entry: need 6 × 172B blocks');
    }
    view.setUint32(off, e.a >>> 0, true);
    view.setUint16(off + 4, e.b & 0xffff, true);
    view.setUint32(off + 6, e.c >>> 0, true);
    let p = off + 10;
    for (let i = 0; i < 4; i++) {
      body.set(e.blocks[i]!, p);
      p += 172;
    }
    view.setUint32(p, e.d >>> 0, true);
    p += 4;
    for (let i = 4; i < 6; i++) {
      body.set(e.blocks[i]!, p);
      p += 172;
    }
    off += ENTRY_LEN;
  }
  return body;
}
