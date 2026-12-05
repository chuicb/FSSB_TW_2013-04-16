import { expect, test } from "bun:test";
import { plainFrame, keyRequest, Coder } from "../../.rev/ref/codec.ts";
import { harness } from "./helpers.ts";
import { Session } from "../src/session.ts";
import { limits } from "../src/config.ts";

const concat = (...chunks: Uint8Array[]) => new Uint8Array(Buffer.concat(chunks));

test("hello + coded key reply at every split, including coalesced state transition", () => {
  const fixture = concat(plainFrame(10), new Coder(0x11223344, 0x55667788).encodeFromClient(12));
  for (let split = 0; split <= fixture.length; split++) {
    const h = harness();
    h.session.receive(fixture.subarray(0, split));
    h.session.receive(fixture.subarray(split));
    expect(h.session.state).toBe("ready");
    expect(h.writes).toEqual([keyRequest(0x11223344, 0x55667788)]);
    h.session.close();
    expect(h.closes).toBe(1);
  }
});
test("byte-by-byte handshake and complete frame plus partial next frame", () => {
  const h = harness();
  for (const byte of plainFrame(10)) h.session.receive(Uint8Array.of(byte));
  for (const byte of h.client.encodeFromClient(12)) h.session.receive(Uint8Array.of(byte));
  const a = h.client.encodeFromClient(20000),
    b = h.client.encodeFromClient(20000);
  h.session.receive(concat(a, b.subarray(0, 3)));
  expect(h.session.state).toBe("ready");
  h.session.receive(b.subarray(3));
  expect(h.session.state).toBe("ready");
  h.session.close();
});
test("invalid state transitions and payloads close once", () => {
  for (const packet of [plainFrame(11), plainFrame(10, Uint8Array.of(1))]) {
    const h = harness();
    h.session.receive(packet);
    expect(h.session.state).toBe("closed");
    h.session.close();
    h.session.receive(packet);
    expect(h.closes).toBe(1);
  }
  for (const [num, payload] of [
    [10, new Uint8Array()],
    [12, Uint8Array.of(1)],
    [20000, new Uint8Array()],
  ] as const) {
    const h = harness();
    h.session.receive(plainFrame(10));
    h.session.receive(h.client.encodeFromClient(num, payload));
    expect(h.events.at(-1)?.reason).toBe("expected-key-reply");
  }
  for (const [num, payload, reason] of [
    [12, new Uint8Array(), "unsupported-opcode"],
    [20000, Uint8Array.of(1), "invalid-keepalive"],
    [32118, new Uint8Array(10), "client-send-failure"],
    [32118, new Uint8Array(9), "invalid-send-failure"],
    [5002, new Uint8Array(), "unsupported-opcode"],
  ] as const) {
    const h = harness();
    h.ready();
    h.session.receive(h.client.encodeFromClient(num, payload));
    expect(h.events.at(-1)?.reason).toBe(reason);
  }
});
test("deadlines use injected monotonic clock; slow bytes do not extend partial-frame deadline", () => {
  const handshake = harness();
  handshake.advance(limits.handshakeMs);
  expect(handshake.events.at(-1)?.reason).toBe("handshake-timeout");
  const partial = harness();
  partial.ready();
  const frame = partial.client.encodeFromClient(20000);
  partial.session.receive(frame.subarray(0, 1));
  partial.advance(9000);
  partial.session.receive(frame.subarray(1, 2));
  partial.advance(1000);
  expect(partial.events.at(-1)?.reason).toBe("frame-timeout");
  const idle = harness();
  idle.ready();
  idle.advance(limits.idleMs);
  expect(idle.events.at(-1)?.reason).toBe("idle-timeout");
});
test("periodic keepalive is coded, without immediate echo", () => {
  const h = harness();
  h.ready();
  h.session.receive(h.client.encodeFromClient(20000));
  expect(h.writes.length).toBe(1);
  h.advance(limits.keepaliveMs);
  expect(h.client.decodeFromServer(h.writes[1]!)).toEqual({
    num: 20000,
    payload: new Uint8Array(),
  });
  h.session.close();
});
test("pending writes expire and failed writes close", () => {
  let time = 0;
  const reasons: (string | undefined)[] = [];
  const session = new Session(
    {
      write: () => 0,
      close() {},
      event(e, reason) {
        if (e === "closed") reasons.push(reason);
      },
    },
    { now: () => time, keys: () => [1, 2] },
  );
  session.receive(plainFrame(10));
  session.receive(new Coder(1, 2).encodeFromClient(12));
  time = limits.blockedWriteMs;
  session.tick();
  expect(reasons).toEqual(["write-timeout"]);
});
test("oversized declared frame and input accumulation close without allocation growth", () => {
  const h = harness();
  const frame = plainFrame(10);
  frame[6] = 255;
  frame[7] = 255;
  h.session.receive(frame);
  expect(h.events.at(-1)?.reason).toBe("invalid-frame-length");
  const b = harness();
  b.session.receive(new Uint8Array(limits.inputBytes + 1));
  expect(b.events.at(-1)?.reason).toBe("input-overflow");
});
test("fairness continuation and rate limit", async () => {
  const h = harness();
  h.ready();
  h.session.receive(concat(...Array.from({ length: 260 }, () => h.client.encodeFromClient(20000))));
  for (let i = 0; i < 6; i++) await new Promise<void>((resolve) => setImmediate(resolve));
  expect(h.events.at(-1)?.reason).toBe("frame-rate-limit");
});

test("tag failure and truncated peer do not leak future work", async () => {
  const h = harness();
  h.ready();
  const bad = h.client.encodeFromClient(20000);
  bad[0] = bad[0]! ^ 1;
  h.session.receive(bad);
  expect(h.events.at(-1)?.reason).toBe("invalid-coded-frame");
  h.session.drain();
  h.advance(1000000);
  expect(h.closes).toBe(1);
  const pending = harness();
  pending.ready();
  pending.session.receive(
    concat(...Array.from({ length: 100 }, () => pending.client.encodeFromClient(20000))),
  );
  pending.session.close("test-shutdown");
  await new Promise<void>((resolve) => setImmediate(resolve));
  expect(pending.closes).toBe(1);
  expect(pending.events.at(-1)?.reason).toBe("test-shutdown");
});
test("backpressured handshake drains the original encoded bytes exactly once", () => {
  let allowance = 3;
  const bytes: number[] = [];
  const session = new Session(
    {
      write(data) {
        const n = Math.min(data.length, allowance);
        bytes.push(...data.subarray(0, n));
        allowance -= n;
        return n;
      },
      close() {},
      event() {},
    },
    { keys: () => [1, 2] },
  );
  session.receive(plainFrame(10));
  expect(bytes.length).toBe(3);
  allowance = 5;
  session.drain();
  expect(bytes.length).toBe(8);
  allowance = 100;
  session.drain();
  expect(bytes).toEqual([...keyRequest(1, 2)]);
  session.receive(new Coder(1, 2).encodeFromClient(12));
  expect(session.state).toBe("ready");
  session.close();
});
