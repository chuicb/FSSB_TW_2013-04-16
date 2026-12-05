import { expect, test } from "bun:test";
import { mkdtempSync, rmSync, symlinkSync, linkSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { Database } from "bun:sqlite";
import { ServerStore } from "../src/storage/store.ts";
import { startServer } from "../src/server.ts";
import { limits } from "../src/config.ts";
import { Client, connect, until } from "./tcp-client.ts";

const serverDirectory = fileURLToPath(new URL("../", import.meta.url));

function launch(database: string, port = 0) {
  return Bun.spawn([process.execPath, "src/main.ts"], {
    cwd: serverDirectory,
    env: {
      ...process.env,
      SERVER_HOST: "127.0.0.1",
      SERVER_PORT: String(port),
      SERVER_DB: database,
    },
    stdout: "pipe",
    stderr: "pipe",
  });
}
type Child = ReturnType<typeof launch>;

async function listening(child: Child): Promise<number> {
  const reader = child.stdout.getReader();
  let timer: ReturnType<typeof setTimeout> | undefined;
  const timedOut = new Promise<never>((_, reject) => {
    timer = setTimeout(() => reject(new Error("CLI startup timeout")), 3000);
  });
  try {
    const read = async () => {
      let text = "";
      while (!text.includes("\n")) {
        const chunk = await reader.read();
        if (chunk.done) throw new Error("CLI exited before listening");
        text += new TextDecoder().decode(chunk.value);
      }
      const event = JSON.parse(text.split("\n")[0]!);
      expect(event.event).toBe("listening");
      expect(event.scope).toBe("transport-only");
      expect(event.port).toBeGreaterThan(0);
      return event.port as number;
    };
    return await Promise.race([read(), timedOut]);
  } finally {
    clearTimeout(timer);
    reader.releaseLock();
  }
}

async function dispose(child: Child): Promise<void> {
  if (child.exitCode === null && child.signalCode === null) child.kill("SIGKILL");
  await child.exited;
}

for (const signal of ["SIGINT", "SIGTERM"] as const) {
  test(`CLI ${signal}: closes live sessions, flushes SQLite, releases ownership and exits cleanly`, async () => {
    const directory = mkdtempSync(join(tmpdir(), "fssb-cli-"));
    const path = join(directory, "nested", "server.sqlite");
    const child = launch(path);
    let client: Client | undefined;
    let reader: Database | undefined;
    try {
      client = await connect(await listening(child));
      await client.handshake();
      reader = new Database(path, { readonly: true });
      await until(
        () =>
          reader!
            .query<
              { n: number },
              []
            >("SELECT COUNT(*) AS n FROM sessions WHERE ready_at IS NOT NULL")
            .get()!.n === 1,
      );
      child.kill(signal);
      expect(await child.exited).toBe(0);
      await until(() => client!.closed);
      expect(
        reader.query<{ close_reason: string }, []>("SELECT close_reason FROM sessions").get()!
          .close_reason,
      ).toBe("server-shutdown");
      const reopened = new ServerStore(path);
      reopened.close();
      reopened.close(); // idempotent close, sidecar remains safe to reuse
    } finally {
      client?.socket.destroy();
      reader?.close();
      await dispose(child);
      rmSync(directory, { recursive: true, force: true });
    }
  });
}

test("second process cannot recover live sessions; SIGKILL releases OS lock for real recovery", async () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-owner-"));
  const path = join(directory, "server.sqlite");
  const owner = launch(path);
  let contender: Child | undefined;
  let client: Client | undefined;
  let reader: Database | undefined;
  try {
    client = await connect(await listening(owner));
    await client.handshake();
    reader = new Database(path, { readonly: true });
    await until(
      () =>
        reader!
          .query<{ n: number }, []>("SELECT COUNT(*) AS n FROM sessions WHERE ready_at IS NOT NULL")
          .get()!.n === 1,
    );
    contender = launch(path);
    expect(await contender.exited).not.toBe(0);
    expect(await new Response(contender.stderr).text()).toContain("Database already owned");
    expect(
      reader.query<{ closed_at: number | null }, []>("SELECT closed_at FROM sessions").get()!
        .closed_at,
    ).toBeNull();
    expect(client.closed).toBe(false);
    owner.kill("SIGKILL");
    await owner.exited;
    const recovered = new ServerStore(path);
    expect(
      reader.query<{ close_reason: string }, []>("SELECT close_reason FROM sessions").get()!
        .close_reason,
    ).toBe("process-restarted");
    recovered.close();
  } finally {
    client?.socket.destroy();
    reader?.close();
    if (contender) await dispose(contender);
    await dispose(owner);
    rmSync(directory, { recursive: true, force: true });
  }
});

test("failed bind releases database ownership", async () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-bind-"));
  const path = join(directory, "server.sqlite");
  const store = new ServerStore(":memory:");
  const listener = startServer({ hostname: "127.0.0.1", port: 0, sessions: store.sessions });
  const child = launch(path, listener.port);
  try {
    expect(await child.exited).not.toBe(0);
    const reclaimed = new ServerStore(path);
    reclaimed.close();
  } finally {
    await dispose(child);
    listener.stop();
    store.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("canonical ownership prevents symlink aliases; hard links are rejected", () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-alias-"));
  const path = join(directory, "server.sqlite");
  const owner = new ServerStore(path);
  try {
    owner.sessions.opened("still-live");
    symlinkSync(path, join(directory, "alias.sqlite"));
    expect(() => new ServerStore(join(directory, "alias.sqlite"))).toThrow("already owned");
    linkSync(path, join(directory, "hardlink.sqlite"));
    expect(() => new ServerStore(join(directory, "hardlink.sqlite"))).toThrow("hard links");
  } finally {
    owner.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("real TCP admission: 128 accepted, excess closed, released capacity is reusable", async () => {
  const store = new ServerStore(":memory:");
  const server = startServer({ hostname: "127.0.0.1", port: 0, sessions: store.sessions });
  const clients: Client[] = [];
  try {
    for (let i = 0; i < limits.connections; i++) clients.push(await connect(server.port));
    await until(() => server.connections === limits.connections);
    const excess = await connect(server.port);
    clients.push(excess);
    await until(() => excess.closed);
    expect(server.connections).toBe(limits.connections);
    clients[0]!.socket.destroy();
    await until(() => server.connections === limits.connections - 1);
    const replacement = await connect(server.port);
    clients.push(replacement);
    await replacement.handshake();
    expect(server.connections).toBe(limits.connections);
    server.stop();
    await until(() => clients.every((client) => client.closed));
    expect(server.connections).toBe(0);
  } finally {
    for (const client of clients) client.socket.destroy();
    server.stop();
    store.close();
  }
});
