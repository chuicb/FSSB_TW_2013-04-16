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

/** 8036 five-form map (R99, verbatim assembly sites L393505-393712 +
 * creation-normal.md slot names). Key = dw@0 (0/1/2/3/5); every form
 * carries state = this+252 byte at dw@4 (except the 4B key-3 form):
 *   key 0 (24B): [dw 0][dw state][4 args]            sub_664590
 *   key 1 (34B): [dw 1][dw state][dw a2][dw a4][dw a3][dw a5][dw a6]
 *                [dw a7][w2 slot]                    sub_664DC0
 *   key 2 (73B): [dw 2][dw state][15B name][dw position@23]
 *                [dw charactertype@27][dw skincolor@31][dw height@35]
 *                [dw@39][dw style@43][dw@47][dw@51][dw@55][dw mode@59]
 *                [dw item@63][dw@67][w2 type6@71]    sub_664730 (create)
 *   key 3 (4B):  [dw 3]                              sub_664CC0 (name check)
 *   key 5 (20B): [dw 5][dw state][3 args]            sub_664FE0 (guard type6==6)
 * Slot names: +208 position (center/forward/guard 0/1/2), +212
 * charactertype (1-3 male 1-3, 4-5 female 1-2), +216 skincolor, +220
 * height, +240 style, +248 page -> mode key (5/6->1, 4->2, else 0),
 * +252 state byte, +284 type6 (w2). +236/+244/+452/+456/+460 undecoded
 * (+452 = item-id column per creation-forms.md). */
export interface AvatarForm8036 {
  key: number; // dw@0 (0/1/2/3/5)
  state: number; // dw@4 = this+252 byte (not present on key 3)
  name: string; // 15B@8 (key 2 only) — charid textinput
  position: number; // dw@23 (key 2) — 0 center / 1 forward / 2 guard
  charactertype: number; // dw@27 (key 2) — 1-5
  skincolor: number; // dw@31 (key 2)
  height: number; // dw@35 (key 2)
  style: number; // dw@43 (key 2) — +240 風格
  mode: number; // dw@59 (key 2) — map(+248): 5/6->1, 4->2, else 0
  raw: Uint8Array;
}

export function parseAvatarForm8036(body: Uint8Array): AvatarForm8036 | null {
  if (!(AVATAR_REQ_LENGTHS as readonly number[]).includes(body.length)) {
    return null;
  }
  const view = new DataView(body.buffer, body.byteOffset, body.byteLength);
  const key = view.getUint32(0, true);
  // key <-> length consistency (the five forms are distinct shapes)
  const want: Record<number, number> = { 0: 24, 1: 34, 2: 73, 3: 4, 5: 20 };
  if (want[key] !== body.length) return null;
  const form: AvatarForm8036 = {
    key,
    state: body.length >= 8 ? view.getUint32(4, true) : 0,
    name: '',
    position: 0,
    charactertype: 0,
    skincolor: 0,
    height: 0,
    style: 0,
    mode: 0,
    raw: body.slice(),
  };
  if (key === 2 && body.length === 73) {
    for (let i = 0; i < 15 && body[8 + i]; i++) {
      form.name += String.fromCharCode(body[8 + i]!);
    }
    form.position = view.getUint32(23, true);
    form.charactertype = view.getUint32(27, true);
    form.skincolor = view.getUint32(31, true);
    form.height = view.getUint32(35, true);
    form.style = view.getUint32(43, true);
    form.mode = view.getUint32(59, true);
  }
  return form;
}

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

/** 8044-Special1 form (§8.16, sub_66A070, *a2==0 guard):
 * [dw guard@0][13 dw params@4..55][12 × dw values@56..103] = 104B. */
export function encodeSpecial8044(
  params: number[],
  values: number[],
): Uint8Array {
  if (params.length !== 13) throw new Error('8044: need exactly 13 params');
  if (values.length !== 12) throw new Error('8044: need exactly 12 values');
  const body = new Uint8Array(104);
  const view = new DataView(body.buffer);
  view.setUint32(0, 0, true); // subtype guard
  for (let i = 0; i < 13; i++) view.setUint32(4 + i * 4, params[i]! >>> 0, true);
  for (let i = 0; i < 12; i++) view.setUint32(56 + i * 4, values[i]! >>> 0, true);
  return body;
}

/** 8044-Special2 variant family (§8.17, sub_6746A0) — first dw dispatches:
 * v136 in {0,4}: empty; v136==1: [3 dw][dw n][n × dw]; v136==2: [dw v131]
 * plus (v131==11) 2 dw. The 13-dw + conditional 12-dw tail belongs to a
 * deeper branch and depends on receiver-object state. Variants are NOT
 * interchangeable frames. */
export function encodeSpecial8044v2(
  variant: 0 | 1 | 2,
  branch1?: { mid3: number[]; loopValues: number[] },
  branch2?: { v131: number; pair2: [number, number] },
): Uint8Array {
  if (variant === 0) {
    const body = new Uint8Array(4);
    new DataView(body.buffer).setUint32(0, 0, true);
    return body;
  }
  if (variant === 1) {
    if (!branch1) throw new Error('8044v2: variant 1 needs branch1');
    const { mid3, loopValues } = branch1;
    if (mid3.length !== 3) throw new Error('8044v2: variant 1 needs 3 dw');
    const body = new Uint8Array(4 + 12 + 4 + loopValues.length * 4);
    const view = new DataView(body.buffer);
    view.setUint32(0, 1, true);
    for (let i = 0; i < 3; i++) view.setUint32(4 + i * 4, mid3[i]! >>> 0, true);
    view.setUint32(16, loopValues.length, true);
    for (let i = 0; i < loopValues.length; i++)
      view.setUint32(20 + i * 4, loopValues[i]! >>> 0, true);
    return body;
  }
  if (!branch2) throw new Error('8044v2: variant 2 needs branch2');
  const body = new Uint8Array(4 + 4 + 8);
  const view = new DataView(body.buffer);
  view.setUint32(0, 2, true);
  view.setUint32(4, branch2.v131 >>> 0, true);
  if (branch2.v131 === 11) {
    view.setUint32(8, branch2.pair2[0] >>> 0, true);
    view.setUint32(12, branch2.pair2[1] >>> 0, true);
    return body.subarray(0, 16);
  }
  return body.subarray(0, 8);
}

export interface Entry8052 {
  a: number; // dw
  block: Uint8Array; // 23B
  b: number; // dw
  c: number; // dw
  d: number; // dw
  words: number[]; // exactly 7 × u16
  flag: number; // byte
}

/** 8052 form (§8.16, sub_668E70): [w2@0][dw count@2][count × 54B entry]. */
export function encodeSpecial8052(entries: Entry8052[]): Uint8Array {
  const body = new Uint8Array(2 + 4 + entries.length * 54);
  const view = new DataView(body.buffer);
  view.setUint16(0, 0, true);
  view.setUint32(2, entries.length, true);
  let off = 6;
  for (const e of entries) {
    if (e.block.length !== 23) throw new Error('8052: block must be 23B');
    if (e.words.length !== 7) throw new Error('8052: need exactly 7 words');
    view.setUint32(off, e.a >>> 0, true);
    body.set(e.block, off + 4);
    view.setUint32(off + 27, e.b >>> 0, true);
    view.setUint32(off + 31, e.c >>> 0, true);
    view.setUint32(off + 35, e.d >>> 0, true);
    for (let i = 0; i < 7; i++) view.setUint16(off + 39 + i * 2, e.words[i]! & 0xffff, true);
    body[off + 53] = e.flag & 0xff;
    off += 54;
  }
  return body;
}

// --- 8043 assembly family (§8.22) — three frame shapes ----------------

export interface Parsed8043 {
  key: number; // dispatch: 0 = A, 1 = B, other = C
  block23: Uint8Array; // shared identity/state block (this+332)
  variant:
    | { kind: 'A'; d27: number; d31: number } // 35B (d31 = -1 sentinel)
    | { kind: 'B'; params: number[] } // 47B (5 dw params)
    | {
        kind: 'C';
        name: string; // 15B
        d42: number; // 6 dw @42..61
        d46: number;
        d50: number;
        d54: number;
        d58: number;
        d62: number;
        mode: number; // dw@66 = 2/4/1 dispatch
        d70: number; // -1 sentinel or state value
        d74: number;
        d78: number;
      };
}

export function parse8043(body: Uint8Array): Parsed8043 | null {
  const view = new DataView(body.buffer, body.byteOffset);
  if (body.length < 35) return null;
  const key = view.getUint32(0, true);
  if (key === 0 && body.length >= 35) {
    return {
      key,
      block23: body.slice(4, 27),
      variant: { kind: 'A', d27: view.getUint32(27, true), d31: view.getUint32(31, true) },
    };
  }
  if (key === 1 && body.length >= 47) {
    const params: number[] = [];
    for (let i = 0; i < 5; i++) params.push(view.getUint32(27 + i * 4, true));
    return { key, block23: body.slice(4, 27), variant: { kind: 'B', params } };
  }
  if (body.length >= 82) {
    let name = '';
    for (let i = 0; i < 15 && body[4 + i]; i++) name += String.fromCharCode(body[4 + i]!);
    return {
      key,
      block23: body.slice(19, 42),
      variant: {
        kind: 'C',
        name,
        d42: view.getUint32(42, true),
        d46: view.getUint32(46, true),
        d50: view.getUint32(50, true),
        d54: view.getUint32(54, true),
        d58: view.getUint32(58, true),
        d62: view.getUint32(62, true),
        mode: view.getUint32(66, true),
        d70: view.getUint32(70, true),
        d74: view.getUint32(74, true),
        d78: view.getUint32(78, true),
      },
    };
  }
  return null;
}

/** 8043 variant A (§8.22): [dw 0][23B][dw@27][dw@31] = 35B. */
export function encode8043A(block23: Uint8Array, d27: number, d31 = -1): Uint8Array {
  if (block23.length !== 23) throw new Error('8043A: block must be 23B');
  const body = new Uint8Array(35);
  const view = new DataView(body.buffer);
  view.setUint32(0, 0, true);
  body.set(block23, 4);
  view.setUint32(27, d27 >>> 0, true);
  view.setUint32(31, d31 >>> 0, true);
  return body;
}

/** 8043 variant B: [dw 1][23B][5 × dw params] = 47B. */
export function encode8043B(block23: Uint8Array, params: number[]): Uint8Array {
  if (block23.length !== 23) throw new Error('8043B: block must be 23B');
  if (params.length !== 5) throw new Error('8043B: need 5 params');
  const body = new Uint8Array(47);
  const view = new DataView(body.buffer);
  view.setUint32(0, 1, true);
  body.set(block23, 4);
  for (let i = 0; i < 5; i++) view.setUint32(27 + i * 4, params[i]! >>> 0, true);
  return body;
}

/** 8043 variant C: [dw key][15B name][23B][6dw@42..61][dw mode@66]
 * [dw@70][dw@74][dw@78] = 82B. */
export function encode8043C(
  key: number,
  name: string,
  block23: Uint8Array,
  mid6: number[],
  mode: number,
  d70: number,
  d74: number,
  d78: number,
): Uint8Array {
  if (block23.length !== 23) throw new Error('8043C: block must be 23B');
  if (mid6.length !== 6) throw new Error('8043C: need 6 mid dw');
  const body = new Uint8Array(82);
  const view = new DataView(body.buffer);
  view.setUint32(0, key >>> 0, true);
  for (let i = 0; i < 15 && i < name.length; i++) body[4 + i] = name.charCodeAt(i) & 0xff;
  body.set(block23, 19);
  for (let i = 0; i < 6; i++) view.setUint32(42 + i * 4, mid6[i]! >>> 0, true);
  view.setUint32(66, mode >>> 0, true);
  view.setUint32(70, d70 >>> 0, true);
  view.setUint32(74, d74 >>> 0, true);
  view.setUint32(78, d78 >>> 0, true);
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

/** Per-user 8043 state store (§8.22) — last block per variant key. */
export class State8043Store {
  private store = new Map<string, Parsed8043>();

  put(userId: number, parsed: Parsed8043): void {
    this.store.set(`${userId}:${parsed.key}`, parsed);
  }

  get(userId: number, key: number): Parsed8043 | undefined {
    return this.store.get(`${userId}:${key}`);
  }

  keysOf(userId: number): number[] {
    const prefix = `${userId}:`;
    const out: number[] = [];
    for (const k of this.store.keys()) {
      if (k.startsWith(prefix)) out.push(Number(k.slice(prefix.length)));
    }
    return out;
  }
}
