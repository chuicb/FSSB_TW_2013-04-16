/**
 * Reliable-layer endpoint — 32118 delivery reports (R69).
 *
 * Evidence (tcp.md L44, C6E650 -> C72940 @L1108488-1108529): the report
 * is an 18-byte wire frame = 8B TCPWire header + 10B body `2,4,4`:
 * [u16 reported ID][u32 arg][u32 arg]. The client registers sends via
 * sub_C6E650(32118, id, ...) — conditionally, so reports are NOT a
 * per-send ACK and the layer internals stay red-line. The server is an
 * ENDPOINT only: it counts reports; it does not relay.
 */

export interface DeliveryReport {
  reportedId: number;
  arg1: number;
  arg2: number;
}

export function parseReport32118(body: Uint8Array): DeliveryReport | null {
  if (body.length < 10) return null;
  const view = new DataView(body.buffer, body.byteOffset);
  return {
    reportedId: view.getUint16(0, true),
    arg1: view.getUint32(2, true),
    arg2: view.getUint32(6, true),
  };
}

export class ReportCounter {
  private counts = new Map<number, number>();

  add(rep: DeliveryReport): void {
    this.counts.set(rep.reportedId, (this.counts.get(rep.reportedId) ?? 0) + 1);
  }

  countOf(reportedId: number): number {
    return this.counts.get(reportedId) ?? 0;
  }

  total(): number {
    let n = 0;
    for (const c of this.counts.values()) n += c;
    return n;
  }
}
