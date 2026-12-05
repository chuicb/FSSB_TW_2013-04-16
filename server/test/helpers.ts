import { Coder, plainFrame } from "../../.rev/ref/codec.ts";
import { Session } from "../src/session.ts";

export function harness() {
  let time = 0;
  let closes = 0;
  const writes: Uint8Array[] = [];
  const events: { event: string; reason?: string }[] = [];
  const session = new Session(
    {
      write(bytes) {
        writes.push(bytes.slice());
        return bytes.length;
      },
      close() {
        closes++;
      },
      event(event, reason) {
        events.push(reason === undefined ? { event } : { event, reason });
      },
    },
    { now: () => time, keys: () => [0x11223344, 0x55667788] },
  );
  const client = new Coder(0x11223344, 0x55667788);
  return {
    session,
    client,
    writes,
    events,
    advance(ms: number) {
      time += ms;
      session.tick();
    },
    get closes() {
      return closes;
    },
    ready() {
      session.receive(plainFrame(10));
      session.receive(client.encodeFromClient(12));
    },
  };
}
