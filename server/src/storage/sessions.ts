import type { Database } from "bun:sqlite";

/** Narrow transport-facing contract: the listener cannot read accounts or own the database. */
export interface SessionRepository {
  opened(id: string): void;
  ready(id: string): void;
  closed(id: string, reason: string): void;
}

export class SqliteSessions implements SessionRepository {
  constructor(private readonly db: Database) {}

  /** Only call once after acquiring ownership, before accepting connections. */
  recover(): void {
    this.db.transaction(() => {
      this.db
        .query(
          "UPDATE sessions SET closed_at = ?, close_reason = 'process-restarted' WHERE closed_at IS NULL",
        )
        .run(Date.now());
      this.prune();
    })();
  }

  opened(id: string): void {
    this.db.query("INSERT INTO sessions(id, opened_at) VALUES (?, ?)").run(id, Date.now());
  }

  ready(id: string): void {
    this.db
      .query("UPDATE sessions SET ready_at = ? WHERE id = ? AND closed_at IS NULL")
      .run(Date.now(), id);
  }

  closed(id: string, reason: string): void {
    this.db.transaction(() => {
      this.db
        .query(
          "UPDATE sessions SET closed_at = ?, close_reason = ? WHERE id = ? AND closed_at IS NULL",
        )
        .run(Date.now(), reason, id);
      this.prune();
    })();
  }

  private prune(): void {
    this.db.exec(`DELETE FROM sessions WHERE id IN (
      SELECT id FROM sessions WHERE closed_at IS NOT NULL
      ORDER BY closed_at DESC, id DESC LIMIT -1 OFFSET 10000
    )`);
  }
}
