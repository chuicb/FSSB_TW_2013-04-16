import { peerAddressKey } from "../transport/peer-address.ts";
import { validLogin } from "./accounts.ts";

/** Local Server policy, not reconstructed client behaviour. */
export const attemptPolicy = {
  windowMs: 60_000,
  perSource: 20,
  perAccount: 5,
  maxSources: 4096,
  maxAccounts: 4096,
} as const;

export interface AttemptPolicy {
  windowMs: number;
  perSource: number;
  perAccount: number;
  maxSources: number;
  maxAccounts: number;
}
export type Admission =
  | { ok: true }
  | { ok: false; reason: "invalid-attempt" | "rate-limited" | "capacity" };

/** One instance per server, not per connection. No timers, passwords, or DB reads.
 * Source must be the transport's trusted peer IP, never packet input; aliases are normalized.
 * A shared fixed window bounds memory and makes expiration independent of attacker activity.
 */
export class AttemptLimiter {
  private readonly sources = new Map<string, number>();
  private readonly accounts = new Map<string, number>();
  private readonly policy: AttemptPolicy;
  private windowStart: number;
  private lastTime: number;

  constructor(
    policy: AttemptPolicy = attemptPolicy,
    private readonly now: () => number = () => performance.now(),
  ) {
    for (const value of Object.values(policy)) {
      if (!Number.isSafeInteger(value) || value <= 0) throw new Error("invalid-attempt-policy");
    }
    this.policy = { ...policy };
    this.windowStart = this.lastTime = this.clock();
  }

  /** Every valid attempt consumes a source slot, even if account/capacity admission fails.
   * Admitted attempts consume an account slot regardless of hash outcome or cancellation.
   * No refunds: otherwise invalid passwords or cancellations could bypass admission.
   */
  take(source: string, login: string): Admission {
    const sourceKey = peerAddressKey(source);
    if (sourceKey === null || !validLogin(login)) {
      return { ok: false, reason: "invalid-attempt" };
    }
    const time = this.clock();
    // A faulty injected clock must not reset the window backwards and grant extra attempts.
    this.lastTime = Math.max(this.lastTime, time);
    if (this.lastTime - this.windowStart >= this.policy.windowMs) {
      this.sources.clear();
      this.accounts.clear();
      this.windowStart = this.lastTime;
    }
    const sourceCount = this.sources.get(sourceKey) ?? 0;
    if (sourceCount >= this.policy.perSource) return { ok: false, reason: "rate-limited" };
    if (sourceCount === 0 && this.sources.size >= this.policy.maxSources) {
      return { ok: false, reason: "capacity" };
    }
    this.sources.set(sourceKey, sourceCount + 1);

    const accountCount = this.accounts.get(login) ?? 0;
    if (accountCount >= this.policy.perAccount) return { ok: false, reason: "rate-limited" };
    if (accountCount === 0 && this.accounts.size >= this.policy.maxAccounts) {
      return { ok: false, reason: "capacity" };
    }
    this.accounts.set(login, accountCount + 1);
    return { ok: true };
  }

  private clock(): number {
    const time = this.now();
    if (!Number.isFinite(time) || time < 0) throw new Error("invalid-attempt-clock");
    return time;
  }
}
