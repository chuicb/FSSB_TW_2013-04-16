# -*- coding: utf-8 -*-
"""Real TCP test: start the server, connect a client that speaks the wire
protocol using the client-side encoder, and drive a full session.

This is the closest thing to the real game client without running Windows.
"""
import asyncio
import struct
import sys

sys.path.insert(0, 'server')
sys.path.insert(0, 'analysis')

from fssb import ids
from fssb.coder import BareCoder
from fssb.packet import build_game_packet, parse_game_packet
from fssb.transport import serve
from tcp_coder import Coder

SKEY, CKEY = 0xA5A5A5A5, 0x5A5A5A5A
PORT = 17101
fail = []


def check(name, cond, extra=''):
    print('  %-44s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
    if not cond:
        fail.append(name)


class Client(object):
    """Speaks exactly what the real CTCPClient speaks."""

    def __init__(self, reader, writer):
        self.r = reader
        self.w = writer
        self.coder = None
        self.buf = bytearray()

    async def send_bare(self, num, body=b''):
        self.w.write(BareCoder().encode(num, body))
        await self.w.drain()

    async def send_packet(self, pid, payload=b''):
        pkt = build_game_packet(pid, payload)
        self.w.write(self.coder.encode(ids.CHANNEL_GAME, pkt))
        await self.w.drain()

    async def recv_frame(self, timeout=3.0):
        """Read one complete frame in whatever mode we are currently in."""
        while True:
            need = self._need()
            if need is not None and len(self.buf) >= need:
                raw = bytes(self.buf[:need])
                del self.buf[:need]
                return self._decode(raw, need)
            chunk = await asyncio.wait_for(self.r.read(0x8000), timeout)
            if not chunk:
                return None
            self.buf += chunk

    def _need(self):
        if self.coder is None:
            return BareCoder.frame_len(self.buf)
        if len(self.buf) < 8:
            return None
        mask = self.coder.getw(0x76)
        ln = ((self.buf[2] | (self.buf[4] << 8)) ^ mask) & 0xffff
        return ln + 8

    def _decode(self, raw, need):
        if self.coder is None:
            return BareCoder.decode(raw)
        num, body = self.coder.decode(bytearray(raw), 0, need - 8)
        return num, body


async def scenario():
    # echo the request payload back so ordering can be asserted
    handlers = {7000: lambda conn, pkt: conn.send_packet(7001, pkt.payload)}
    server = await serve('127.0.0.1', PORT, handlers=handlers,
                         skey=SKEY, ckey=CKEY)
    try:
        r, w = await asyncio.open_connection('127.0.0.1', PORT)
        c = Client(r, w)

        print('=== handshake over a real socket ===')
        await c.send_bare(ids.TCP_CONNECT)
        num, body = await c.recv_frame()
        check('#11 num', num == ids.KEY_EXCHANGE, '(%s)' % num)
        check('#11 >= 16 bytes', len(body) >= 16, '(%d)' % len(body))
        cs = struct.unpack_from('<I', body, 3)[0] ^ 0x4538A4F9
        cc = struct.unpack_from('<I', body, 7)[0] ^ 0x177F4ED2
        check('keys recover to the configured pair', cs == SKEY and cc == CKEY,
              '(%08X/%08X)' % (cs, cc))

        c.coder = Coder().init_instance(cs, cc)
        c.coder.setd(8, 1)
        await c.send_bare(ids.KEY_CONFIRM)

        print('=== game packets over the same socket ===')
        await c.send_packet(7000, b'\x11\x22\x33')
        num, body = await c.recv_frame()
        check('game frame channel', num == ids.CHANNEL_GAME, '(%s)' % num)
        gp = parse_game_packet(body)
        check('reply parsed', gp is not None)
        if gp:
            check('reply id', gp.id == 7001, '(%d)' % gp.id)
            check('reply payload echoed',
                  gp.payload == b'\x11\x22\x33', gp.payload.hex())

        print('=== 100 packets, back to back in one write ===')
        blob = bytearray()
        for i in range(100):
            blob += c.coder.encode(ids.CHANNEL_GAME,
                                   build_game_packet(7000, struct.pack('<I', i)))
        c.w.write(bytes(blob))
        await c.w.drain()
        got = []
        for _ in range(100):
            num, body = await c.recv_frame()
            gp = parse_game_packet(body)
            got.append(gp.payload if gp else None)
        check('100 replies', len(got) == 100)
        check('all in order', got == [struct.pack('<I', i) for i in range(100)],
              '(first bad: %s)' % next((i for i, (a, b) in
                    enumerate(zip(got, [struct.pack('<I', j) for j in range(100)])) if a != b), None))

        print('=== unhandled id does not kill the connection ===')
        await c.send_packet(4444, b'\x01')
        await c.send_packet(7000, b'\xAB')
        num, body = await c.recv_frame()
        gp = parse_game_packet(body)
        check('still responsive after unknown id',
              gp is not None and gp.id == 7001)

        w.close()
        await w.wait_closed()
    finally:
        server.close()
        await server.wait_closed()


def main():
    asyncio.run(scenario())
    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
