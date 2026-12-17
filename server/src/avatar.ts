/**
 * Avatar create/delete flow — 8036/8037/8038/8039 (R67, §8.12):
 *
 *   8036 C2S_CREATE_AVATAR_REQ: five send-length variants (4/20/24/34/73B
 *     — opcodes.md send-length set); body fields are game-semantic
 *     parameter blocks (red line) — kept opaque.
 *   8037 S2C_CREATE_AVATAR_RES (sub_665170@L393705): [dw subtype@0]
 *     — case 2 = create result [dw kind=2][dw result@4] (result 1 =
 *     success UI button_character_top_create, −N = error family
 *     −1/−2/−3/−4/−5/−6/−7/−10/−11/−22/−110); case 1 = item list
 *     [dw][dw][dw][dw][dw count][count × dw item IDs]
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

export function encodeAvatarRes8037(result: number): Uint8Array {
  // case-2 create-result form (§8.13): [dw kind=2][dw result]
  // — result 1 = success, −N = error family (−1/−2/−3/−4/−5/−6/−7/
  // −10/−11/−22/−110). Case-1 item-list form (4 dw + count + item IDs)
  // serves other sub-flows; create replies use case 2.
  const body = new Uint8Array(8);
  const view = new DataView(body.buffer);
  view.setUint32(0, 2, true);
  view.setUint32(4, result >>> 0, true);
  return body;
}

export function encodeAvatarDelRes8039(errorCode: number): Uint8Array {
  const body = new Uint8Array(12);
  const view = new DataView(body.buffer);
  view.setUint32(0, errorCode >>> 0, true);
  return body;
}

/** 8037 case-1 item-list form: [dw×4][dw count][count × dw item-ID]
 * — the receiver loop (L393857) feeds customize\item\i%4d.xml lookups.
 * Leading dws are behavior-level slots (semantics open). */
export function encodeAvatarItemList8037Case1(
  slots: [number, number, number, number],
  itemIds: number[],
): Uint8Array {
  const body = new Uint8Array(5 * 4 + itemIds.length * 4);
  const view = new DataView(body.buffer);
  view.setUint32(0, slots[0] >>> 0, true);
  view.setUint32(4, slots[1] >>> 0, true);
  view.setUint32(8, slots[2] >>> 0, true);
  view.setUint32(12, slots[3] >>> 0, true);
  view.setUint32(16, itemIds.length, true);
  for (let i = 0; i < itemIds.length; i++) {
    view.setUint32(20 + i * 4, itemIds[i]! >>> 0, true);
  }
  return body;
}

/** 8054 special-avatar form (§8.15, sub_668D90): [dw@0][dw@4]
 * [12 × dw@8..55] = 56B — the 12 values feed an 8-byte-strided
 * value/percent array (percent fixed 100 client-side). */
export function encodeSpecial8054(slot0: number, slot1: number, values: number[]): Uint8Array {
  if (values.length !== 12) throw new Error('8054: need exactly 12 values');
  const body = new Uint8Array(56);
  const view = new DataView(body.buffer);
  view.setUint32(0, slot0 >>> 0, true);
  view.setUint32(4, slot1 >>> 0, true);
  for (let i = 0; i < 12; i++) view.setUint32(8 + i * 4, values[i]! >>> 0, true);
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
