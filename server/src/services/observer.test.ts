import { describe, expect, test } from 'bun:test';
import { closeObserverSession, handle9000, handle9002, handle9004, handle9009, isAdvertisedStream, registerPrimaryStream } from './observer';
import { BinReader } from '../util/binary';
import { compose, decompose } from '../protocol/composer';

function fakeSession(remote: string) {
  const sent: Array<{ op: number; payload: Uint8Array }> = [];
  return { session: { remote, closed: false, send(op: number, payload: Uint8Array) { sent.push({ op, payload }); } } as any, sent };
}

describe('plaintext observer stream', () => {
  test('registers stream IDs, subscribes viewer, relays framed P2P and ends stream', () => {
    const host = fakeSession('host');
    const viewer = fakeSession('viewer');
    handle9000(host.session);
    const registration = host.sent[0];
    expect(registration.op).toBe(9001);
    expect(registration.payload.length).toBe(12);
    const ids = new BinReader(registration.payload);
    expect(ids.u32()).toBe(0);
    const idA = ids.u32(); const idB = ids.u32();
    const primary = { remote: 'primary', account: 42 } as any;
    const advertisement = new Uint8Array(8);
    const adView = new DataView(advertisement.buffer); adView.setUint32(0,idA,true); adView.setUint32(4,idB,true);
    registerPrimaryStream(primary, advertisement);
    expect(isAdvertisedStream(42,idA,idB)).toBe(true);
    expect(isAdvertisedStream(43,idA,idB)).toBe(false);
    const request = new Uint8Array(8);
    const dv = new DataView(request.buffer); dv.setUint32(0,idA,true); dv.setUint32(4,idB,true);
    handle9002(viewer.session, request);
    expect(viewer.sent.map(x => x.op)).toEqual([9006,9007]);
    const inner = compose(1001, Uint8Array.of(7,8,9));
    handle9004(host.session, inner);
    expect(viewer.sent[2].op).toBe(9005);
    const forwarded = viewer.sent[2].payload;
    expect(forwarded[0]).toBe(0);
    const payloadReader = new BinReader(forwarded.subarray(1));
    expect(payloadReader.u32()).toBeGreaterThanOrEqual(0);
    expect(decompose(payloadReader.rest())?.[0]).toBe(1001);
    handle9009(host.session, new Uint8Array());
    expect(viewer.sent.at(-1)?.op).toBe(9008);
  });

  test('cleans up and ends viewer stream when broadcaster disconnects unexpectedly', () => {
    const host = fakeSession('host-disconnect');
    const viewer = fakeSession('viewer-disconnect');
    handle9000(host.session);
    const ids = new BinReader(host.sent[0].payload); ids.skip(4);
    const request = new Uint8Array(8);
    const dv = new DataView(request.buffer); dv.setUint32(0,ids.u32(),true); dv.setUint32(4,ids.u32(),true);
    handle9002(viewer.session, request);
    closeObserverSession(host.session);
    expect(viewer.sent.at(-1)?.op).toBe(9008);
  });
});
