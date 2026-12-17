/**
 * Room-invite flow — 4003 request / 3012 relay (R65):
 *
 *   4003 C2S_INVITE_USER (assembly sub_825E40@L586902, site L588377):
 *     [dw kind@0 (0/1/2, −1 = sentinel abort)][15B target name@4]
 *     = 19B (v406[19] → v407 buffer gap = body size).
 *   3012 S2C_INVITE_USER (receiver sub_70CD10, §8.10 forms):
 *     form 2 (kind 0/2) = [dw kind@0][15B sender@4][dw roomID@19] = 23B
 *     form 1 (kind 1)   = [dw][cp33@4][dw@37][cp2@41][5×(w2+cp2)@43]
 *                         = 63B (rich variant — fields generically packed)
 *
 * Semantic alignment (packet-semantics 3012: strSenderID, uRoomID, ...)
 * matches form 2's 15B+dw tail; the rich form's slots stay generic.
 */

export interface Invite4003 {
  kind: number; // 0/1/2; −1 = sentinel (no send)
  target: string; // 15B NUL-trimmed
}

export function parseInvite4003(body: Uint8Array): Invite4003 | null {
  if (body.length < 19) return null;
  const view = new DataView(body.buffer, body.byteOffset);
  const kind = view.getInt32(0, true);
  if (kind === -1) return null; // sentinel: no invite
  let target = '';
  for (let i = 4; i < 19; i++) {
    const c = body[i]!;
    if (c === 0) break;
    target += String.fromCharCode(c);
  }
  return { kind, target };
}

/** 3012 form 2 (kind 0/2): sender + roomID — the verified minimal invite. */
export function encodeInvite3012Form2(
  kind: number,
  sender: string,
  roomID: number,
): Uint8Array {
  const body = new Uint8Array(23);
  const view = new DataView(body.buffer);
  view.setUint32(0, kind >>> 0, true);
  for (let i = 0; i < Math.min(sender.length, 14); i++) {
    body[4 + i] = sender.charCodeAt(i);
  }
  view.setUint32(19, roomID >>> 0, true);
  return body;
}
