import { mkdirSync } from "node:fs";
import { dirname } from "node:path";
import { AccountError } from "../src/auth/accounts.ts";
import { readProvisionInput } from "../src/auth/provision-input.ts";
import { AuthenticationService } from "../src/auth/service.ts";
import { ServerStore } from "../src/storage/store.ts";

let store: ServerStore | undefined;
let password: Uint8Array | undefined;
try {
  if (Bun.version !== "1.4.5") throw new AccountError("requires-bun-1.4.5");
  if (process.argv.length !== 2 || process.stdin.isTTY)
    throw new AccountError("expected-json-stdin-no-arguments");
  process.umask(0o077);
  const input = await readProvisionInput(Bun.stdin.stream());
  password = input.password;
  const path = process.env.SERVER_DB ?? "data/server.sqlite";
  if (path === ":memory:") throw new AccountError("provision-requires-persistent-database");
  mkdirSync(dirname(path), { recursive: true });
  store = new ServerStore(path); // Refuses a DB owned by a running server: provision offline.
  const auth = await AuthenticationService.create(store.accounts);
  const account = await auth.provision(input.login, password);
  console.log(JSON.stringify({ event: "account-created", id: account.id }));
} catch (error) {
  console.error(
    JSON.stringify({
      event: "provision-failed",
      reason: error instanceof AccountError ? error.code : "storage-unavailable",
    }),
  );
  process.exitCode = 1;
} finally {
  password?.fill(0);
  store?.close();
}
