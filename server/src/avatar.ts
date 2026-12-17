/**
 * Avatar create/delete flow — 8036/8037/8038/8039 (R67, §8.12):
 *
 *   8036 C2S_CREATE_AVATAR_REQ: five send-length variants (4/20/24/34/73B
 *     — opcodes.md send-length set); body fields are game-semantic
 *     parameter blocks (red line) — kept opaque.
 *   8037 S2C_CREATE_AVATAR_RES (sub_665170@L393705): [dw ErrorCode@0]
 *     first (1004-style); error switch family −1/−2/−3/−4/−5/−6/−7/
 *     −10/−11/−22/−110; success payload (avatar data loops) is red-line.
 *   8038 C2S_FS_AVATAR_DELETE_REQ: 15B send.
 *   8039 S2C_FS_AVATAR_DELETE_RES: [dw ErrorCode][dw][dw] (4×3 trace).
 */

export const AVATAR_REQ_LENGTHS = [4, 20, 24, 34, 73] as const;

export function parseAvatarReq8036(body: Uint8Array): Uint8Array | null {
  // accept the five verified variant lengths (opaque payload)
  if (!(AVATAR_REQ_LENGTHS as readonly number[]).includes(body.length)) {
    return null;
  }
  return body.slice();
}

export function encodeAvatarRes8037(errorCode: number): Uint8Array {
  // error-path minimal: ErrorCode first dword; success payload red-lined
  const body = new Uint8Array(4);
  new DataView(body.buffer).setUint32(0, errorCode >>> 0, true);
  return body;
}

export function encodeAvatarDelRes8039(errorCode: number): Uint8Array {
  const body = new Uint8Array(12);
  const view = new DataView(body.buffer);
  view.setUint32(0, errorCode >>> 0, true);
  return body;
}

/** Per-user opaque avatar store (creation data kept verbatim). */
export class AvatarStore {
  private store = new Map<string, Uint8Array>();

  put(userId: number, data: Uint8Array): void {
    this.store.set(String(userId), data);
  }

  delete(userId: number): boolean {
    return this.store.delete(String(userId));
  }

  get(userId: number): Uint8Array | undefined {
    return this.store.get(String(userId));
  }
}
