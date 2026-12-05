import { fileURLToPath } from "node:url";

// Do not silently substitute another compiler for the requested TypeScript 7.1.
const compiler = Bun.which("tsc");
if (!compiler) {
  throw new Error("需要 TypeScript 7.1.x；指定編譯器尚未安裝，型別檢查未完成。詳見 README。");
}
const probe = Bun.spawn([compiler, "--version"], { stdout: "pipe", stderr: "ignore" });
const [version, exitCode] = await Promise.all([new Response(probe.stdout).text(), probe.exited]);
if (exitCode !== 0 || !/^Version 7\.1\./.test(version.trim())) {
  throw new Error("需要可執行的 TypeScript 7.1.x；不會自動改用其他版本。");
}
const project = fileURLToPath(new URL("../tsconfig.json", import.meta.url));
process.exit(
  await Bun.spawn([compiler, "--project", project], {
    stdout: "inherit",
    stderr: "inherit",
  }).exited,
);
