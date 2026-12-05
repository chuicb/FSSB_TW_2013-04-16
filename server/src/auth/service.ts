import {
  AccountError,
  validLogin,
  validPassword,
  type Account,
  type AccountRepository,
} from "./accounts.ts";
import { argon2id, type PasswordHasher } from "./password.ts";

import { authPolicy } from "./policy.ts";

export type Authentication =
  | { ok: true; account: Account }
  | { ok: false; reason: "invalid-credentials" | "busy" | "unavailable" | "cancelled" };

/** Independent backend service. It does not emit packets or change transport session state.
 * All operations share one bounded hashing budget; excess work is rejected, not queued.
 */
export class AuthenticationService {
  private active = 0;
  private constructor(
    private readonly accounts: AccountRepository,
    private readonly hasher: PasswordHasher,
    private readonly dummyHash: string,
    private readonly concurrency: number,
  ) {}

  static async create(
    accounts: AccountRepository,
    options: {
      hasher?: PasswordHasher;
      concurrency?: number;
    } = {},
  ): Promise<AuthenticationService> {
    const concurrency = options.concurrency ?? authPolicy.concurrency;
    if (
      !Number.isInteger(concurrency) ||
      concurrency < 1 ||
      concurrency > authPolicy.maxConcurrency
    ) {
      throw new AccountError("invalid-auth-concurrency");
    }
    const hasher = options.hasher ?? argon2id;
    const random = crypto.getRandomValues(new Uint8Array(32));
    try {
      return new AuthenticationService(accounts, hasher, await hasher.hash(random), concurrency);
    } finally {
      random.fill(0);
    }
  }

  /** Administrative provisioning only. Never called automatically for a network request. */
  async provision(login: string, password: Uint8Array): Promise<Account> {
    if (!validLogin(login) || !validPassword(password))
      throw new AccountError("invalid-credentials");
    if (this.active >= this.concurrency) throw new AccountError("auth-busy");
    this.active++;
    const secret = new Uint8Array(password);
    try {
      const hash = await this.hasher.hash(secret);
      const account = { id: crypto.randomUUID(), login };
      if (!this.accounts.insert(account, hash)) throw new AccountError("account-exists");
      return account;
    } catch (error) {
      if (error instanceof AccountError) throw error;
      throw new AccountError("auth-unavailable"); // Never expose database/hash input in errors.
    } finally {
      secret.fill(0);
      this.active--;
    }
  }

  /** Cancellation stops waiting, not native hashing. Its slot stays occupied until settlement. */
  async authenticate(
    login: string,
    password: Uint8Array,
    signal?: AbortSignal,
  ): Promise<Authentication> {
    if (signal?.aborted) return { ok: false, reason: "cancelled" };
    if (!signal) return this.verify(login, password);

    let cancel!: () => void;
    const cancelled = new Promise<Authentication>((resolve) => {
      cancel = () => resolve({ ok: false, reason: "cancelled" });
    });
    signal.addEventListener("abort", cancel, { once: true });
    try {
      return await Promise.race([this.verify(login, password, signal), cancelled]);
    } finally {
      signal.removeEventListener("abort", cancel);
    }
  }

  private async verify(
    login: string,
    password: Uint8Array,
    signal?: AbortSignal,
  ): Promise<Authentication> {
    if (!validLogin(login) || !validPassword(password))
      return { ok: false, reason: "invalid-credentials" };
    if (this.active >= this.concurrency) return { ok: false, reason: "busy" };
    this.active++;
    const secret = new Uint8Array(password);
    try {
      const found = this.accounts.find(login);
      // Repositories may return mutable objects; preserve the pre-await identity/hash.
      const stored = found ? { ...found } : null;
      // Unknown/disabled accounts still perform verification. This avoids the obvious
      // missing-account fast path, but is not a claim of constant wall-clock timing.
      const hash = stored?.enabled ? stored.passwordHash : this.dummyHash;
      const matches = await this.hasher.verify(secret, hash);
      // Do not touch a repository that the caller may have closed after cancellation.
      if (signal?.aborted) return { ok: false, reason: "cancelled" };
      if (!stored?.enabled || !matches) return { ok: false, reason: "invalid-credentials" };
      // A disable or password change during the await must invalidate this attempt.
      const current = this.accounts.find(login);
      if (
        !current?.enabled ||
        current.id !== stored.id ||
        current.passwordHash !== stored.passwordHash
      ) {
        return { ok: false, reason: "invalid-credentials" };
      }
      return { ok: true, account: { id: stored.id, login: stored.login } };
    } catch {
      return { ok: false, reason: "unavailable" };
    } finally {
      secret.fill(0);
      this.active--;
    }
  }
}
