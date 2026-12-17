/**
 * 1003 (C2S_REQ_USERCERT) auth-body parser — both assembly shapes,
 * verbatim from the outbound-fills census:
 *
 *   205B shape (8 sites, e.g. line 343255):
 *     dw4@66; cp15@70 szUserID; cp33@85 szUKey; cp33@118; cp37@151; cp17@188
 *   135B shape (line 407616):
 *     cp41@0 GAMEKEY block; dw4@41; cp21@45; cp15@66 szUserID;
 *     cp37@81 szUKey(37); cp17@118
 *
 * The field order szUserID→szUKey is the R54 arbitration (SUserIDInfo,
 * NexusCommon.h:134; PacketDef.h:172 refuted). Unnamed trailing slots
 * stay raw (evidence-backed sizes only).
 */
export interface AuthData {
  shape: '205B' | '135B';
  userId: string; // NUL-trimmed
  uKey: string; // NUL-trimmed
  slot: number; // dw4 slot (first dword field)
  gamekeyBlock: Uint8Array | null; // 41B preamble (135B shape only)
  raw: Uint8Array;
}

function cstr(buf: Uint8Array): string {
  let s = '';
  for (let i = 0; i < buf.length; i++) {
    const c = buf[i]!;
    if (c === 0) break;
    s += String.fromCharCode(c);
  }
  return s;
}

function slice(body: Uint8Array, off: number, len: number): Uint8Array {
  return body.subarray(off, off + len);
}

export function parseAuthBody(body: Uint8Array): AuthData | null {
  if (body.length >= 205) {
    return {
      shape: '205B',
      slot: new DataView(body.buffer, body.byteOffset + 66, 4).getUint32(0, true),
      userId: cstr(slice(body, 70, 15)),
      uKey: cstr(slice(body, 85, 33)),
      gamekeyBlock: null,
      raw: body.subarray(0, 205),
    };
  }
  if (body.length >= 135) {
    return {
      shape: '135B',
      gamekeyBlock: slice(body, 0, 41).slice(),
      slot: new DataView(body.buffer, body.byteOffset + 41, 4).getUint32(0, true),
      userId: cstr(slice(body, 66, 15)),
      uKey: cstr(slice(body, 81, 37)),
      raw: body.subarray(0, 135),
    };
  }
  return null;
}
