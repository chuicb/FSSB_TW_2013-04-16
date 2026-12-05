import { limits } from "../config.ts";
import { requireProtocol } from "./error.ts";

/** Offline packet contracts only. Not registered in Session and not an authentication service.
 * Source: 00728BA0 / 00728EC0 (request), 0072AE20 / 0072AF20 (response).
 * Their request/response pairing and launcher paths are still unverified.
 */
export const LOGIN_REQUEST_OPCODE = 15001;
export const LOGIN_RESULT_OPCODE = 1004;
export const LOGIN_REQUEST_BYTES = 197;
export const LOGIN_SUCCESS_BASE_BYTES = 77;
export const MAX_LOGIN_ENTRIES = Math.floor((limits.frameBytes - 8 - LOGIN_SUCCESS_BASE_BYTES) / 8);

export interface LoginRequest {
  signature: Uint8Array; // +0, 17 bytes; observed fixed bytes, not treated as authentication
  reserved: Uint8Array; // +17, 36 bytes; zeroed at this observed send site
  valueAt53: number;
  bytesAt57: Uint8Array; // 21 bytes; meaning not established
  valueAt78: number;
  valueAt82: number;
  accountBytes: Uint8Array; // +86, 41 bytes; UI path: textinput_login_id
  passwordBytes: Uint8Array; // +127, 33 bytes; sensitive: never log or persist this object
  bytesAt160: Uint8Array; // 37 bytes; launcher/manager semantics still unverified
}

export interface LoginSuccess {
  kind: "success";
  source: Uint8Array; // 21 bytes, passed to strcpy(manager + 5602)
  valueAt25: number; // signed; callee maps values outside 1..3 to zero
  valueAt29: number; // unsigned; callee stores only values < 4
  byteAt33: number;
  byteAt34: number;
  entries: readonly { index: number; value: number }[];
  trailingBytes: Uint8Array; // 37 bytes, memcpy(manager + 1527)
  trailingFlag: number;
}
export type LoginResult =
  | LoginSuccess
  | { kind: "message"; message: Uint8Array } // status -50, 128 bytes
  | { kind: "failure"; status: number }; // any other nonzero signed status

function view(bytes: Uint8Array): DataView {
  return new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
}
function copy(bytes: Uint8Array, start: number, end = bytes.length): Uint8Array {
  return new Uint8Array(bytes.subarray(start, end)); // Buffer.slice would alias caller memory.
}
function exactLength(bytes: Uint8Array, length: number): void {
  requireProtocol(bytes.length === length, "login-length-mismatch");
}
function integer(value: number, min: number, max: number): void {
  requireProtocol(Number.isInteger(value) && value >= min && value <= max, "login-integer-range");
}
function fixedBytes(bytes: Uint8Array, length: number, nulRequired = false): void {
  exactLength(bytes, length);
  requireProtocol(!nulRequired || bytes.includes(0), "login-missing-nul");
}

/** Strict canonical shape policy, not proof that the original protocol forbids extra bytes.
 * Credentials remain raw bytes because the client encoding is not yet established.
 */
export function decodeLoginRequest(payload: Uint8Array): LoginRequest {
  exactLength(payload, LOGIN_REQUEST_BYTES);
  const data = view(payload);
  return {
    signature: copy(payload, 0, 17),
    reserved: copy(payload, 17, 53),
    valueAt53: data.getUint32(53, true),
    bytesAt57: copy(payload, 57, 78),
    valueAt78: data.getUint32(78, true),
    valueAt82: data.getUint32(82, true),
    accountBytes: copy(payload, 86, 127),
    passwordBytes: copy(payload, 127, 160),
    bytesAt160: copy(payload, 160, 197),
  };
}

/** Structural decoding preserves raw bytes, including missing NUL, for offline analysis.
 * Negative counts and trailing bytes are deliberately rejected by this canonical contract.
 */
export function decodeLoginResult(payload: Uint8Array): LoginResult {
  requireProtocol(payload.length >= 4, "login-length-mismatch");
  const data = view(payload);
  const status = data.getInt32(0, true);
  if (status === -50) {
    exactLength(payload, 132);
    return { kind: "message", message: copy(payload, 4) };
  }
  if (status !== 0) {
    exactLength(payload, 4);
    return { kind: "failure", status };
  }
  requireProtocol(payload.length >= LOGIN_SUCCESS_BASE_BYTES, "login-length-mismatch");
  const count = data.getInt32(35, true);
  integer(count, 0, MAX_LOGIN_ENTRIES);
  exactLength(payload, LOGIN_SUCCESS_BASE_BYTES + 8 * count);
  const entries = Array.from({ length: count }, (_, i) => ({
    index: data.getUint32(39 + 8 * i, true),
    value: data.getInt32(43 + 8 * i, true),
  }));
  const tail = 39 + 8 * count;
  return {
    kind: "success",
    source: copy(payload, 4, 25),
    valueAt25: data.getInt32(25, true),
    valueAt29: data.getUint32(29, true),
    byteAt33: data.getUint8(33),
    byteAt34: data.getUint8(34),
    entries,
    trailingBytes: copy(payload, tail, tail + 37),
    trailingFlag: data.getUint8(tail + 37),
  };
}

/** Builds only a payload, never a TCP frame. Caller must supply every field explicitly.
 * A NUL is required for fields passed to C string functions; unknown text encoding stays raw.
 * No business values are invented and no account lookup or authentication is performed.
 */
export function encodeLoginResult(result: LoginResult): Uint8Array {
  if (result.kind === "failure") {
    integer(result.status, -0x80000000, 0x7fffffff);
    requireProtocol(result.status !== 0 && result.status !== -50, "login-status-branch");
    const payload = new Uint8Array(4);
    view(payload).setInt32(0, result.status, true);
    return payload;
  }
  if (result.kind === "message") {
    fixedBytes(result.message, 128, true);
    const payload = new Uint8Array(132);
    view(payload).setInt32(0, -50, true);
    payload.set(result.message, 4);
    return payload;
  }
  integer(result.entries.length, 0, MAX_LOGIN_ENTRIES);
  fixedBytes(result.source, 21, true);
  fixedBytes(result.trailingBytes, 37);
  integer(result.valueAt25, -0x80000000, 0x7fffffff);
  integer(result.valueAt29, 0, 0xffffffff);
  for (const byte of [result.byteAt33, result.byteAt34, result.trailingFlag]) integer(byte, 0, 255);
  for (const entry of result.entries) {
    integer(entry.index, 0, 0xffffffff);
    integer(entry.value, -0x80000000, 0x7fffffff);
  }
  const payload = new Uint8Array(LOGIN_SUCCESS_BASE_BYTES + 8 * result.entries.length);
  const data = view(payload);
  payload.set(result.source, 4);
  data.setInt32(25, result.valueAt25, true);
  data.setUint32(29, result.valueAt29, true);
  data.setUint8(33, result.byteAt33);
  data.setUint8(34, result.byteAt34);
  data.setInt32(35, result.entries.length, true);
  result.entries.forEach((entry, i) => {
    data.setUint32(39 + 8 * i, entry.index, true);
    data.setInt32(43 + 8 * i, entry.value, true);
  });
  const tail = 39 + 8 * result.entries.length;
  payload.set(result.trailingBytes, tail);
  data.setUint8(tail + 37, result.trailingFlag);
  return payload;
}
