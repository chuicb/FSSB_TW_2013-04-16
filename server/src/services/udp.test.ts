import { describe, expect, test } from 'bun:test';
import { CONFIG } from '../config';
import { handleUdp, registerUdpPeer } from './udp';

describe('UDP probe validation and relay response', () => {
  test('rejects malformed probe lengths instead of parsing prefixes', () => {
    expect(handleUdp(Uint8Array.of(0x30, 1, 2, 3, 4, 5, 6, 7), { address: '192.0.2.1', port: 4000 }).payload).toBeNull();
    expect(handleUdp(new Uint8Array(23).fill(0x31), { address: '192.0.2.1', port: 4000 }).payload).toBeNull();
    expect(handleUdp(new Uint8Array(46).fill(0x35), { address: '192.0.2.1', port: 4000 }).payload).toBeNull();
  });

  test('0x31 probe routes only to registered peer endpoints for its token', () => {
    const token = 0x5a17;
    registerUdpPeer(token, '198.51.100.20', 52020);
    registerUdpPeer(token, '198.51.100.21', 52021);
    const probe = new Uint8Array(24);
    probe[0] = 0x31;
    new DataView(probe.buffer).setUint32(1, token, true);
    const reply = handleUdp(probe, { address: '198.51.100.20', port: 52020 });
    expect(reply.to).toEqual({ address: '198.51.100.21', port: 52021 });
    expect(reply.payload).toEqual(probe);
  });

  test('0x35 registrations relay D2 frames only between the two registered endpoints', () => {
    const ticket = new Uint8Array(45);
    ticket[0] = 0x35;
    new DataView(ticket.buffer).setUint32(1, 70001, true);
    new DataView(ticket.buffer).setUint32(5, 2, true);
    handleUdp(ticket, { address: '198.51.100.10', port: 51010 });
    const fromUnregistered = handleUdp(Uint8Array.of(0xd2, 1, 2), { address: '198.51.100.12', port: 51012 });
    expect(fromUnregistered.payload).toBeNull();
    handleUdp(ticket, { address: '198.51.100.11', port: 51011 });
    const forwarded = handleUdp(Uint8Array.of(0xd2, 1, 2), { address: '198.51.100.10', port: 51010 });
    expect(forwarded.toMany).toEqual([{ address: '198.51.100.11', port: 51011 }]);
    expect(forwarded.payload).toEqual(Uint8Array.of(0xd2, 1, 2));
    expect(handleUdp(ticket, { address: '198.51.100.14', port: 51014 }).payload).toBeNull();

    const otherTicket = ticket.slice();
    new DataView(otherTicket.buffer).setUint32(1, 70003, true);
    handleUdp(otherTicket, { address: '198.51.100.13', port: 51013 });
    expect(handleUdp(Uint8Array.of(0xd2, 9), { address: '198.51.100.13', port: 51013 }).payload).toBeNull();
  });

  test('0x35 acknowledgement returns the configured relay listener port', () => {
    const ticket = new Uint8Array(45);
    ticket[0] = 0x35;
    new DataView(ticket.buffer).setUint32(1, 70002, true);
    new DataView(ticket.buffer).setUint32(5, 1, true);
    const reply = handleUdp(ticket, { address: '198.51.100.2', port: 50123 }).payload;
    expect(reply).not.toBeNull();
    expect(reply).toEqual(Uint8Array.of(0x35, CONFIG.p2pUdp.port & 0xff, CONFIG.p2pUdp.port >>> 8));
  });
});
