import { requireProtocol } from "../protocol/error.ts";

/** Queue already encoded frames. A partial write must never invoke encode again.
 * push transfers ownership: callers must not mutate queued bytes until drained/cleared.
 * Empty pushes are no-ops; resume a blocked queue explicitly with flush().
 */
export class SendQueue {
  private frames: Uint8Array[] = [];
  private offset = 0;
  private queued = 0;
  constructor(
    private readonly capacity: number,
    private readonly write: (bytes: Uint8Array) => number,
  ) {
    requireProtocol(Number.isSafeInteger(capacity) && capacity > 0, "invalid-queue-capacity");
  }
  get length(): number {
    return this.queued;
  }
  push(frame: Uint8Array): void {
    // Empty entries would consume no byte budget yet grow the blocked queue without bound.
    if (frame.length === 0) return;
    requireProtocol(frame.length <= this.capacity - this.queued, "output-overflow");
    this.frames.push(frame);
    this.queued += frame.length;
    this.flush();
  }
  flush(): void {
    while (this.frames.length) {
      const remaining = this.frames[0]!.subarray(this.offset);
      const sent = this.write(remaining);
      requireProtocol(
        Number.isInteger(sent) && sent >= 0 && sent <= remaining.length,
        "socket-write-failed",
      );
      this.offset += sent;
      this.queued -= sent;
      if (sent < remaining.length) return; // Bun's drain callback resumes this exact suffix.
      this.frames.shift();
      this.offset = 0;
    }
  }
  clear(): void {
    this.frames = [];
    this.offset = this.queued = 0;
  }
}
