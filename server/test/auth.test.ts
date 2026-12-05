import { expect, test } from "bun:test";
import { mkdtempSync, rmSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Database } from "bun:sqlite";
import { ServerStore } from "../src/storage/store.ts";
import { AuthenticationService } from "../src/auth/service.ts";
import type { PasswordHasher } from "../src/auth/password.ts";
import {
  credentialsFromFields,
  validLogin,
  validPassword,
  type StoredAccount,
  type AccountRepository,
} from "../src/auth/accounts.ts";
import { readProvisionInput } from "../src/auth/provision-input.ts";

const bytes = (text: string) => new TextEncoder().encode(text);
const stream = (text: string) => new Blob([text]).stream();
const bad = { ok: false, reason: "invalid-credentials" } as const;

// Test-only in-memory repository and controlled hash timing. Production always uses Argon2id.
class MemoryAccounts implements AccountRepository {
  row: StoredAccount | null = null;
  find() {
    return this.row;
  }
  insert(account: { id: string; login: string }, passwordHash: string) {
    if (this.row) return false;
    this.row = { ...account, passwordHash, enabled: true };
    return true;
  }
}

test("Argon2id provisioning and verification survive restart; SQLite contains no plaintext password", async () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-auth-"));
  const path = join(directory, "server.sqlite");
  const secret = bytes("test-only-UniqueSecret32!");
  let store = new ServerStore(path);
  try {
    let auth = await AuthenticationService.create(store.accounts);
    const account = await auth.provision("Alice_1", secret);
    const stored = store.accounts.find("Alice_1")!;
    expect(stored.passwordHash.startsWith("$argon2id$")).toBe(true);
    expect(stored.passwordHash).toContain("m=19456,t=2");
    expect(await Bun.password.verify(secret, stored.passwordHash)).toBe(true);
    expect(await auth.authenticate("Alice_1", secret)).toEqual({ ok: true, account });
    expect(await auth.authenticate("Alice_1", bytes("wrong"))).toEqual(bad);
    expect(await auth.authenticate("alice_1", secret)).toEqual(bad); // case-sensitive policy
    expect(await auth.authenticate("missing", secret)).toEqual(bad);
    store.accounts.setEnabled(account.id, false);
    expect(await auth.authenticate("Alice_1", secret)).toEqual(bad);
    store.accounts.setEnabled(account.id, true);
    await expect(auth.provision("Alice_1", bytes("different"))).rejects.toThrow("account-exists");
    store.close();
    expect(readFileSync(path).includes(Buffer.from(secret))).toBe(false);
    store = new ServerStore(path);
    auth = await AuthenticationService.create(store.accounts);
    expect(await auth.authenticate("Alice_1", secret)).toEqual({ ok: true, account });
    expect(secret).toEqual(bytes("test-only-UniqueSecret32!")); // caller buffer not mutated
  } finally {
    secret.fill(0);
    store.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("concurrent provisioning enforces one case-sensitive unique login without overwriting a hash", async () => {
  const store = new ServerStore(":memory:");
  try {
    const auth = await AuthenticationService.create(store.accounts);
    const results = await Promise.allSettled([
      auth.provision("Same", bytes("one")),
      auth.provision("Same", bytes("two")),
    ]);
    expect(results.filter((r) => r.status === "fulfilled").length).toBe(1);
    expect(results.filter((r) => r.status === "rejected").length).toBe(1);
    const matches = await Promise.all([
      auth.authenticate("Same", bytes("one")),
      auth.authenticate("Same", bytes("two")),
    ]);
    expect(matches.filter((r) => r.ok).length).toBe(1);
    await auth.provision("same", bytes("three"));
    expect(store.accounts.find("same")!.id).not.toBe(store.accounts.find("Same")!.id);
  } finally {
    store.close();
  }
});

test("bounded verification rejects excess work, snapshots caller bytes, clears owned copies, and rechecks disable", async () => {
  const accounts = new MemoryAccounts();
  accounts.row = { id: "test-id", login: "user", passwordHash: "test-hash", enabled: true };
  let release!: (value: boolean) => void;
  let captured: Uint8Array | undefined;
  const hasher: PasswordHasher = {
    hash: async () => "dummy",
    verify: (password) => {
      captured = password;
      return new Promise((resolve) => {
        release = resolve;
      });
    },
  };
  const auth = await AuthenticationService.create(accounts, { hasher, concurrency: 1 });
  const original = bytes("secret");
  const inFlight = auth.authenticate("user", original);
  original.fill(0);
  expect(captured).toEqual(bytes("secret"));
  expect(await auth.authenticate("user", bytes("secret"))).toEqual({ ok: false, reason: "busy" });
  await expect(auth.provision("another", bytes("secret"))).rejects.toThrow("auth-busy");
  accounts.row.enabled = false;
  release(true);
  expect(await inFlight).toEqual(bad);
  expect(captured!.every((byte) => byte === 0)).toBe(true);
  const again = auth.authenticate("user", bytes("secret"));
  release(false);
  expect(await again).toEqual(bad); // slot released
});

test("unknown and disabled accounts use dummy verification; changed hash or repository errors fail closed", async () => {
  const accounts = new MemoryAccounts();
  const seen: string[] = [];
  const hasher: PasswordHasher = {
    hash: async () => "dummy-hash",
    verify: async (_, hash) => {
      seen.push(hash);
      return true;
    },
  };
  const auth = await AuthenticationService.create(accounts, { hasher });
  expect(await auth.authenticate("unknown", bytes("secret"))).toEqual(bad);
  accounts.row = { id: "1", login: "user", passwordHash: "real", enabled: false };
  expect(await auth.authenticate("user", bytes("secret"))).toEqual(bad);
  expect(seen).toEqual(["dummy-hash", "dummy-hash"]);
  accounts.row.enabled = true;
  hasher.verify = async () => {
    accounts.row = { ...accounts.row!, passwordHash: "changed" };
    return true;
  };
  expect(await auth.authenticate("user", bytes("secret"))).toEqual(bad);
  hasher.verify = async () => {
    throw new Error("secret must not escape");
  };
  expect(await auth.authenticate("user", bytes("secret"))).toEqual({
    ok: false,
    reason: "unavailable",
  });
  const closedStore = new ServerStore(":memory:");
  const closedAuth = await AuthenticationService.create(closedStore.accounts, { hasher });
  closedStore.close();
  expect(await closedAuth.authenticate("user", bytes("secret"))).toEqual({
    ok: false,
    reason: "unavailable",
  });
});

test("credential field policy requires fixed widths/NUL and rejects unsupported encodings without truncation", () => {
  const account = Buffer.alloc(41, 0xa7),
    password = Buffer.alloc(33, 0xa8);
  account.set(bytes("User_1\0"));
  password.set(bytes("pass word\0"));
  const decoded = credentialsFromFields(account, password);
  expect(decoded.login).toBe("User_1");
  expect(decoded.password).toEqual(bytes("pass word"));
  password.fill(0);
  expect(decoded.password).toEqual(bytes("pass word"));
  for (const login of ["", "a".repeat(41), "a\n", "a b", "帳號", "a' OR 1=1--", "a\0b"])
    expect(validLogin(login)).toBe(false);
  for (const secret of [
    new Uint8Array(),
    new Uint8Array(33).fill(65),
    Uint8Array.of(0),
    Uint8Array.of(0x80),
  ])
    expect(validPassword(secret)).toBe(false);
  expect(validLogin("A".repeat(40))).toBe(true);
  expect(validPassword(new Uint8Array(32).fill(65))).toBe(true);
  for (const [a, p] of [
    [new Uint8Array(40), new Uint8Array(33)],
    [new Uint8Array(41).fill(65), new Uint8Array(33)],
    [new Uint8Array(41), new Uint8Array(33)],
  ]) {
    expect(() => credentialsFromFields(a!, p!)).toThrow("invalid-credentials");
  }
});

test("admin input is bounded, times out, rejects extra fields and never echoes secrets in errors", async () => {
  const input = await readProvisionInput(
    stream(JSON.stringify({ login: "admin_1", password: "test-only" })),
  );
  expect(input.login).toBe("admin_1");
  expect(input.password).toEqual(bytes("test-only"));
  for (const text of [
    "not-json-test-only-secret",
    "null",
    "[]",
    '{"login":"x"}',
    '{"login":"x","password":"secret","role":"admin"}',
    '{"login":"x","password":"密碼"}',
  ]) {
    await expect(readProvisionInput(stream(text))).rejects.toThrow("invalid-provision-input");
  }
  await expect(readProvisionInput(stream("a".repeat(1025)))).rejects.toThrow(
    "provision-input-too-large",
  );
  await expect(readProvisionInput(new ReadableStream({ start() {} }), 10)).rejects.toThrow(
    "provision-input-timeout",
  );
});

test("schema v1 upgrades atomically to v2 without losing session data", () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-schema-")),
    path = join(directory, "db.sqlite");
  const old = new Database(path);
  old.exec(
    "CREATE TABLE sessions(id TEXT PRIMARY KEY, opened_at INTEGER NOT NULL, ready_at INTEGER, closed_at INTEGER, close_reason TEXT); PRAGMA user_version=1;",
  );
  old
    .query(
      "INSERT INTO sessions(id, opened_at, closed_at, close_reason) VALUES ('old', 1, 2, 'peer-closed')",
    )
    .run();
  old.close();
  const store = new ServerStore(path);
  try {
    const inspect = new Database(path, { readonly: true });
    expect(
      inspect.query<{ user_version: number }, []>("PRAGMA user_version").get()!.user_version,
    ).toBe(2);
    expect(
      inspect
        .query<{ close_reason: string }, []>("SELECT close_reason FROM sessions WHERE id='old'")
        .get()!.close_reason,
    ).toBe("peer-closed");
    expect(store.accounts.find("unknown")).toBeNull();
    inspect.close();
  } finally {
    store.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("cancelled verification returns promptly but retains hash budget and owned bytes until settlement", async () => {
  const accounts = new MemoryAccounts();
  accounts.row = { id: "1", login: "user", passwordHash: "real", enabled: true };
  let release!: (value: boolean) => void;
  let captured!: Uint8Array;
  let calls = 0;
  const hasher: PasswordHasher = {
    hash: async () => "dummy",
    verify: (secret) => {
      calls++;
      captured = secret;
      return new Promise((resolve) => {
        release = resolve;
      });
    },
  };
  const auth = await AuthenticationService.create(accounts, { hasher, concurrency: 1 });
  const controller = new AbortController();
  const original = bytes("secret");
  const pending = auth.authenticate("user", original, controller.signal);
  controller.abort(new Error("private cancellation reason"));
  expect(await pending).toEqual({ ok: false, reason: "cancelled" });
  expect(captured).toEqual(original); // native operation may still read its input
  expect(await auth.authenticate("user", original)).toEqual({ ok: false, reason: "busy" });
  await expect(auth.provision("other", original)).rejects.toThrow("auth-busy");
  let reads = 0;
  accounts.find = () => {
    reads++;
    throw new Error("closed repository");
  };
  release(true);
  await Promise.resolve();
  expect(reads).toBe(0);
  expect(captured.every((byte) => byte === 0)).toBe(true);
  expect(original).toEqual(bytes("secret"));
  expect(await auth.authenticate("user", original)).toEqual({ ok: false, reason: "unavailable" });
  expect(calls).toBe(1);
});

test("pre-aborted verification performs no repository or hash work", async () => {
  const accounts = new MemoryAccounts();
  accounts.find = () => {
    throw new Error("must not read");
  };
  let calls = 0;
  const auth = await AuthenticationService.create(accounts, {
    hasher: {
      hash: async () => "dummy",
      verify: async () => {
        calls++;
        return true;
      },
    },
  });
  const controller = new AbortController();
  controller.abort();
  expect(await auth.authenticate("user", bytes("secret"), controller.signal)).toEqual({
    ok: false,
    reason: "cancelled",
  });
  expect(calls).toBe(0);
});

test("late hash rejection after cancellation is consumed and releases the slot", async () => {
  const accounts = new MemoryAccounts();
  let reject!: (reason: Error) => void;
  let captured!: Uint8Array;
  const hasher: PasswordHasher = {
    hash: async () => "dummy",
    verify: (secret) => {
      captured = secret;
      return new Promise((_, fail) => {
        reject = fail;
      });
    },
  };
  const auth = await AuthenticationService.create(accounts, { hasher, concurrency: 1 });
  const controller = new AbortController();
  const pending = auth.authenticate("user", bytes("secret"), controller.signal);
  controller.abort();
  expect(await pending).toEqual({ ok: false, reason: "cancelled" });
  reject(new Error("private hash failure"));
  await Promise.resolve();
  expect(captured.every((byte) => byte === 0)).toBe(true);
  hasher.verify = async () => false;
  expect(await auth.authenticate("user", bytes("secret"))).toEqual(bad);
});

test("verification snapshots mutable repository identity and hash before awaiting", async () => {
  for (const field of ["id", "passwordHash"] as const) {
    const accounts = new MemoryAccounts();
    accounts.row = { id: "1", login: "user", passwordHash: "real", enabled: true };
    const auth = await AuthenticationService.create(accounts, {
      hasher: {
        hash: async () => "dummy",
        verify: async () => {
          accounts.row![field] = "changed";
          return true;
        },
      },
    });
    expect(await auth.authenticate("user", bytes("secret"))).toEqual(bad);
  }
});

test("caller deadline cancels waiting; completed authentication remains a normal result", async () => {
  const accounts = new MemoryAccounts();
  accounts.row = { id: "1", login: "user", passwordHash: "real", enabled: true };
  let release!: (value: boolean) => void;
  const hasher: PasswordHasher = {
    hash: async () => "dummy",
    verify: () =>
      new Promise((resolve) => {
        release = resolve;
      }),
  };
  const auth = await AuthenticationService.create(accounts, { hasher, concurrency: 1 });
  // Explicit timer keeps the test alive; production callers own deadline policy too.
  const deadline = new AbortController();
  const timer = setTimeout(() => deadline.abort(), 10);
  try {
    expect(await auth.authenticate("user", bytes("secret"), deadline.signal)).toEqual({
      ok: false,
      reason: "cancelled",
    });
  } finally {
    clearTimeout(timer);
    release(true);
  }
  await Promise.resolve();
  hasher.verify = async () => true;
  const controller = new AbortController();
  const result = await auth.authenticate("user", bytes("secret"), controller.signal);
  controller.abort();
  expect(result).toEqual({ ok: true, account: { id: "1", login: "user" } });
});
