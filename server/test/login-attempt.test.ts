import { expect, test } from "bun:test";
import { AttemptLimiter, attemptPolicy } from "../src/auth/attempt-limiter.ts";
import { LoginAttempt } from "../src/auth/login-attempt.ts";
import { AuthenticationService } from "../src/auth/service.ts";
import type { PasswordHasher } from "../src/auth/password.ts";

const secret = () => new TextEncoder().encode("test-only");
const account = { id: "1", login: "user" };
async function backend(verify: PasswordHasher["verify"], concurrency = 1) {
  return AuthenticationService.create(
    {
      find: () => ({ ...account, enabled: true, passwordHash: "test-hash" }),
      insert: () => false,
    },
    { hasher: { hash: async () => "dummy", verify }, concurrency },
  );
}

test("connection permits only one pending attempt; close is irreversible and discards late success", async () => {
  let release!: (value: boolean) => void;
  let calls = 0;
  const auth = await backend(() => {
    calls++;
    return new Promise((resolve) => {
      release = resolve;
    });
  });
  const attempt = new LoginAttempt("127.0.0.1", auth, new AttemptLimiter());
  const pending = attempt.authenticate("user", secret());
  expect(await attempt.authenticate("user", secret())).toEqual({ ok: false, reason: "pending" });
  attempt.close();
  attempt.close();
  expect(await pending).toEqual({ ok: false, reason: "closed" });
  expect(await attempt.authenticate("user", secret())).toEqual({ ok: false, reason: "closed" });
  expect(calls).toBe(1);
  release(true);
  await Promise.resolve();
});

test("deadline ends waiting but a new connection cannot bypass the shared native hash budget", async () => {
  let release!: (value: boolean) => void;
  let captured!: Uint8Array;
  const auth = await backend((password) => {
    captured = password;
    return new Promise((resolve) => {
      release = resolve;
    });
  });
  const limiter = new AttemptLimiter();
  const first = new LoginAttempt("127.0.0.1", auth, limiter, 10);
  const second = new LoginAttempt("127.0.0.2", auth, limiter);
  try {
    expect(await first.authenticate("user", secret())).toEqual({ ok: false, reason: "timeout" });
    expect(await second.authenticate("user", secret())).toEqual({ ok: false, reason: "busy" });
    expect(captured).toEqual(secret());
  } finally {
    first.close();
    second.close();
    release(true);
  }
  await Promise.resolve();
  expect(captured.every((byte) => byte === 0)).toBe(true);
});

test("shared account admission denies before hashing across connections, including after successful auth", async () => {
  let calls = 0;
  const auth = await backend(async () => {
    calls++;
    return true;
  });
  const limiter = new AttemptLimiter({ ...attemptPolicy, perAccount: 1 });
  const first = new LoginAttempt("127.0.0.1", auth, limiter);
  const second = new LoginAttempt("127.0.0.2", auth, limiter);
  expect(await first.authenticate("user", secret())).toEqual({ ok: true, account });
  expect(await second.authenticate("user", secret())).toEqual({
    ok: false,
    reason: "rate-limited",
  });
  expect(calls).toBe(1);
  first.close();
  second.close();
});

test("failure frees per-connection pending state; input and backend errors stay sanitized", async () => {
  let calls = 0;
  const auth = await backend(async () => {
    calls++;
    throw new Error("private hash error");
  });
  const attempt = new LoginAttempt("::1", auth, new AttemptLimiter());
  expect(await attempt.authenticate("bad\n", secret())).toEqual({
    ok: false,
    reason: "invalid-attempt",
  });
  expect(await attempt.authenticate("user", new Uint8Array())).toEqual({
    ok: false,
    reason: "invalid-credentials",
  });
  expect(await attempt.authenticate("user", secret())).toEqual({
    ok: false,
    reason: "unavailable",
  });
  expect(await attempt.authenticate("user", secret())).toEqual({
    ok: false,
    reason: "unavailable",
  });
  expect(calls).toBe(2);
  attempt.close();
});

test("close during backend completion never exposes success from the coordinator", async () => {
  let attempt!: LoginAttempt;
  const auth = await backend(async () => {
    attempt.close();
    return true;
  });
  attempt = new LoginAttempt("::1", auth, new AttemptLimiter());
  expect(await attempt.authenticate("user", secret())).toEqual({ ok: false, reason: "closed" });
});

test("invalid deadlines fail at construction; admission faults do not leave a pending operation", async () => {
  const auth = await backend(async () => true);
  const limiter = new AttemptLimiter();
  for (const timeout of [0, -1, 0.5, NaN, Infinity, 60_001]) {
    expect(() => new LoginAttempt("::1", auth, limiter, timeout)).toThrow("invalid-login-timeout");
  }
  let now = 0;
  const broken = new AttemptLimiter(attemptPolicy, () => now);
  const attempt = new LoginAttempt("::1", auth, broken);
  now = NaN;
  expect(await attempt.authenticate("user", secret())).toEqual({
    ok: false,
    reason: "unavailable",
  });
  now = 0;
  expect(await attempt.authenticate("user", secret())).toEqual({ ok: true, account });
  attempt.close();
});
