// Keep the audited algorithm in one place; add the network-facing contract here.
import { Coder, keyRequest } from "../../../.rev/ref/codec.ts";
import { limits } from "../config.ts";
import { ProtocolError, requireProtocol } from "./error.ts";

export { keyRequest };
export interface Packet {
  num: number;
  payload: Uint8Array;
}
export function plainLength(header: Uint8Array): number {
  requireProtocol(header.length >= 8, "short-header");
  requireProtocol(
    header.subarray(0, 4).every((byte) => byte === 0),
    "invalid-plain-prefix",
  );
  return frameLength(
    new DataView(header.buffer, header.byteOffset, header.byteLength).getUint16(6, true) + 8,
  );
}
export function frameLength(length: number): number {
  requireProtocol(length >= 8 && length <= limits.frameBytes, "invalid-frame-length");
  return length;
}
export function decodePlain(frame: Uint8Array): Packet {
  requireProtocol(plainLength(frame) === frame.length, "frame-length-mismatch");
  const view = new DataView(frame.buffer, frame.byteOffset, frame.byteLength);
  return { num: view.getUint16(4, true), payload: frame.slice(8) };
}
export class ServerCodec {
  private readonly coder: Coder;
  private failed = false;
  constructor(skey: number, ckey: number) {
    this.coder = new Coder(skey, ckey);
  }
  peek(header: Uint8Array): number {
    requireProtocol(!this.failed, "codec-discarded");
    requireProtocol(header.length >= 8, "short-header");
    return frameLength(this.coder.peekFromClient(header));
  }
  decode(frame: Uint8Array): Packet {
    requireProtocol(!this.failed, "codec-discarded");
    try {
      requireProtocol(this.peek(frame) === frame.length, "frame-length-mismatch");
      return this.coder.decodeFromClient(frame);
    } catch {
      this.failed = true; // Reference decoder may have advanced its sequence. Never reuse.
      throw new ProtocolError("invalid-coded-frame");
    }
  }
  encode(num: number, payload = new Uint8Array(0)): Uint8Array {
    requireProtocol(!this.failed, "codec-discarded");
    requireProtocol(Number.isInteger(num) && num >= 0 && num <= 65535, "invalid-opcode");
    frameLength(payload.length + 8);
    return this.coder.encodeToClient(num, payload);
  }
}
