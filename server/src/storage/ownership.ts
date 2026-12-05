import { realpathSync, statSync } from "node:fs";
import { Database } from "bun:sqlite";

/**
 * One process owns a session database. A separate SQLite transaction provides an OS-backed
 * lock without holding the application's WAL transaction open. Process death releases it;
 * a leftover sidecar is harmless and must not be deleted while any owner is running.
 * All writers must use this guard. This is not a distributed/network-filesystem lease.
 */
export class DatabaseOwnership {
  private lock: Database | undefined;

  constructor(path: string) {
    if (path === ":memory:") return;
    const canonical = realpathSync(path);
    // Different hard-link paths would otherwise produce different sidecar paths.
    if (statSync(canonical).nlink !== 1) {
      throw new Error("Database hard links are not supported");
    }
    const lock = new Database(`${canonical}.owner.sqlite`, { create: true, strict: true });
    try {
      lock.exec("PRAGMA busy_timeout = 0; PRAGMA journal_mode = DELETE; BEGIN EXCLUSIVE;");
      this.lock = lock;
    } catch (error) {
      lock.close();
      if (error instanceof Error && "code" in error && error.code === "SQLITE_BUSY") {
        throw new Error("Database already owned by another server");
      }
      throw error;
    }
  }

  close(): void {
    if (!this.lock) return;
    const lock = this.lock;
    this.lock = undefined;
    try {
      lock.exec("ROLLBACK");
    } finally {
      lock.close();
    }
  }
}
