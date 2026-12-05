import type { Database } from "bun:sqlite";
import type { Account, AccountRepository, StoredAccount } from "../auth/accounts.ts";

/** Uses the same owned database and lifecycle as ServerStore; does not open a second owner. */
export class SqliteAccounts implements AccountRepository {
  constructor(private readonly db: Database) {}

  find(login: string): StoredAccount | null {
    const row = this.db
      .query<
        {
          id: string;
          login: string;
          password_hash: string;
          enabled: number;
        },
        [string]
      >("SELECT id, login, password_hash, enabled FROM accounts WHERE login = ?")
      .get(login);
    return row
      ? {
          id: row.id,
          login: row.login,
          passwordHash: row.password_hash,
          enabled: row.enabled === 1,
        }
      : null;
  }
  insert(account: Account, passwordHash: string): boolean {
    const result = this.db
      .query(
        `
      INSERT INTO accounts(id, login, password_hash, created_at)
      VALUES (?, ?, ?, ?) ON CONFLICT(login) DO NOTHING
    `,
      )
      .run(account.id, account.login, passwordHash, Date.now());
    return result.changes === 1;
  }
  setEnabled(id: string, enabled: boolean): boolean {
    return (
      this.db.query("UPDATE accounts SET enabled = ? WHERE id = ?").run(enabled ? 1 : 0, id)
        .changes === 1
    );
  }
}
