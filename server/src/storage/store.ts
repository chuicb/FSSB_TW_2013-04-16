import { Database } from "bun:sqlite";
import { SqliteAccounts } from "./accounts.ts";
import { migrate } from "./migrations.ts";
import { DatabaseOwnership } from "./ownership.ts";
import { SqliteSessions } from "./sessions.ts";

/** Composition root for one owned database. Repositories borrow it; only this class closes it. */
export class ServerStore {
  private readonly db: Database;
  private ownership: DatabaseOwnership | undefined;
  private disposed = false;
  readonly accounts: SqliteAccounts;
  readonly sessions: SqliteSessions;

  constructor(path: string) {
    this.db = new Database(path, { create: true, strict: true });
    try {
      this.ownership = new DatabaseOwnership(path);
      this.db.exec(
        "PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 3000; PRAGMA foreign_keys = ON;",
      );
      migrate(this.db);
      this.sessions = new SqliteSessions(this.db);
      this.accounts = new SqliteAccounts(this.db);
      this.sessions.recover();
    } catch (error) {
      this.close();
      throw error;
    }
  }

  close(): void {
    if (this.disposed) return;
    this.disposed = true;
    try {
      this.db.close();
    } finally {
      this.ownership?.close();
    }
  }
}
