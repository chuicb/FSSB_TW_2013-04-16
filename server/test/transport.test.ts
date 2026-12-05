import { describe, expect, test } from "bun:test";
import { FrameBuffer } from "../src/transport/frame-buffer.ts";
import { SendQueue } from "../src/transport/send-queue.ts";
import { Coder, plainFrame } from "../../.rev/ref/codec.ts";
import { ServerCodec, decodePlain } from "../src/protocol/codec.ts";
import { limits, configFromEnv } from "../src/config.ts";

describe("bounded transport", () => {
  test("compacts without aliasing the input or returned frames", () => {
    const q = new FrameBuffer(12);
    const input = Uint8Array.from([1, 2, 3, 4, 5, 6, 7, 8]);
    q.append(input);
    input.fill(0);
    expect([...q.take(6)]).toEqual([1, 2, 3, 4, 5, 6]);
    q.append(Uint8Array.from([9, 10, 11, 12, 13]));
    expect([...q.take(7)]).toEqual([7, 8, 9, 10, 11, 12, 13]);
    expect(q.length).toBe(0);
    expect(() => q.append(new Uint8Array(13))).toThrow("input-overflow");
    expect(() => q.take(1)).toThrow("buffer-underflow");
  });
  test("partial writes, zero write, drain, and ordered frame suffixes", () => {
    let quota = 2;
    const sent: number[] = [];
    const queue = new SendQueue(10, (bytes) => {
      const count = Math.min(quota, bytes.length);
      sent.push(...bytes.subarray(0, count));
      quota -= count;
      return count;
    });
    queue.push(Uint8Array.from([1, 2, 3]));
    queue.push(Uint8Array.from([4, 5]));
    expect(queue.length).toBe(3);
    quota = 1;
    queue.flush();
    expect(queue.length).toBe(2);
    quota = 10;
    queue.flush();
    expect(queue.length).toBe(0);
    expect(sent).toEqual([1, 2, 3, 4, 5]);
  });
  test("closed socket and output overflow fail", () => {
    expect(() => new SendQueue(10, () => -1).push(new Uint8Array(1))).toThrow(
      "socket-write-failed",
    );
    const q = new SendQueue(2, () => 0);
    q.push(new Uint8Array(2));
    expect(() => q.push(new Uint8Array(1))).toThrow("output-overflow");
    q.clear();
    expect(q.length).toBe(0);
  });
  test("plain and coded length boundaries are checked before decode", () => {
    expect(() => decodePlain(new Uint8Array(7))).toThrow();
    const invalid = plainFrame(10);
    invalid[0] = 1;
    expect(() => decodePlain(invalid)).toThrow("invalid-plain-prefix");
    expect(() => decodePlain(plainFrame(10).subarray(0, 7))).toThrow();
    const sender = new Coder(1, 2),
      receiver = new ServerCodec(1, 2);
    expect(() => receiver.peek(new Uint8Array(7))).toThrow("short-header");
    const frame = sender.encodeFromClient(12);
    expect(receiver.peek(frame)).toBe(8);
    expect(receiver.decode(frame).num).toBe(12);
    const short = sender.encodeFromClient(20000, new Uint8Array(4)).subarray(0, 10);
    expect(() => receiver.decode(short)).toThrow("invalid-coded-frame");
    expect(() => receiver.decode(frame)).toThrow("codec-discarded");
  });
  test("bad tag permanently discards coder; outbound limits do not advance state", () => {
    const c = new ServerCodec(1, 2),
      peer = new Coder(1, 2);
    expect(() => c.encode(-1)).toThrow("invalid-opcode");
    expect(() => c.encode(70000)).toThrow("invalid-opcode");
    expect(() => c.encode(1, new Uint8Array(limits.frameBytes - 7))).toThrow(
      "invalid-frame-length",
    );
    expect(peer.decodeFromServer(c.encode(20000)).num).toBe(20000);
    const frame = peer.encodeFromClient(12);
    frame[0] = frame[0]! ^ 1;
    expect(() => c.decode(frame)).toThrow();
    expect(() => c.encode(20000)).toThrow("codec-discarded");
  });
  test("configuration rejects malformed ports", () => {
    for (const port of ["65536", "12x", "1.2", "-2", ""])
      expect(() => configFromEnv({ SERVER_PORT: port })).toThrow();
    expect(configFromEnv({ SERVER_PORT: "0" }).port).toBe(0);
    expect(configFromEnv({}).host).toBe("127.0.0.1");
  });
});

test("transport capacities reject invalid numbers before allocating or invoking writes", () => {
  for (const capacity of [0, -1, 0.5, NaN, Infinity, Number.MAX_SAFE_INTEGER + 1]) {
    expect(() => new FrameBuffer(capacity)).toThrow("invalid-buffer-capacity");
    expect(
      () =>
        new SendQueue(capacity, () => {
          throw new Error("must not write");
        }),
    ).toThrow("invalid-queue-capacity");
  }
});

test("invalid take lengths never corrupt the buffer cursor or unread bytes", () => {
  const input = new FrameBuffer(8);
  input.append(Uint8Array.of(1, 2, 3, 4));
  expect([...input.take(1)]).toEqual([1]);
  for (const length of [-1, 0.5, 1.5, NaN, Infinity, 4]) {
    expect(() => input.take(length)).toThrow("buffer-underflow");
    expect(input.length).toBe(3);
    expect([...input.header()]).toEqual([2, 3, 4]);
  }
  expect(input.take(0).length).toBe(0);
  expect([...input.take(3)]).toEqual([2, 3, 4]);
  input.append(Uint8Array.of(5));
  expect([...input.take(1)]).toEqual([5]);
});

test("empty pushes neither grow a blocked output queue nor trigger writes", () => {
  let calls = 0;
  let blocked = true;
  const sent: number[] = [];
  const queue = new SendQueue(2, (bytes) => {
    calls++;
    if (blocked) return 0;
    sent.push(...bytes);
    return bytes.length;
  });
  queue.push(new Uint8Array());
  expect(calls).toBe(0);
  queue.push(Uint8Array.of(1, 2));
  expect(calls).toBe(1);
  for (let i = 0; i < 1000; i++) queue.push(new Uint8Array());
  expect(calls).toBe(1);
  expect(queue.length).toBe(2);
  blocked = false;
  queue.flush();
  expect(calls).toBe(2); // only the real frame was retained
  expect(sent).toEqual([1, 2]);
  expect(queue.length).toBe(0);
});

test("invalid socket write counts preserve accounting until the session clears output", () => {
  for (const invalid of [-1, 0.5, NaN, Infinity, 4]) {
    let count = invalid;
    const queue = new SendQueue(3, (bytes) => (count === 0 ? bytes.length : count));
    expect(() => queue.push(Uint8Array.of(1, 2, 3))).toThrow("socket-write-failed");
    expect(queue.length).toBe(3);
    queue.clear(); // production Session closes instead of retrying a failed write
    expect(queue.length).toBe(0);
    count = 0;
    queue.push(Uint8Array.of(4));
    expect(queue.length).toBe(0);
  }
});
