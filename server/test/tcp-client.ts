import { expect } from "bun:test";
import { createConnection, type Socket } from "node:net";
import { once } from "node:events";
import { Coder, plainFrame, parseKeyRequest } from "../../.rev/ref/codec.ts";

/** Bounded test-side byte collector: deterministic waits, no assumptions about TCP chunk sizes. */
export class Client {
  private buffer = Buffer.alloc(0);
  private changed: (() => void) | undefined;
  private ended = false;
  constructor(readonly socket: Socket) {
    socket.on("data", (bytes) => {
      this.buffer = Buffer.concat([
        this.buffer,
        typeof bytes === "string" ? Buffer.from(bytes) : bytes,
      ]);
      this.changed?.();
    });
    socket.on("close", () => {
      this.ended = true;
      this.changed?.();
    });
    socket.on("error", () => {
      this.ended = true;
      this.changed?.();
    });
  }
  get closed(): boolean {
    return this.ended;
  }

  async read(length: number): Promise<Buffer> {
    await new Promise<void>((resolve, reject) => {
      const finish = (error?: Error) => {
        clearTimeout(timer);
        this.changed = undefined;
        error ? reject(error) : resolve();
      };
      const timer = setTimeout(() => finish(new Error("test read timeout")), 2000);
      this.changed = () => {
        if (this.buffer.length >= length) finish();
        else if (this.ended) finish(new Error("peer closed before complete frame"));
      };
      this.changed();
    });
    const data = this.buffer.subarray(0, length);
    this.buffer = this.buffer.subarray(length);
    return data;
  }
  async handshake(): Promise<Coder> {
    for (const byte of plainFrame(10)) this.socket.write(Buffer.from([byte]));
    const keyreq = await this.read(24);
    expect(keyreq.readUInt16LE(4)).toBe(11);
    expect(keyreq.readUInt16LE(6)).toBe(16);
    const { skey, ckey } = parseKeyRequest(keyreq.subarray(8));
    const coder = new Coder(skey, ckey);
    this.socket.write(coder.encodeFromClient(12));
    return coder;
  }
}
export async function connect(port: number): Promise<Client> {
  const socket = createConnection({ host: "127.0.0.1", port });
  const client = new Client(socket);
  await once(socket, "connect");
  return client;
}
export async function until(predicate: () => boolean): Promise<void> {
  const start = performance.now();
  while (!predicate()) {
    if (performance.now() - start > 2000) throw new Error("test condition timeout");
    await Bun.sleep(2);
  }
}
