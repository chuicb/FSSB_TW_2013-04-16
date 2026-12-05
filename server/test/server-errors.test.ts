import { expect, test } from "bun:test";
import { startServer, type ServerEvent } from "../src/server.ts";
import type { SessionRepository } from "../src/storage/sessions.ts";
import { connect, until, type Client } from "./tcp-client.ts";

for (const failure of ["opened", "ready", "closed"] as const) {
  test(`repository failure at ${failure} cleans up sockets even when telemetry throws`, async () => {
    const calls: string[] = [];
    const events: ServerEvent[] = [];
    const fail = (operation: string) => {
      calls.push(operation);
      if (operation === failure) throw new Error("internal detail must not enter telemetry");
    };
    const repository: SessionRepository = {
      opened: () => fail("opened"),
      ready: () => fail("ready"),
      closed: () => fail("closed"),
    };
    const server = startServer({
      hostname: "127.0.0.1",
      port: 0,
      sessions: repository,
      log(event) {
        events.push(event);
        throw new Error("logging unavailable");
      },
    });
    let client: Client | undefined;
    try {
      client = await connect(server.port);
      if (failure !== "opened") {
        const coder = await client.handshake();
        if (failure === "closed") client.socket.write(coder.encodeFromClient(5002));
      }
      await until(() => client!.closed);
      expect(server.connections).toBe(0);
      expect(events.some((event) => event.event === "storage-error")).toBe(true);
      expect(JSON.stringify(events)).not.toContain("internal detail");
      if (failure !== "opened") expect(calls).toContain("closed");
      server.stop();
      server.stop();
    } finally {
      client?.socket.destroy();
      server.stop();
    }
  });
}

test("throwing optional telemetry does not change a successful handshake or shutdown", async () => {
  const calls: string[] = [];
  const server = startServer({
    hostname: "127.0.0.1",
    port: 0,
    sessions: {
      opened: () => {
        calls.push("opened");
      },
      ready: () => {
        calls.push("ready");
      },
      closed: () => {
        calls.push("closed");
      },
    },
    log() {
      throw new Error("sink offline");
    },
  });
  let client: Client | undefined;
  try {
    client = await connect(server.port);
    await client.handshake();
    await until(() => calls.includes("ready"));
    expect(server.connections).toBe(1);
    server.stop();
    await until(() => client!.closed);
    expect(server.connections).toBe(0);
    expect(calls).toEqual(["opened", "ready", "closed"]);
  } finally {
    client?.socket.destroy();
    server.stop();
  }
});
