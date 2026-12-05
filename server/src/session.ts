import { limits } from "./config.ts";
import {
  decodePlain,
  keyRequest,
  plainLength,
  ServerCodec,
  type Packet,
} from "./protocol/codec.ts";
import { ProtocolError, requireProtocol } from "./protocol/error.ts";
import { FrameBuffer } from "./transport/frame-buffer.ts";
import { SendQueue } from "./transport/send-queue.ts";

export type SessionState = "hello" | "key-reply" | "ready" | "closed";
export interface SessionIO {
  write(bytes: Uint8Array): number;
  close(): void;
  event(event: "ready" | "closed", reason?: string): void;
}
export interface SessionOptions {
  now?: () => number;
  keys?: () => [number, number];
}
const randomKeys = (): [number, number] => {
  const keys = crypto.getRandomValues(new Uint32Array(2));
  return [keys[0]!, keys[1]!];
};

/** Serial synchronous protocol state machine. No business opcodes are enabled yet. */
export class Session {
  private currentState: SessionState = "hello";
  get state(): SessionState {
    return this.currentState;
  }
  private codec: ServerCodec | undefined;
  private readonly input = new FrameBuffer(limits.inputBytes);
  private readonly output: SendQueue;
  private readonly now: () => number;
  private readonly keys: () => [number, number];
  private readonly openedAt: number;
  private lastFrameAt: number;
  private lastSentAt: number;
  private partialSince: number | undefined;
  private blockedSince: number | undefined;
  private rateStart: number;
  private frames = 0;
  private continuation: ReturnType<typeof setImmediate> | undefined;

  constructor(
    private readonly io: SessionIO,
    options: SessionOptions = {},
  ) {
    this.now = options.now ?? (() => performance.now());
    this.keys = options.keys ?? randomKeys;
    this.openedAt = this.lastFrameAt = this.lastSentAt = this.rateStart = this.now();
    this.output = new SendQueue(limits.outputBytes, (bytes) => io.write(bytes));
  }
  receive(chunk: Uint8Array): void {
    this.guard(() => {
      if (!this.input.length && chunk.length) this.partialSince = this.now();
      this.input.append(chunk);
      if (!this.continuation) this.pump();
    });
  }
  drain(): void {
    this.guard(() => {
      this.output.flush();
      this.trackOutput();
    });
  }
  tick(): void {
    this.guard(() => {
      const now = this.now();
      requireProtocol(
        this.state === "ready" || now - this.openedAt < limits.handshakeMs,
        "handshake-timeout",
      );
      requireProtocol(now - this.lastFrameAt < limits.idleMs, "idle-timeout");
      requireProtocol(
        this.partialSince === undefined || now - this.partialSince < limits.incompleteFrameMs,
        "frame-timeout",
      );
      requireProtocol(
        this.blockedSince === undefined || now - this.blockedSince < limits.blockedWriteMs,
        "write-timeout",
      );
      if (this.state === "ready" && now - this.lastSentAt >= limits.keepaliveMs) this.send(20000);
    });
  }
  close(reason = "peer-closed"): void {
    if (this.state === "closed") return;
    this.currentState = "closed";
    if (this.continuation) clearImmediate(this.continuation);
    this.continuation = undefined;
    this.input.clear();
    this.output.clear();
    this.codec = undefined;
    try {
      this.io.close();
    } finally {
      this.io.event("closed", reason);
    }
  }
  private guard(action: () => void): void {
    if (this.state === "closed") return;
    try {
      action();
    } catch (error) {
      this.close(error instanceof ProtocolError ? error.code : "internal-error");
    }
  }
  private pump(): void {
    let processed = 0;
    while (this.input.length >= 8 && processed < limits.framesPerTurn) {
      const size = this.codec
        ? this.codec.peek(this.input.header())
        : plainLength(this.input.header());
      if (this.input.length < size) return;
      const now = this.now();
      if (now - this.rateStart >= 1000) {
        this.rateStart = now;
        this.frames = 0;
      }
      requireProtocol(++this.frames <= limits.framesPerSecond, "frame-rate-limit");
      const frame = this.input.take(size);
      const packet = this.codec ? this.codec.decode(frame) : decodePlain(frame);
      this.handle(packet);
      this.lastFrameAt = now;
      this.partialSince = this.input.length ? now : undefined;
      processed++;
    }
    if (this.input.length >= 8) {
      this.continuation = setImmediate(() => {
        this.continuation = undefined;
        this.guard(() => this.pump());
      });
    }
  }
  private handle({ num, payload }: Packet): void {
    if (this.state === "hello") {
      requireProtocol(num === 10 && payload.length === 0, "expected-hello");
      const [skey, ckey] = this.keys();
      this.codec = new ServerCodec(skey, ckey);
      this.currentState = "key-reply";
      this.output.push(keyRequest(skey, ckey)); // Already a complete plaintext frame.
      this.trackOutput();
      return;
    }
    if (this.state === "key-reply") {
      requireProtocol(num === 12 && payload.length === 0, "expected-key-reply");
      this.currentState = "ready";
      this.io.event("ready");
      return;
    }
    requireProtocol(this.state === "ready", "invalid-state");
    if (num === 20000) {
      requireProtocol(payload.length === 0, "invalid-keepalive");
      return; // No echo loop: periodic server keepalive has its own timer.
    }
    if (num === 32118) {
      requireProtocol(payload.length === 10, "invalid-send-failure");
      throw new ProtocolError("client-send-failure");
    }
    throw new ProtocolError("unsupported-opcode");
  }
  private send(num: number): void {
    requireProtocol(this.codec !== undefined && this.state === "ready", "not-ready");
    this.output.push(this.codec.encode(num));
    this.lastSentAt = this.now();
    this.trackOutput();
  }
  private trackOutput(): void {
    if (!this.output.length) this.blockedSince = undefined;
    else this.blockedSince ??= this.now();
  }
}
