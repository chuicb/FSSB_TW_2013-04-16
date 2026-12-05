import { expect, test } from "bun:test";
import {
  decodeLoginRequest,
  decodeLoginResult,
  encodeLoginResult,
  MAX_LOGIN_ENTRIES,
  type LoginSuccess,
} from "../src/protocol/login.ts";
import { harness } from "./helpers.ts";

// Independent byte builder follows the C cursor, rather than using the encoder under test.
function success(count: number): Buffer {
  const bytes = Buffer.alloc(77 + 8 * count);
  bytes.fill(0x41, 4, 24);
  bytes[24] = 0;
  bytes.writeInt32LE(-3, 25);
  bytes.writeUInt32LE(0xfedcba98, 29);
  bytes[33] = 17;
  bytes[34] = 2;
  bytes.writeInt32LE(count, 35);
  for (let i = 0; i < count; i++) {
    bytes.writeUInt32LE(i, 39 + i * 8);
    bytes.writeInt32LE(-100 - i, 43 + i * 8);
  }
  bytes.fill(0xa7, 39 + 8 * count, 76 + 8 * count);
  bytes[76 + 8 * count] = 1;
  return bytes;
}

for (const count of [0, 1, 3, MAX_LOGIN_ENTRIES]) {
  test(`1004 success: ${count} entries, exact offsets and canonical roundtrip`, () => {
    const bytes = success(count);
    const result = decodeLoginResult(bytes);
    expect(result.kind).toBe("success");
    if (result.kind !== "success") throw new Error("wrong branch");
    expect(result.valueAt25).toBe(-3);
    expect(result.valueAt29).toBe(0xfedcba98);
    expect(result.byteAt33).toBe(17);
    expect(result.byteAt34).toBe(2);
    expect(result.entries).toEqual(
      Array.from({ length: count }, (_, i) => ({ index: i, value: -100 - i })),
    );
    expect([...result.trailingBytes]).toEqual(Array(37).fill(0xa7));
    expect(result.trailingFlag).toBe(1);
    expect(Buffer.from(encodeLoginResult(result)).toString("hex")).toBe(bytes.toString("hex"));
    // Tiny fixtures exhaust all prefixes; the largest fixture checks key boundaries.
    const cuts =
      count === MAX_LOGIN_ENTRIES
        ? [0, 3, 4, 35, 38, 76, bytes.length - 1]
        : Array.from({ length: bytes.length }, (_, i) => i);
    for (const length of cuts) expect(() => decodeLoginResult(bytes.subarray(0, length))).toThrow();
    expect(() => decodeLoginResult(Buffer.concat([bytes, Buffer.from([0])]))).toThrow(
      "login-length-mismatch",
    );
  });
}

test("1004: signed nonzero error statuses and -50 text branch", () => {
  for (const status of [-0x80000000, -51, -31, -11, -3, -2, -1, 1, 0x7fffffff]) {
    const bytes = Buffer.alloc(4);
    bytes.writeInt32LE(status);
    expect(decodeLoginResult(bytes)).toEqual({ kind: "failure", status });
    expect(Buffer.from(encodeLoginResult({ kind: "failure", status }))).toEqual(bytes);
  }
  const message = Buffer.alloc(132, 0x42);
  message.writeInt32LE(-50);
  message[131] = 0;
  const decoded = decodeLoginResult(message);
  expect(decoded.kind).toBe("message");
  expect(Buffer.from(encodeLoginResult(decoded))).toEqual(message);
  for (let length = 0; length < message.length; length++) {
    expect(() => decodeLoginResult(message.subarray(0, length))).toThrow();
  }
  expect(() => decodeLoginResult(Buffer.concat([message, Buffer.from([0])]))).toThrow();
});

test("1004 rejects negative/oversized counts and mismatched branch statuses", () => {
  for (const count of [-1, -0x80000000, MAX_LOGIN_ENTRIES + 1, 0x7fffffff]) {
    const bytes = success(0);
    bytes.writeInt32LE(count, 35);
    expect(() => decodeLoginResult(bytes)).toThrow("login-integer-range");
  }
  for (const status of [0, -50]) {
    expect(() => encodeLoginResult({ kind: "failure", status })).toThrow("login-status-branch");
  }
  for (const status of [NaN, Infinity, 0.5, 0x80000000, -0x80000001]) {
    expect(() => encodeLoginResult({ kind: "failure", status })).toThrow("login-integer-range");
  }
});

test("1004 encoder validates fixed fields, scalar ranges and C-string safety without assuming encoding", () => {
  const decoded = decodeLoginResult(success(1)) as LoginSuccess;
  for (const patch of [
    { source: new Uint8Array(20) },
    { trailingBytes: new Uint8Array(38) },
    { valueAt25: 0x80000000 },
    { valueAt29: -1 },
    { byteAt33: 256 },
    { byteAt34: -1 },
    { trailingFlag: 1.5 },
    { entries: [{ index: -1, value: 0 }] },
    { entries: [{ index: 0, value: 0x80000000 }] },
    { entries: Array(MAX_LOGIN_ENTRIES + 1).fill({ index: 0, value: 0 }) },
  ])
    expect(() => encodeLoginResult({ ...decoded, ...patch })).toThrow();
  expect(() => encodeLoginResult({ ...decoded, source: new Uint8Array(21).fill(0x81) })).toThrow(
    "login-missing-nul",
  );
  expect(() =>
    encodeLoginResult({ kind: "message", message: new Uint8Array(128).fill(0x81) }),
  ).toThrow("login-missing-nul");
  expect(() => encodeLoginResult({ kind: "message", message: new Uint8Array(127) })).toThrow();
});

test("15001 decodes all nine fixed ranges with nonzero byteOffset, without interpreting credentials", () => {
  const allocation = Buffer.alloc(205);
  const bytes = allocation.subarray(3, 200);
  for (let i = 0; i < bytes.length; i++) bytes[i] = i & 255;
  const request = decodeLoginRequest(bytes);
  expect([...request.signature]).toEqual([...bytes.subarray(0, 17)]);
  expect([...request.reserved]).toEqual([...bytes.subarray(17, 53)]);
  expect(request.valueAt53).toBe(bytes.readUInt32LE(53));
  expect([...request.bytesAt57]).toEqual([...bytes.subarray(57, 78)]);
  expect(request.valueAt78).toBe(bytes.readUInt32LE(78));
  expect(request.valueAt82).toBe(bytes.readUInt32LE(82));
  expect([...request.accountBytes]).toEqual([...bytes.subarray(86, 127)]);
  expect([...request.passwordBytes]).toEqual([...bytes.subarray(127, 160)]);
  expect([...request.bytesAt160]).toEqual([...bytes.subarray(160, 197)]);
  bytes.fill(0);
  expect(request.passwordBytes[0]).toBe(127); // no Buffer alias
  for (let length = 0; length < 197; length++)
    expect(() => decodeLoginRequest(new Uint8Array(length))).toThrow();
  expect(() => decodeLoginRequest(new Uint8Array(198))).toThrow();
});

test("result decoding owns copied buffers; offline decoding may preserve unsafe raw strings", () => {
  const bytes = success(0);
  bytes.fill(0x81, 4, 25);
  const decoded = decodeLoginResult(bytes) as LoginSuccess;
  bytes.fill(0);
  expect(decoded.source[0]).toBe(0x81);
  expect(() => encodeLoginResult(decoded)).toThrow("login-missing-nul");
});

test("15001 is still not enabled in network sessions", () => {
  const h = harness();
  h.ready();
  h.session.receive(h.client.encodeFromClient(15001, new Uint8Array(197)));
  expect(h.events.at(-1)?.reason).toBe("unsupported-opcode");
  expect(h.writes.length).toBe(1); // key request only; never invent a login success response
});
