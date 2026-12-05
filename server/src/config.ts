/** Server policy limits, not claims about the original client's behaviour. */
export const limits = {
  frameBytes: 0x8000,
  inputBytes: 0x10000,
  outputBytes: 0x10000,
  framesPerTurn: 64,
  framesPerSecond: 256,
  connections: 128,
  handshakeMs: 10_000,
  incompleteFrameMs: 10_000,
  idleMs: 120_000,
  keepaliveMs: 20_000,
  blockedWriteMs: 10_000,
} as const;

export interface Config {
  host: string;
  port: number;
  database: string;
}
export function configFromEnv(env: Record<string, string | undefined>): Config {
  const text = env.SERVER_PORT ?? "21000";
  if (!/^\d+$/.test(text) || Number(text) < 0 || Number(text) > 65535) {
    throw new Error("SERVER_PORT must be an integer from 0 to 65535 (0 chooses an available port)");
  }
  return {
    host: env.SERVER_HOST ?? "127.0.0.1",
    port: Number(text),
    database: env.SERVER_DB ?? "data/server.sqlite",
  };
}
