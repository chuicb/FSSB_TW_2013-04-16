import { expect, test } from "bun:test";
import { mkdtempSync, rmSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { ServerStore } from "../src/storage/store.ts";
import { AuthenticationService } from "../src/auth/service.ts";

const directory = fileURLToPath(new URL("../", import.meta.url));
async function provision(path: string, input: string, args: string[] = []) {
  const child = Bun.spawn([process.execPath, "scripts/create-account.ts", ...args], {
    cwd: directory,
    env: { ...process.env, SERVER_DB: path },
    stdin: "pipe",
    stdout: "pipe",
    stderr: "pipe",
  });
  child.stdin.write(input);
  child.stdin.end();
  const [code, stdout, stderr] = await Promise.all([
    child.exited,
    new Response(child.stdout).text(),
    new Response(child.stderr).text(),
  ]);
  return { code, stdout, stderr };
}

test("administrator CLI provisions only via stdin, emits no password/hash, and never overwrites duplicates", async () => {
  const temp = mkdtempSync(join(tmpdir(), "fssb-admin-"));
  const path = join(temp, "nested", "db.sqlite");
  const input = JSON.stringify({ login: "AdminTest", password: "synthetic-only-secret" });
  try {
    const result = await provision(path, input);
    expect(result.code).toBe(0);
    expect(result.stderr).toBe("");
    const event = JSON.parse(result.stdout);
    expect(event.event).toBe("account-created");
    expect(Object.keys(event).sort()).toEqual(["event", "id"]);
    expect(result.stdout).not.toContain("synthetic-only-secret");
    expect(result.stdout).not.toContain("$argon2");
    expect(statSync(path).mode & 0o077).toBe(0);
    const duplicate = await provision(path, input);
    expect(duplicate.code).toBe(1);
    expect(JSON.parse(duplicate.stderr).reason).toBe("account-exists");
    const store = new ServerStore(path);
    try {
      const auth = await AuthenticationService.create(store.accounts);
      expect(
        await auth.authenticate("AdminTest", new TextEncoder().encode("synthetic-only-secret")),
      ).toEqual({ ok: true, account: { id: event.id, login: "AdminTest" } });
      const locked = await provision(path, JSON.stringify({ login: "Other", password: "test" }));
      expect(locked.code).toBe(1);
      expect(JSON.parse(locked.stderr).reason).toBe("storage-unavailable");
      expect(store.accounts.find("Other")).toBeNull();
    } finally {
      store.close();
    }
    const invalid = await provision(path, '{"password":"do-not-echo-this"}');
    expect(invalid.code).toBe(1);
    expect(invalid.stderr).not.toContain("do-not-echo-this");
    const argv = await provision(path, input, ["test-only-secret-in-argv"]);
    expect(argv.code).toBe(1);
    expect(argv.stderr).not.toContain("test-only-secret-in-argv");
    const memory = await provision(":memory:", input);
    expect(memory.code).toBe(1);
    expect(JSON.parse(memory.stderr).reason).toBe("provision-requires-persistent-database");
  } finally {
    rmSync(temp, { recursive: true, force: true });
  }
});
