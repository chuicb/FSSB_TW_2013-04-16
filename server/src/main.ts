import { mkdirSync } from "node:fs";
import { dirname } from "node:path";
import { configFromEnv } from "./config.ts";
import { startServer } from "./server.ts";
import { ServerStore } from "./storage/store.ts";

if (Bun.version !== "1.4.5") throw new Error(`Requires Bun 1.4.5; found ${Bun.version}`);
process.umask(0o077); // New DB/sidecar files are private to the service user.
const config = configFromEnv(process.env);
if (config.database !== ":memory:") mkdirSync(dirname(config.database), { recursive: true });
const store = new ServerStore(config.database);
let server: ReturnType<typeof startServer> | undefined;
const shutdown = () => {
  try {
    server?.stop();
  } finally {
    store.close();
  }
};
try {
  server = startServer({
    hostname: config.host,
    port: config.port,
    sessions: store.sessions,
    log: (event) => console.log(JSON.stringify({ time: new Date().toISOString(), ...event })),
  });
  console.log(
    JSON.stringify({
      event: "listening",
      host: config.host,
      port: server.port,
      scope: "transport-only",
    }),
  );
  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);
} catch (error) {
  shutdown();
  throw error;
}
