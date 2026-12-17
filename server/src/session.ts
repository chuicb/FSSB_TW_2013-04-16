/**
 * Client session: TCP stream reassembly + codec state + message dispatch.
 *
 * Framing is the audited 8-byte application frame (tcp.md): the codec
 * header bytes interleave the length and tag; decodeC drives the scan.
 * The session keeps a byte buffer and walks candidate frame boundaries —
 * the length word only decodes with the right key state, so the scan
 * advances by 1 on 'short'/'badtag' (mirroring the client's
 * DecodePacket/scan pair sub_C78740/sub_C78660).
 */
import { TCPWire } from './wire';

export type Handler = (
  session: Session,
  body: Uint8Array,
) => void | Promise<void>;

export type SessionState =
  | 'connected' // TCP up, key exchange pending
  | 'keyed' // keys derived, codec live
  | 'authed' // user certified
  | 'closed';

export class Session {
  readonly id: number;
  readonly remote: string;
  state: SessionState = 'connected';
  wire: TCPWire | null = null;
  userId: number | null = null;
  private buf = new Uint8Array(0);
  private handlers: Map<number, Handler>;
  private send: (data: Uint8Array) => void;
  private onClose: (s: Session) => void;

  constructor(
    id: number,
    remote: string,
    handlers: Map<number, Handler>,
    send: (data: Uint8Array) => void,
    onClose: (s: Session) => void,
  ) {
    this.id = id;
    this.remote = remote;
    this.handlers = handlers;
    this.send = send;
    this.onClose = onClose;
  }

  /** Handshake: derive the codec from the exchanged keys. */
  installKeys(skey: number, ckey: number): void {
    this.wire = new TCPWire(skey, ckey);
    this.state = 'keyed';
  }

  /** TCP data arrival: buffer, scan frames, dispatch decoded messages. */
  async onBytes(chunk: Uint8Array): Promise<void> {
    const merged = new Uint8Array(this.buf.length + chunk.length);
    merged.set(this.buf);
    merged.set(chunk, this.buf.length);
    this.buf = merged;
    while (this.buf.length >= 8) {
      const wire = this.wire;
      if (!wire) {
        // pre-key stage: the raw handshake frame is read by the caller
        // via takeRaw(); anything else is protocol garbage.
        break;
      }
      const view = this.buf.subarray(0, Math.min(this.buf.length, 65535 + 8));
      const got = wire.decodeC(view);
      if (got.status === 'short') {
        if (this.buf.length >= 65535 + 8) {
          // impossible length — resync by one byte (scan behaviour)
          this.buf = this.buf.subarray(1);
          continue;
        }
        break; // wait for more bytes
      }
      if (got.status === 'badtag') {
        this.buf = this.buf.subarray(1); // scan: slide one byte
        continue;
      }
      // ok: consume the full frame
      const bodyLen = got.body.length;
      this.buf = this.buf.subarray(8 + bodyLen);
      const handler = this.handlers.get(got.cmd);
      if (handler) {
        await handler(this, got.body);
      } else {
        // unknown code: logged at the dispatch layer, not fatal
        console.log(`[s${this.id}] unhandled msg ${got.cmd} (${bodyLen}B)`);
      }
    }
  }

  /** Handshake helper: read the raw pre-key bytes (caller-managed). */
  takeRaw(): Uint8Array {
    const out = this.buf;
    this.buf = new Uint8Array(0);
    return out;
  }

  /** Send a server→client message (s-stream codec). */
  sendMsg(cmd: number, body: Uint8Array = new Uint8Array(0)): void {
    const wire = this.wire;
    if (!wire) throw new Error('sendMsg before keys installed');
    this.send(wire.encodeS(cmd, body));
  }

  /** Send raw bytes on the transport (pre-codec handshake frames). */
  sendRaw(bytes: Uint8Array): void {
    this.send(bytes);
  }

  close(): void {
    if (this.state !== 'closed') {
      this.state = 'closed';
      this.onClose(this);
    }
  }
}
