import { authPolicy } from "./policy.ts";
import type { Admission, AttemptLimiter } from "./attempt-limiter.ts";
import type { Authentication, AuthenticationService } from "./service.ts";

export type LoginResult =
  | Authentication
  | Exclude<Admission, { ok: true }>
  | { ok: false; reason: "closed" | "pending" | "timeout" };

/** One per connection; auth and limiter must be shared across the whole server.
 * Not a wire handler: it neither authenticates a Session nor emits a login response.
 */
export class LoginAttempt {
  private closed = false;
  private pending: AbortController | undefined;

  constructor(
    private readonly source: string,
    private readonly auth: Pick<AuthenticationService, "authenticate">,
    private readonly limiter: Pick<AttemptLimiter, "take">,
    private readonly timeoutMs: number = authPolicy.loginTimeoutMs,
  ) {
    if (!Number.isInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > authPolicy.maxLoginTimeoutMs) {
      throw new Error("invalid-login-timeout");
    }
  }

  /** Irreversible; call on connection shutdown, before closing shared storage. */
  close(): void {
    this.closed = true;
    this.pending?.abort();
  }

  async authenticate(login: string, password: Uint8Array): Promise<LoginResult> {
    if (this.closed) return { ok: false, reason: "closed" };
    if (this.pending) return { ok: false, reason: "pending" };
    const controller = new AbortController();
    this.pending = controller;
    const deadline = performance.now() + this.timeoutMs;
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);
    try {
      const admission = this.limiter.take(this.source, login);
      if (!admission.ok) return admission;
      const result = await this.auth.authenticate(login, password, controller.signal);
      // Check again after await: close can happen after the backend resolved but before us.
      if (this.closed) return { ok: false, reason: "closed" };
      // A delayed timer must not allow an already-expired successful result.
      if (controller.signal.aborted || performance.now() >= deadline) {
        return { ok: false, reason: "timeout" };
      }
      return result;
    } catch {
      return { ok: false, reason: this.closed ? "closed" : "unavailable" };
    } finally {
      clearTimeout(timer);
      this.pending = undefined;
    }
  }
}
