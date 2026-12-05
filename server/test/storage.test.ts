import { expect, test } from "bun:test";
import { Database } from "bun:sqlite";
import { mkdtempSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { migrate, SCHEMA_VERSION } from "../src/storage/migrations.ts";
import { ServerStore } from "../src/storage/store.ts";

test("versioned migrations upgrade once and preserve data on repeated calls", () => {
  const db = new Database(":memory:");
  try {
    migrate(db);
    expect(db.query<{ user_version: number }, []>("PRAGMA user_version").get()!.user_version).toBe(
      SCHEMA_VERSION,
    );
    db.query("INSERT INTO sessions(id, opened_at) VALUES ('s', 1)").run();
    db.query(
      "INSERT INTO accounts(id, login, password_hash, created_at) VALUES ('a', 'User', 'test-fixture', 1)",
    ).run();
    migrate(db);
    expect(db.query<{ n: number }, []>("SELECT COUNT(*) AS n FROM accounts").get()!.n).toBe(1);
    expect(
      db.query<{ closed_at: number | null }, []>("SELECT closed_at FROM sessions").get()!.closed_at,
    ).toBeNull();
  } finally {
    db.close();
  }
});

test("failed migration rolls back all pending versions", () => {
  const db = new Database(":memory:");
  try {
    db.exec("CREATE TABLE accounts (unexpected TEXT)");
    expect(() => migrate(db)).toThrow();
    expect(db.query<{ user_version: number }, []>("PRAGMA user_version").get()!.user_version).toBe(
      0,
    );
    expect(db.query("SELECT name FROM sqlite_master WHERE name = 'sessions'").get()).toBeNull();
    expect(
      db.query("SELECT name FROM sqlite_master WHERE name = 'sessions_closed'").get(),
    ).toBeNull();
  } finally {
    db.close();
  }
});

test("migration failure does not recover sessions and releases ownership for repair", () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-migration-"));
  const path = join(directory, "server.sqlite");
  const db = new Database(path);
  try {
    db.exec(`CREATE TABLE sessions(id TEXT PRIMARY KEY, opened_at INTEGER NOT NULL,
      ready_at INTEGER, closed_at INTEGER, close_reason TEXT);
      CREATE TABLE accounts(unexpected TEXT);
      INSERT INTO sessions(id, opened_at) VALUES ('existing', 1);
      PRAGMA user_version = 1;`);
    expect(() => new ServerStore(path)).toThrow();
    expect(db.query<{ user_version: number }, []>("PRAGMA user_version").get()!.user_version).toBe(
      1,
    );
    expect(
      db.query<{ closed_at: number | null }, []>("SELECT closed_at FROM sessions").get()!.closed_at,
    ).toBeNull();
    db.exec("DROP TABLE accounts");
    const recovered = new ServerStore(path);
    try {
      expect(
        db.query<{ close_reason: string }, []>("SELECT close_reason FROM sessions").get()!
          .close_reason,
      ).toBe("process-restarted");
      expect(recovered.accounts.find("unknown")).toBeNull();
    } finally {
      recovered.close();
    }
  } finally {
    db.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("session repository operations never overwrite closed records", () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-session-store-"));
  const path = join(directory, "server.sqlite");
  const store = new ServerStore(path);
  const reader = new Database(path, { readonly: true });
  try {
    store.sessions.opened("one");
    store.sessions.closed("one", "original");
    store.sessions.ready("one");
    store.sessions.closed("one", "second");
    store.sessions.recover();
    const row = reader
      .query<
        { ready_at: number | null; close_reason: string },
        []
      >("SELECT ready_at, close_reason FROM sessions WHERE id = 'one'")
      .get()!;
    expect(row.ready_at).toBeNull();
    expect(row.close_reason).toBe("original");
    expect(store.accounts.find("one")).toBeNull();
  } finally {
    reader.close();
    store.close();
    store.close();
    rmSync(directory, { recursive: true, force: true });
  }
});
