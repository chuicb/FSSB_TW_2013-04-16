/** New Server policy, not original protocol semantics. Wire field widths stay in their codec. */
export const authPolicy = {
  loginMaxBytes: 40,
  passwordMaxBytes: 32,
  concurrency: 2,
  maxConcurrency: 8,
  loginTimeoutMs: 10_000,
  maxLoginTimeoutMs: 60_000,
  provisionInputBytes: 1024,
  provisionTimeoutMs: 10_000,
  argon2MemoryKiB: 19456,
  argon2TimeCost: 2,
} as const;
