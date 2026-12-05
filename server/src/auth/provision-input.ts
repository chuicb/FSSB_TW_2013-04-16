import { AccountError, validLogin, validPassword } from "./accounts.ts";

import { authPolicy } from "./policy.ts";

/** Read a single bounded JSON document from a pipe, never a password in argv or env.
 * A timeout also rejects a producer that never closes stdin. JS JSON strings cannot be wiped;
 * byte-buffer clearing below is best effort, not a promise of secure memory erasure.
 */
export async function readProvisionInput(
  input: ReadableStream<Uint8Array>,
  timeoutMs: number = authPolicy.provisionTimeoutMs,
): Promise<{
  login: string;
  password: Uint8Array;
}> {
  if (!Number.isSafeInteger(timeoutMs) || timeoutMs <= 0 || timeoutMs > 2_147_483_647) {
    throw new AccountError("invalid-provision-timeout");
  }
  const reader = input.getReader();
  const buffer = new Uint8Array(authPolicy.provisionInputBytes);
  let used = 0;
  let expired = false;
  const timer = setTimeout(() => {
    expired = true;
    void reader.cancel().catch(() => {});
  }, timeoutMs);
  try {
    while (true) {
      const chunk = await reader.read();
      if (expired) throw new AccountError("provision-input-timeout");
      if (chunk.done) break;
      if (chunk.value.length > authPolicy.provisionInputBytes - used)
        throw new AccountError("provision-input-too-large");
      buffer.set(chunk.value, used);
      used += chunk.value.length;
    }
    let parsed: unknown;
    try {
      parsed = JSON.parse(
        new TextDecoder("utf-8", { fatal: true }).decode(buffer.subarray(0, used)),
      );
    } catch {
      throw new AccountError("invalid-provision-input");
    }
    if (parsed === null || typeof parsed !== "object" || Array.isArray(parsed))
      throw new AccountError("invalid-provision-input");
    const record = parsed as Record<string, unknown>;
    if (
      Object.keys(record).sort().join(",") !== "login,password" ||
      typeof record.login !== "string" ||
      typeof record.password !== "string" ||
      !validLogin(record.login) ||
      record.password.length < 1 ||
      record.password.length > authPolicy.passwordMaxBytes ||
      /[^\x20-\x7e]/.test(record.password)
    )
      throw new AccountError("invalid-provision-input");
    const password = Uint8Array.from(record.password, (char) => char.charCodeAt(0));
    if (!validPassword(password)) throw new AccountError("invalid-provision-input");
    return { login: record.login, password };
  } catch (error) {
    if (error instanceof AccountError) throw error;
    throw new AccountError("invalid-provision-input");
  } finally {
    clearTimeout(timer);
    buffer.fill(0);
    // A producer may never settle its cancel promise; cleanup must not wait on it.
    void reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}
