/**
 * Login packet 3005 (client -> server).
 *
 * Two variants, both hand-assembled by the client (not composer-driven) and
 * sent via sub_C6E600(3005, len, buf):
 *
 *   variant 0 ("short")  sub_7121C0   74 bytes
 *   variant 1 ("full")   sub_7125E0   74 bytes
 *
 * ★ Both are 74 bytes.  The variant-0 decompilation looks like 66 because
 *   Hex-Rays lost the tail; the machine code writes 74:
 *
 *       0  4   variant tag (0 or 1)
 *       4  4   variant 0: STACK TRASH (uninitialised).  The reference build
 *              emits 0x1007DFD0.  Never rely on this dword.
 *              variant 1: a7
 *       8 33   account, NUL padded (0x21)
 *      41 17   password, NUL padded (0x11)
 *      58  4   a3
 *      62  4   a4
 *      66  4   variant 0: 0x0000 then...   variant 1: a5
 *      70  4   variant 0: 0xFF x4          variant 1: a6
 *
 * Verified byte for byte against sub_7121C0 / sub_7125E0 under unicorn
 * (server/tests/test_login_flow.py).
 *
 * Every field is fixed width, nothing is length-prefixed; short strings are
 * NUL padded.  The client encodes strings as Big5, so decoding has to as well.
 */

export const ID = 3005;
export const ACCOUNT_LEN = 0x21;   // 33
export const PASSWORD_LEN = 0x11;  // 17
export const SIZE = 74;

/**
 * Lengths `parse` accepts.  74 is what this client sends; 66/67 are tolerated
 * because an older build was reported to.  They are NOT producible by the
 * builder, and a variant-1 payload must be 74 (see `parse`).
 */
export const ACCEPTED_LENGTHS: readonly number[] = [66, 67, 74];

export interface LoginFields {
  readonly variant: 0 | 1;
  readonly account: string;
  readonly password: string;
  readonly a3: number;
  readonly a4: number;
  readonly a5: number;
  readonly a6: number;
  readonly a7: number;
}

export function loginFields(over: Partial<LoginFields> = {}): LoginFields {
  return {
    variant: 0, account: '', password: '',
    a3: 0, a4: 0, a5: 0, a6: 0, a7: 0,
    ...over,
  };
}

const BIG5 = new TextDecoder('big5', { fatal: false });

/**
 * Fixed-size NUL-padded field, Big5 encoded.
 *
 * Truncation keeps one byte for the terminator, matching the Python model.
 * The client itself reads up to the first NUL, so a full-width field with no
 * terminator would still work - but emitting one keeps the two models equal
 * and costs nothing.
 */
function field(s: string, size: number): Uint8Array {
  const out = new Uint8Array(size);
  const enc = new TextEncoder();          // ASCII fast path
  let bytes: Uint8Array;
  if (/^[\x00-\x7f]*$/.test(s)) {
    bytes = enc.encode(s);
  } else {
    bytes = big5Encode(s);
  }
  if (bytes.length >= size) bytes = bytes.subarray(0, size - 1);
  out.set(bytes, 0);
  return out;
}

/**
 * Big5 encoding.
 *
 * TextEncoder does not do Big5, and pulling in a conversion table for a
 * password field is not worth it: non-ASCII credentials are unverified.  We
 * encode the printable ASCII subset the client's own field format allows and
 * replace everything else, then say so loudly in the caller's log.  This is a
 * deliberate limitation, not an oversight - see README "Not ported".
 */
function big5Encode(s: string): Uint8Array {
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 0x20 || c > 0x7e) {
      throw new LoginEncodeError(
        `byte ${i} of the field is U+${c.toString(16).toUpperCase().padStart(4, '0')}, `
        + 'outside the ASCII subset this port encodes. Big5 encoding of '
        + 'account/password is not implemented.',
      );
    }
  }
  return new TextEncoder().encode(s);
}

export class LoginEncodeError extends Error {
  override readonly name = 'LoginEncodeError';
}

/**
 * Encode a Login into the payload of packet 3005.  Always SIZE bytes.
 *
 * Variant 0 leaves bytes 4..7 uninitialised in the client, so it is written as
 * zero here.  The server must ignore that dword in either variant - a
 * reference build happens to leave 0x1007DFD0 there, and code that reads it
 * will work locally and fail against a real client.
 */
export function build(f: LoginFields): Uint8Array {
  const buf = new Uint8Array(SIZE);
  writeU32(buf, 0, f.variant);
  if (f.variant === 0) {
    // bytes 4..7 stay zero (the scrub in the Python model)
    buf.set(field(f.account, ACCOUNT_LEN), 8);
    buf.set(field(f.password, PASSWORD_LEN), 41);
    writeU32(buf, 58, f.a3);
    writeU32(buf, 62, f.a4);
    // tail: two sentinel dwords, both -1
    writeU32(buf, 66, 0xffffffff);
    writeU32(buf, 70, 0xffffffff);
    return buf;
  }
  if (f.variant === 1) {
    writeU32(buf, 4, f.a7);
    buf.set(field(f.account, ACCOUNT_LEN), 8);
    buf.set(field(f.password, PASSWORD_LEN), 41);
    writeU32(buf, 58, f.a3);
    writeU32(buf, 62, f.a4);
    writeU32(buf, 66, f.a5);
    writeU32(buf, 70, f.a6);
    return buf;
  }
  throw new LoginEncodeError(`unknown login variant ${String(f.variant)}`);
}

/** Decode a 3005 payload, or null when it is not a shape we accept. */
export function parse(payload: Uint8Array): LoginFields | null {
  if (!ACCEPTED_LENGTHS.includes(payload.length)) return null;
  const variant = readU32(payload, 0);
  if (variant !== 0 && variant !== 1) return null;
  // A variant-1 payload carries a5/a6 at 66/70, so 66/67 cannot be variant 1.
  if (variant === 1 && payload.length !== SIZE) return null;

  const account = cstr(payload, 8, ACCOUNT_LEN);
  const password = cstr(payload, 41, PASSWORD_LEN);
  const a3 = readU32(payload, 58);
  const a4 = readU32(payload, 62);
  const base = loginFields({ variant, account, password, a3, a4 });

  if (variant === 1) {
    return { ...base, a7: readU32(payload, 4), a5: readU32(payload, 66), a6: readU32(payload, 70) };
  }
  if (payload.length >= SIZE) {
    return { ...base, a5: readU32(payload, 66), a6: readU32(payload, 70) };
  }
  return base;
}

/** One-line summary for logs. */
export function describe(payload: Uint8Array): string {
  const f = parse(payload);
  if (f === null) return `unparsed 3005 (${payload.length} bytes)`;
  return `3005 v${f.variant} account=${JSON.stringify(f.account)} `
    + `password=${JSON.stringify(f.password)} a3=${f.a3} a4=${f.a4}`;
}

/** NUL-terminated string inside a fixed-width field. */
function cstr(buf: Uint8Array, off: number, size: number): string {
  const end = off + size;
  let n = 0;
  while (off + n < end && buf[off + n] !== 0) n++;
  return BIG5.decode(buf.subarray(off, off + n));
}

function readU32(b: Uint8Array, off: number): number {
  return (b[off]! | (b[off + 1]! << 8) | (b[off + 2]! << 16) | (b[off + 3]! << 24)) >>> 0;
}

function writeU32(b: Uint8Array, off: number, v: number): void {
  const x = v >>> 0;
  b[off] = x & 0xff;
  b[off + 1] = (x >>> 8) & 0xff;
  b[off + 2] = (x >>> 16) & 0xff;
  b[off + 3] = (x >>> 24) & 0xff;
}
