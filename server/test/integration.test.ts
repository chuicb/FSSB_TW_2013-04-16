import { expect, test } from "bun:test";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Database } from "bun:sqlite";
import { startServer } from "../src/server.ts";
import { ServerStore } from "../src/storage/store.ts";
import { Client, connect, until } from "./tcp-client.ts";

test("actual TCP: independent sessions, corrupt peer isolation, SQLite close reasons, shutdown", async () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-test-"));
  const path = join(directory, "test.sqlite");
  const store = new ServerStore(path);
  const reader = new Database(path, { readonly: true });
  const server = startServer({ hostname: "127.0.0.1", port: 0, sessions: store.sessions });
  const clients: Client[] = [];
  try {
    const a = await connect(server.port),
      b = await connect(server.port);
    clients.push(a, b);
    const [ca, cb] = await Promise.all([a.handshake(), b.handshake()]);
    const count = () =>
      reader
        .query<{ n: number }, []>("SELECT COUNT(*) AS n FROM sessions WHERE ready_at IS NOT NULL")
        .get()!.n;
    await until(() => count() === 2);
    expect(server.connections).toBe(2);
    b.socket.write(Buffer.concat([cb.encodeFromClient(20000), cb.encodeFromClient(20000)]));
    const corrupt = ca.encodeFromClient(20000);
    corrupt[0] = corrupt[0]! ^ 1;
    const closed = new Promise<void>((resolve) => a.socket.once("close", () => resolve()));
    a.socket.write(corrupt);
    await closed;
    await until(() => server.connections === 1);
    expect(
      reader
        .query<
          { close_reason: string },
          []
        >("SELECT close_reason FROM sessions WHERE closed_at IS NOT NULL")
        .get()!.close_reason,
    ).toBe("invalid-coded-frame");
    // Reaching unsupported-opcode proves the surviving peer's preceding coded frames decoded.
    b.socket.write(cb.encodeFromClient(20000));
    const rejected = new Promise<void>((resolve) => b.socket.once("close", () => resolve()));
    b.socket.write(cb.encodeFromClient(5002));
    await rejected;
    const c = await connect(server.port);
    clients.push(c);
    await c.handshake();
    await until(() => count() === 3);
    const shut = new Promise<void>((resolve) => c.socket.once("close", () => resolve()));
    server.stop();
    server.stop();
    await shut;
    expect(server.connections).toBe(0);
    const reasons = reader
      .query<{ close_reason: string }, []>(
        "SELECT close_reason FROM sessions ORDER BY close_reason",
      )
      .all()
      .map((r) => r.close_reason);
    expect(reasons).toEqual(["invalid-coded-frame", "server-shutdown", "unsupported-opcode"]);
  } finally {
    for (const client of clients) client.socket.destroy();
    server.stop();
    reader.close();
    store.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("SQLite migrations, restart recovery, retention and newer schema refusal", () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-db-")),
    path = join(directory, "test.sqlite");
  try {
    const store = new ServerStore(path);
    store.sessions.opened("unfinished");
    store.close();
    const reopened = new ServerStore(path);
    reopened.sessions.opened("finished");
    reopened.sessions.ready("finished");
    reopened.sessions.closed("finished", "peer-ended");
    reopened.close();
    const reader = new Database(path);
    expect(
      reader
        .query<
          { close_reason: string },
          []
        >("SELECT close_reason FROM sessions WHERE id = 'unfinished'")
        .get()!.close_reason,
    ).toBe("process-restarted");
    const insert = reader.query("INSERT INTO sessions(id, opened_at, closed_at) VALUES (?, 0, 1)");
    reader.transaction(() => {
      for (let i = 0; i < 10010; i++) insert.run(`old-${i}`);
    })();
    reader.close();
    const pruned = new ServerStore(path);
    pruned.close();
    const check = new Database(path);
    expect(check.query<{ n: number }, []>("SELECT COUNT(*) AS n FROM sessions").get()!.n).toBe(
      10000,
    );
    check.exec("PRAGMA user_version = 3");
    check.close();
    expect(() => new ServerStore(path)).toThrow("newer");
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
