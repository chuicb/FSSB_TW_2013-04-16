/**
 * gameid rename flow (R105) — 8100/8102/8104 parse, 8101/8103/8105 encode.
 *
 * Wire shapes are the two-sided verified layouts (read sequences in
 * tools/audit + outbound-fills send sites; the UI block sub_7C2830
 * cross-consumes 8101 dw@2 as the id echoed by 8102/8104):
 *   8100  empty                                   (build @L544484)
 *   8101  kind0: [b 0]
 *         kind1: [b 1][b sub@1][dw id@2][cp15 name@6][dw A@21][dw B@25]  29B
 *   8102  [dw id@0][cp15 name@4]                  (build @L543683)
 *   8103  [dw result@0]  1 = ok, 0 = name taken,
 *         -1 = charset/length (T_MSG_CHAR_012 / T_MSG_CHAR_013)
 *   8104  [dw id@0][cp15 name@4]                  (build @L544469)
 *   8105  [b result@0]   1 = ok, 0 = fail (T_MSG_CHAR_020)
 *
 * Name rules come from the message texts (T_MSG_RENAME_005/011:
 * "2個中文字、或4個英文字母及數字", charset 英文/數字/中文; the field is
 * the 15B name slot). A/B in 8101 kind1 are opaque dwords — their
 * semantics are not established (game-semantics red line), so the
 * encoder carries them through and the server defaults them to 0.
 */
import type { Database } from 'bun:sqlite';

/** Fixed 15B name slot (cp15 family: memcpy 0xF verbatim). */
export const NAME_SLOT = 15;

export type Parsed8102 = { id: number; name: Uint8Array };

/** 8102/8104 body: [dw id][cp15 name] — strict 19B (send sites @L543683/544469). */
export function parseNameRequest(body: Uint8Array): Parsed8102 | null {
  if (body.length !== 4 + NAME_SLOT) return null;
  const id = new DataView(body.buffer, body.byteOffset).getUint32(0, true);
  return { id, name: body.slice(4, 4 + NAME_SLOT) };
}

/** 8101 kind0: the single byte 0 (query with no gameid row). */
export function encodeGameidNone(): Uint8Array {
  return new Uint8Array([0]);
}

/**
 * 8101 kind1 (sub_6AE790 read order): [b 1][b sub][dw id][cp15 name][dw A][dw B].
 */
export function encodeGameidInfo(
  sub: number,
  id: number,
  name: Uint8Array,
  a = 0,
  b = 0,
): Uint8Array {
  const out = new Uint8Array(2 + 4 + NAME_SLOT + 8);
  const dv = new DataView(out.buffer);
  out[0] = 1;
  out[1] = sub & 0xff;
  dv.setUint32(2, id, true);
  out.set(name.subarray(0, NAME_SLOT), 6);
  dv.setUint32(21, a, true);
  dv.setUint32(25, b, true);
  return out;
}

/** 8103 (sub_6AED50): [dw result] — result may be -1 (0xFFFFFFFF). */
export function encodeRenameResult(result: number): Uint8Array {
  const out = new Uint8Array(4);
  new DataView(out.buffer).setUint32(0, result >>> 0, true);
  return out;
}

/** 8105 (sub_6AF160): [b result]. */
export function encodeChangeResult(result: number): Uint8Array {
  return new Uint8Array([result & 0xff]);
}

/** Trim trailing NULs from a name slot. */
export function nameBytes(name: Uint8Array): Uint8Array {
  let end = name.length;
  while (end > 0 && name[end - 1] === 0) end--;
  return name.subarray(0, end);
}

/**
 * Wire bytes are stored as TEXT with one char per byte (code point 0–255):
 * the cp15 slot is an opaque byte field (Big5 for the TW client), and this
 * mapping round-trips it losslessly. ASCII names are identity.
 */
export function bytesToDb(bytes: Uint8Array): string {
  return String.fromCharCode(...nameBytes(bytes));
}

export function dbToBytes(text: string): Uint8Array {
  return new Uint8Array([...text].map((c) => c.charCodeAt(0) & 0xff));
}

export type ValidationResult = 'ok' | 'charset' | 'length';

/**
 * Name rules (T_MSG_RENAME_005/011 + T_MSG_CHAR_013 texts): every char is
 * an ASCII letter/digit or one Big5 2-byte char (中文); length is at least
 * 2 CJK chars or 4 letters/digits; the 15B slot bounds the size. Returns
 * 'charset' for bad chars/encoding, 'length' for empty/short/oversize.
 */
export function validateGameid(raw: Uint8Array): ValidationResult {
  const name = nameBytes(raw);
  if (name.length === 0 || name.length > NAME_SLOT) return 'length';
  let cjk = 0;
  let alnum = 0;
  for (let i = 0; i < name.length; ) {
    const c = name[i] as number;
    if ((c >= 0x30 && c <= 0x39) || (c >= 0x41 && c <= 0x5a) || (c >= 0x61 && c <= 0x7a)) {
      alnum++;
      i++;
      continue;
    }
    const trail = i + 1 < name.length ? name[i + 1] : undefined;
    if (
      c >= 0x81 &&
      c <= 0xfe &&
      trail !== undefined &&
      trail !== 0x7f &&
      trail >= 0x40 &&
      trail <= 0xfe
    ) {
      cjk++;
      i += 2;
      continue;
    }
    return 'charset';
  }
  if (cjk >= 2 || alnum >= 4) return 'ok';
  return 'length';
}

/**
 * Apply a rename to the users row (game_id is UNIQUE in the schema, so a
 * taken name surfaces as a constraint violation → 0). Result maps to the
 * per-flow code: 1 ok / 0 duplicate / -1 invalid (8103 semantics).
 */
export function renameGameid(db: Database, id: number, raw: Uint8Array): number {
  const check = validateGameid(raw);
  if (check !== 'ok') return -1;
  const name = nameBytes(raw);
  try {
    const res = db
      .query('UPDATE users SET game_id = ?1 WHERE id = ?2')
      .run(bytesToDb(name), id);
    return res.changes > 0 ? 1 : 0;
  } catch {
    return 0; // UNIQUE(game_id) violation: name taken (T_MSG_CHAR_012)
  }
}
