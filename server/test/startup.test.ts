import { expect, test } from "bun:test";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createConnection } from "node:net";
import { ServerStore } from "../src/storage/store.ts";

test("startup announcement failure stops listener and releases storage before propagating", async () => {
  const directory = mkdtempSync(join(tmpdir(), "fssb-startup-"));
  const path = join(directory, "server.sqlite");
  const keys = ["SERVER_HOST", "SERVER_PORT", "SERVER_DB"] as const;
  const saved = keys.map((key) => process.env[key]);
  const log = console.log;
  const umask = process.umask();
  let port = 0;
  try {
    process.env.SERVER_HOST = "127.0.0.1";
    process.env.SERVER_PORT = "0";
    process.env.SERVER_DB = path;
    console.log = (text: unknown) => {
      const event = JSON.parse(String(text));
      if (event.event === "listening") {
        port = event.port;
        throw new Error("startup-log-failed");
      }
    };
    await expect(import("../src/main.ts")).rejects.toThrow("startup-log-failed");
    expect(port).toBeGreaterThan(0);
    const connected = await new Promise<boolean>((resolve, reject) => {
      const socket = createConnection({ host: "127.0.0.1", port });
      socket.setTimeout(1000, () => {
        socket.destroy();
        reject(new Error("socket-check-timeout"));
      });
      socket.once("connect", () => {
        socket.destroy();
        resolve(true);
      });
      socket.once("error", () => resolve(false));
    });
    expect(connected).toBe(false);
    const store = new ServerStore(path);
    try {
      expect(store.accounts.find("unused")).toBeNull();
    } finally {
      store.close();
    }
  } finally {
    console.log = log;
    process.umask(umask);
    keys.forEach((key, index) => {
      if (saved[index] === undefined) delete process.env[key];
      else process.env[key] = saved[index];
    });
    rmSync(directory, { recursive: true, force: true });
  }
});
