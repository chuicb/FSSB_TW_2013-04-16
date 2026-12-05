import { authPolicy } from "./policy.ts";

/** Server-side account policy, not a reconstruction of the original account database. */
export interface Account {
  id: string;
  login: string;
}
export interface StoredAccount extends Account {
  passwordHash: string;
  enabled: boolean;
}
export interface AccountRepository {
  find(login: string): StoredAccount | null;
  insert(account: Account, passwordHash: string): boolean;
}

export class AccountError extends Error {
  readonly code: string;
  constructor(code: string) {
    super(code);
    this.code = code;
  }
}

export function validLogin(login: string): boolean {
  // Explicit MVP policy: case-sensitive ASCII, no trimming or Unicode normalization.
  return (
    login.length >= 1 && login.length <= authPolicy.loginMaxBytes && !/[^A-Za-z0-9_]/.test(login)
  );
}
export function validPassword(password: Uint8Array): boolean {
  return (
    password.length >= 1 &&
    password.length <= authPolicy.passwordMaxBytes &&
    password.every((byte) => byte >= 0x20 && byte <= 0x7e)
  );
}

/** Convert only the two reviewed UI fields. No UTF-8/Big5 guess and no trailing-NUL removal
 * from arbitrary strings. Bytes after the first NUL are ignored like the observed C usage.
 * The caller owns the returned password and should clear it after use.
 */
export function credentialsFromFields(
  account: Uint8Array,
  password: Uint8Array,
): {
  login: string;
  password: Uint8Array;
} {
  const accountEnd = account.indexOf(0);
  const passwordEnd = password.indexOf(0);
  if (account.length !== 41 || password.length !== 33 || accountEnd < 1 || passwordEnd < 1) {
    throw new AccountError("invalid-credentials");
  }
  const login = String.fromCharCode(...account.subarray(0, accountEnd));
  const secret = password.subarray(0, passwordEnd);
  if (!validLogin(login) || !validPassword(secret)) throw new AccountError("invalid-credentials");
  return { login, password: new Uint8Array(secret) };
}
