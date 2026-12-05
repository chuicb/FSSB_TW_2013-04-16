import { expect, test } from "bun:test";
import { readProvisionInput } from "../src/auth/provision-input.ts";

test("stdin deadline is bounded even when the producer never settles cancellation", async () => {
  const input = new ReadableStream<Uint8Array>({
    cancel: () => new Promise(() => {}),
  });
  await expect(readProvisionInput(input, 5)).rejects.toThrow("provision-input-timeout");
  expect(input.locked).toBe(false);
}, 1000);

test("oversized input releases its reader without waiting for uncooperative cancellation", async () => {
  const input = new ReadableStream<Uint8Array>({
    start(controller) {
      controller.enqueue(new Uint8Array(1025));
    },
    cancel: () => new Promise(() => {}),
  });
  await expect(readProvisionInput(input)).rejects.toThrow("provision-input-too-large");
  expect(input.locked).toBe(false);
}, 1000);

test("stream failure is sanitized and releases the reader", async () => {
  const input = new ReadableStream<Uint8Array>({
    pull() {
      throw new Error("private producer details");
    },
  });
  await expect(readProvisionInput(input)).rejects.toThrow("invalid-provision-input");
  expect(input.locked).toBe(false);
});

test("invalid stdin deadlines fail before acquiring the reader lock", async () => {
  const input = new ReadableStream<Uint8Array>();
  for (const timeout of [0, -1, 0.5, NaN, Infinity, 2_147_483_648]) {
    await expect(readProvisionInput(input, timeout)).rejects.toThrow("invalid-provision-timeout");
    expect(input.locked).toBe(false);
  }
});
