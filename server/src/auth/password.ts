import { authPolicy } from "./policy.ts";

/** Injectable boundary: tests can control hashing without changing authentication policy. */
export interface PasswordHasher {
  hash(password: Uint8Array): Promise<string>;
  verify(password: Uint8Array, hash: string): Promise<boolean>;
}

export const argon2id: PasswordHasher = {
  hash: (password) =>
    Bun.password.hash(password, {
      algorithm: "argon2id",
      memoryCost: authPolicy.argon2MemoryKiB,
      timeCost: authPolicy.argon2TimeCost,
    }),
  verify: (password, hash) => Bun.password.verify(password, hash, "argon2id"),
};
