# -*- coding: utf-8 -*-
"""End-to-end protocol test: a simulated client drives the real Connection.

The client half of the handshake is written from the *client's* point of view
(mirroring sub_C72710 / ProcessCoderPacket) so this doubles as documentation of
what the server must expect on the wire.
"""
import asyncio
import struct
import sys

sys.path.insert(0, 'server')
sys.path.insert(0, 'analysis')

from fssb import ids
from fssb.coder import BareCoder
from tcp_coder import Coder   # the CLIENT-side encoder, for driving the test
from fssb.packet import build_game_packet, parse_game_packet
from fssb.transport import Connection, ProtocolError

SKEY, CKEY = 0xDEADBEEF, 0x0BADF00D
fail = []


def check(name, cond, extra=''):
    print('  %-46s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
    if not cond:
        fail.append(name)


class FakeWriter(object):
    def __init__(self):
        self.out = bytearray()
        self.closed = False

    def write(self, b):
        self.out += b

    async def drain(self):
        pass

    def close(self):
        self.closed = True

    def get_extra_info(self, what):
        return ('127.0.0.1', 50000)


class Loopback(object):
    """Drives a Connection without a socket."""

    def __init__(self, handlers):
        self.writer = FakeWriter()
        # reader is unused: we call on_frame() directly, which is what run() does
        self.conn = Connection(None, self.writer, skey=SKEY, ckey=CKEY,
                               handlers=handlers)
        self.client = BareCoder()
        self.coder = None      # client-side codec, created after the handshake

    # ---- client → server ----
    def client_send_bare(self, num, body=b''):
        self.conn.framer.feed(self.client.encode(num, body))
        out = list(self.conn.framer.frames())
        for n, b in out:
            self.conn.on_frame(n, b)
        return out

    def client_send_packet(self, pid, payload=b''):
        pkt = build_game_packet(pid, payload)
        self.conn.framer.feed(self.coder.encode(ids.CHANNEL_GAME, pkt))  # Coder.encode = sub_C78BA0
        for n, b in self.conn.framer.frames():
            self.conn.on_frame(n, b)

    # ---- server → client ----
    def server_frames(self):
        buf, self.writer.out = bytes(self.writer.out), bytearray()
        if not buf:
            return []
        out, off = [], 0
        while off < len(buf):
            # ★ decide by what the SERVER is using right now, not by our own coder
            if not self.conn.framer.coder.framing:
                ln = BareCoder.frame_len(buf[off:])
                out.append(BareCoder.decode(buf[off:off + ln]))
            else:
                # server -> client frames put len_lo at B2, len_hi at B4
                mask = self.coder.getw(0x76)
                ln = (((buf[off + 2] | (buf[off + 4] << 8)) ^ mask) & 0xffff) + 8
                # client-side: decode(ring, tail, body_len) -> ((num, body), ok)
                res = self.coder.decode(bytearray(buf[off:off + ln]), 0, ln - 8)
                num, body = res
                assert num is not None, 'client could not decode server frame'
                out.append((num, body))
            off += ln
        return out


def main():
    received = []

    def on_ping(conn, pkt):
        received.append(pkt)
        conn.send_packet(7001, b'\xAA\xBB')

    lb = Loopback({7000: on_ping})
    conn = lb.conn

    print('=== phase 1: #10 -> #11 ===')
    check('initial state', conn.state == 'CONNECTED')
    lb.client_send_bare(ids.TCP_CONNECT)
    frames = lb.server_frames()
    check('#11 emitted', len(frames) == 1 and frames[0][0] == ids.KEY_EXCHANGE)
    body = frames[0][1] if frames else b''
    check('#11 body >= 16 bytes', len(body) >= 16, '(%d)' % len(body))
    # client-side key recovery, exactly as ProcessCoderPacket does it
    cs = struct.unpack_from('<I', body, 3)[0] ^ 0x4538A4F9
    cc = struct.unpack_from('<I', body, 7)[0] ^ 0x177F4ED2
    check('client recovers skey', cs == SKEY, '(%08X)' % cs)
    check('client recovers ckey', cc == CKEY, '(%08X)' % cc)
    check('server waiting for #12', conn.state == 'HANDSHAKING')

    print('=== phase 2: #12 switches to framed mode ===')
    lb.client_send_bare(ids.KEY_CONFIRM)
    check('server in GAME state', conn.state == 'GAME')
    check('framer switched', conn.framer.coder.framing is True)
    # the client builds its own coder from the recovered keys
    lb.coder = Coder().init_instance(cs, cc)   # exactly what the client does
    lb.coder.setd(8, 1)                        # += framing mode (sub_C73400)

    print('=== phase 3: game packets ===')
    lb.client_send_packet(7000, b'\x01\x02\x03\x04')
    check('handler invoked once', len(received) == 1)
    if received:
        check('packet id decoded', received[0].id == 7000)
        check('payload preserved', received[0].payload == b'\x01\x02\x03\x04')
    frames = lb.server_frames()
    check('one reply frame', len(frames) == 1 and frames[0][0] == ids.CHANNEL_GAME)
    if frames:
        gp = parse_game_packet(frames[0][1])
        check('reply id = 7001', gp is not None and gp.id == 7001)
        check('reply payload', gp is not None and gp.payload == b'\xAA\xBB')
    check('stats packets_in', conn.stats['packets_in'] == 1)

    print('=== phase 4: many packets, key rolling stays in sync ===')
    for i in range(200):
        lb.client_send_packet(7000, struct.pack('<I', i))
        out = lb.server_frames()
        assert len(out) == 1
        gp = parse_game_packet(out[0][1])
        assert gp.id == 7001, 'desync at packet %d' % i
    check('200 round-trips in sync', True)
    check('2 more handler calls', len(received) == 201, '(%d)' % len(received))

    print('=== phase 5: malformed input is rejected ===')
    bad = build_game_packet(7000, b'\x01')
    bad = bad[:-1] + bytes([bad[-1] ^ 0xFF])       # corrupt checksum
    conn.framer.feed(lb.coder.encode(ids.CHANNEL_GAME, bad))
    try:
        for n, b in conn.framer.frames():
            conn.on_frame(n, b)
        check('bad checksum rejected', False)
    except ProtocolError:
        check('bad checksum rejected', True)

    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
