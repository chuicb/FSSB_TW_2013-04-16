import type { Database } from "bun:sqlite";

// Append migrations; never edit a version that has already been deployed.
const migrations = [
  `CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    opened_at INTEGER NOT NULL,
    ready_at INTEGER,
    closed_at INTEGER,
    close_reason TEXT
  );
  CREATE INDEX sessions_closed ON sessions(closed_at);`,
  `CREATE TABLE accounts (
    id TEXT PRIMARY KEY,
    login TEXT NOT NULL COLLATE BINARY UNIQUE,
    password_hash TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0, 1)),
    created_at INTEGER NOT NULL
  );`,
] as const;

export const SCHEMA_VERSION = migrations.length;

/** Caller must hold DatabaseOwnership. All pending versions commit or roll back together. */
export function migrate(db: Database): void {
  db.transaction(() => {
    const version = db.query<{ user_version: number }, []>("PRAGMA user_version").get()!
      .user_version;
    if (version > SCHEMA_VERSION) throw new Error("Database schema is newer than this server");
    if (version < 0) throw new Error("Invalid database schema version");
    for (let index = version; index < migrations.length; index++) {
      db.exec(migrations[index]!);
      // Only an internal migration index is interpolated, never caller input.
      db.exec(`PRAGMA user_version = ${index + 1}`);
    }
  })();
}
