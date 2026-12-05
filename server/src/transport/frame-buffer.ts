import { requireProtocol } from "../protocol/error.ts";

/** A bounded contiguous queue. Compaction happens only when the tail has no room. */
export class FrameBuffer {
  private readonly bytes: Uint8Array;
  private start = 0;
  private end = 0;
  constructor(capacity: number) {
    requireProtocol(Number.isSafeInteger(capacity) && capacity > 0, "invalid-buffer-capacity");
    this.bytes = new Uint8Array(capacity);
  }
  get length(): number {
    return this.end - this.start;
  }
  append(chunk: Uint8Array): void {
    requireProtocol(chunk.length <= this.bytes.length - this.length, "input-overflow");
    if (this.end + chunk.length > this.bytes.length) {
      this.bytes.copyWithin(0, this.start, this.end);
      this.end = this.length;
      this.start = 0;
    }
    this.bytes.set(chunk, this.end);
    this.end += chunk.length;
  }
  header(): Uint8Array {
    return this.bytes.subarray(this.start, this.start + Math.min(8, this.length));
  }
  take(length: number): Uint8Array {
    requireProtocol(
      Number.isSafeInteger(length) && length >= 0 && length <= this.length,
      "buffer-underflow",
    );
    const frame = this.bytes.slice(this.start, this.start + length);
    this.start += length;
    if (!this.length) this.clear();
    return frame;
  }
  clear(): void {
    this.start = this.end = 0;
  }
}
