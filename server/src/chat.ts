/**
 * Chat flow bodies — 5001/5002 mechanical layouts (R63):
 *
 *   5001 C2S_CHAT (sub_5E8D70@L336846):
 *     dw src@0; [optional 15B block@4 when a3 ≠ null]; dw strlen;
 *     text (strlen+1 bytes, NUL-terminated)
 *   5002 S2C_CHAT (sub_70C350@L465653, parse L465731–465746):
 *     dw@0; byte@4; dw@5; 15B sender name@9; dw strlen@24;
 *     text@28 (strlen+1, NUL-terminated)
 *
 * The 5002 leading slots are VARIANT-KEYED (sub_46AF40@L153376: dw@0
 * dispatches 3|5 — both capture-verified; byte@4 = 1; dw@5 = v26 id);
 * the sender-name/text core is the R28/R54 twin arbitration
 * (15B name → dword len → var-len text).
 */

export interface ChatIn {
  opt: Uint8Array | null; // 15B optional block
  text: string;
}

export function parseChat5001(body: Uint8Array): ChatIn | null {
  if (body.length < 8) return null;
  const view = new DataView(body.buffer, body.byteOffset);
  let off = 4;
  let opt: Uint8Array | null = null;
  // form discrimination: with-block bodies carry the 15B block before
  // the strlen dword; the strlen must land within bounds either way.
  const withBlock = body.length >= 23 + 1 && body[off + 15] !== undefined;
  if (withBlock) {
    opt = body.subarray(off, off + 15);
    off += 15;
  }
  if (off + 4 > body.length) return null;
  const len = view.getUint32(off, true);
  off += 4;
  if (off + len + 1 > body.length) {
    // block form misfit: retry as no-block form
    if (opt) return parseChat5001NoBlock(body);
    return null;
  }
  let text = '';
  for (let i = 0; i < len; i++) text += String.fromCharCode(body[off + i]!);
  return { opt, text };
}

function parseChat5001NoBlock(body: Uint8Array): ChatIn | null {
  const view = new DataView(body.buffer, body.byteOffset);
  const len = view.getUint32(4, true);
  if (8 + len + 1 > body.length) return null;
  let text = '';
  for (let i = 0; i < len; i++) text += String.fromCharCode(body[8 + i]!);
  return { opt: null, text };
}

export function encodeChat5002(
  slot0: number,
  slot1: number,
  slot2: number,
  sender: string,
  text: string,
): Uint8Array {
  const textBytes: number[] = [];
  for (let i = 0; i < text.length; i++) textBytes.push(text.charCodeAt(i));
  textBytes.push(0); // NUL-terminated (strlen+1 convention)
  const body = new Uint8Array(4 + 1 + 4 + 15 + 4 + textBytes.length);
  const view = new DataView(body.buffer);
  view.setUint32(0, slot0 >>> 0, true);
  body[4] = slot1 & 0xff;
  view.setUint32(5, slot2 >>> 0, true);
  for (let i = 0; i < Math.min(sender.length, 14); i++) {
    body[9 + i] = sender.charCodeAt(i);
  }
  view.setUint32(24, text.length, true);
  body.set(textBytes, 28);
  return body;
}
