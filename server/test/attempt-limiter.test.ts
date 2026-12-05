import { expect, test } from "bun:test";
import { AttemptLimiter, attemptPolicy } from "../src/auth/attempt-limiter.ts";

const limited = { ok: false, reason: "rate-limited" } as const;
const capacity = { ok: false, reason: "capacity" } as const;
const allowed = { ok: true } as const;

test("source quota stops account spraying; account quota spans different sources", () => {
  const source = new AttemptLimiter({ ...attemptPolicy, perSource: 2 });
  expect(source.take("127.0.0.1", "one")).toEqual(allowed);
  expect(source.take("127.0.0.1", "two")).toEqual(allowed);
  expect(source.take("127.0.0.1", "three")).toEqual(limited);
  const account = new AttemptLimiter({ ...attemptPolicy, perAccount: 2 });
  expect(account.take("127.0.0.1", "one")).toEqual(allowed);
  expect(account.take("::1", "one")).toEqual(allowed);
  expect(account.take("127.0.0.2", "one")).toEqual(limited);
  expect(account.take("127.0.0.2", "One")).toEqual(allowed); // case-sensitive DB policy
});

test("account denial still charges source budget; no refunds for failed or cancelled auth", () => {
  const limiter = new AttemptLimiter({ ...attemptPolicy, perSource: 2, perAccount: 1 });
  expect(limiter.take("127.0.0.1", "one")).toEqual(allowed);
  expect(limiter.take("127.0.0.2", "one")).toEqual(limited);
  expect(limiter.take("127.0.0.2", "one")).toEqual(limited);
  expect(limiter.take("127.0.0.2", "two")).toEqual(limited);
});

test("tracking tables fail closed at capacity, preserve existing entries and recover at expiry", () => {
  let now = 0;
  const limiter = new AttemptLimiter(
    { ...attemptPolicy, maxSources: 1, maxAccounts: 1 },
    () => now,
  );
  expect(limiter.take("127.0.0.1", "one")).toEqual(allowed);
  expect(limiter.take("127.0.0.2", "one")).toEqual(capacity);
  expect(limiter.take("127.0.0.1", "two")).toEqual(capacity);
  expect(limiter.take("127.0.0.1", "one")).toEqual(allowed);
  now = attemptPolicy.windowMs;
  expect(limiter.take("127.0.0.2", "two")).toEqual(allowed);
  expect(limiter.take("127.0.0.1", "one")).toEqual(capacity);
});

test("fixed window expires at exact boundary; denied activity and clock reversal do not extend/reset it", () => {
  let now = 100;
  const limiter = new AttemptLimiter({ ...attemptPolicy, windowMs: 10, perSource: 1 }, () => now);
  expect(limiter.take("::1", "one")).toEqual(allowed);
  now = 109;
  expect(limiter.take("::1", "one")).toEqual(limited);
  now = 0;
  expect(limiter.take("::1", "one")).toEqual(limited);
  now = 110;
  expect(limiter.take("::1", "one")).toEqual(allowed);
  now = 1000;
  expect(limiter.take("::1", "one")).toEqual(allowed);
  expect(limiter.take("::1", "one")).toEqual(limited);
});

test("invalid keys never allocate quota; invalid policy/clock fails explicitly; policy is copied", () => {
  const policy = { ...attemptPolicy, perSource: 1, maxSources: 1, maxAccounts: 1 };
  const limiter = new AttemptLimiter(policy);
  policy.perSource = 100;
  for (const [source, login] of [
    ["packet-source", "one"],
    ["::1", "bad\n"],
    ["x".repeat(1000), "one"],
  ]) {
    expect(limiter.take(source!, login!)).toEqual({ ok: false, reason: "invalid-attempt" });
  }
  expect(limiter.take("::1", "one")).toEqual(allowed);
  expect(limiter.take("::1", "one")).toEqual(limited);
  for (const value of [0, -1, 0.5, Infinity, NaN]) {
    expect(() => new AttemptLimiter({ ...attemptPolicy, windowMs: value })).toThrow(
      "invalid-attempt-policy",
    );
  }
  let now = 0;
  const broken = new AttemptLimiter(attemptPolicy, () => now);
  now = NaN;
  expect(() => broken.take("::1", "one")).toThrow("invalid-attempt-clock");
  expect(() => new AttemptLimiter(attemptPolicy, () => -1)).toThrow("invalid-attempt-clock");
});
