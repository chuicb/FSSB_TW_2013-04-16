# -*- coding: utf-8 -*-
"""★ The acceptance test: feed OUR server's bytes to the REAL client code.

Everything else in this repo tests our code against our own model of the
client.  This test removes the middleman: it runs the actual FreeStyleU_DEVM.exe
machine code under unicorn and makes the client decode our output.

Two directions verified:

  1. S->C  our ServerCoder frame  ->  real sub_C78660 (GetPacketLen)
                                      real sub_C78740 (DecodePacket)
                                      real sub_C6EF10 (decomposer validation)
  2. C->S  real sub_C78BA0 (EncodePacket) -> our StrictFramer + srv_decode

If this passes, the transport layer is correct against the shipping binary, not
merely self-consistent.
"""
import struct
import sys

sys.path.insert(0, 'server')
sys.path.insert(0, 'analysis')

from emu import Emu
from fssb import ids
from fssb.coder import BareCoder, ServerCoder
from fssb.packet import build_game_packet, parse_game_packet
from fssb.transport import StrictFramer

SKEY, CKEY = 0xC0FFEE00, 0x0DDBA11
N = 60
fail = []


def check(name, cond, extra=''):
    print('  %-46s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
    if not cond:
        fail.append(name)


def main():
    e = Emu()
    mu = e.mu

    # ---- real client coder, init'd and switched to framed mode ----
    cc = e.alloc(0x200)
    e.call_thiscall(0xC73070, cc, [SKEY, CKEY])
    mu.mem_write(cc + 4, struct.pack('<I', 1))
    mu.mem_write(cc + 8, struct.pack('<I', 1))

    srv = ServerCoder(SKEY, CKEY)

    print('=== 1. S->C : real client decodes OUR frames ===')
    ok = 0
    for i in range(N):
        pid = 7000 + (i % 7)
        payload = bytes((i * 13 + k) & 0xFF for k in range(i % 40))
        gp = build_game_packet(pid, payload)
        frame = srv.encode(ids.CHANNEL_GAME, gp)

        ring = e.alloc(0x8000)
        mu.mem_write(ring, frame)
        # real GetPacketLen must agree on the frame size
        gl = e.call_thiscall(0xC78660, cc, [ring, 0, len(frame)])
        # real DecodePacket needs the encoded body pre-copied (it decrypts in place)
        outb = e.alloc(0x4000)
        mu.mem_write(outb, frame[8:])
        numo = e.alloc(8)
        r = e.call_thiscall(0xC78740, cc, [ring, 0, outb, len(frame) - 8, numo])
        got_num = struct.unpack('<H', mu.mem_read(numo, 2))[0] if r == 1 else None
        body = bytes(mu.mem_read(outb, len(frame) - 8)) if r == 1 else b''

        # real decomposer validates the 5-byte game header
        dec = e.alloc(0x4008)
        v = 0
        if r == 1:
            src = e.alloc(0x4000)
            mu.mem_write(src, body)
            v = e.call_thiscall(0xC6EF10, dec, [src, len(body)])
        got_gp = parse_game_packet(body) if v else None

        good = (gl == len(frame) and r == 1 and got_num == ids.CHANNEL_GAME
                and v == 1 and got_gp is not None
                and got_gp.id == pid and got_gp.payload == payload)
        ok += good
        if not good:
            print('    FAIL i=%d gl=%s/%d r=%s num=%s v=%s' %
                  (i, gl, len(frame), r, got_num, v))
    check('%d frames accepted by real client' % N, ok == N, '(%d/%d)' % (ok, N))

    print('=== 2. C->S : OUR framer parses real client frames ===')
    cli = e.alloc(0x200)
    e.call_thiscall(0xC73070, cli, [SKEY, CKEY])
    mu.mem_write(cli + 4, struct.pack('<I', 1))
    mu.mem_write(cli + 8, struct.pack('<I', 1))

    framer = StrictFramer()
    framer.set_coder(ServerCoder(SKEY, CKEY))
    ok2 = 0
    buf = bytearray()
    cases = []
    for i in range(N):
        pid = 1000 + i
        payload = bytes((i + k) & 0xFF for k in range(i % 30))
        gp = build_game_packet(pid, payload)
        cases.append((pid, payload, len(gp)))
        # real EncodePacket: caller pre-fills [4]=num [6]=len then [8:]=body
        b = e.alloc(0x400)
        mu.mem_write(b + 8, gp)
        mu.mem_write(b + 4, struct.pack('<HH', ids.CHANNEL_GAME, len(gp)))
        e.call_thiscall(0xC78BA0, cli, [b, len(gp) + 8, 0, 0])
        buf += bytes(mu.mem_read(b, len(gp) + 8))

    framer.feed(bytes(buf))
    got = list(framer.frames())
    ok2 = len(got) == N
    check('%d frames parsed from real client' % N, ok2, '(%d)' % len(got))
    if ok2:
        bad = 0
        for (pid, payload, _), (num, body) in zip(cases, got):
            gp = parse_game_packet(body)
            if num != ids.CHANNEL_GAME or gp is None or gp.id != pid or gp.payload != payload:
                bad += 1
                if bad <= 3:
                    print('    mismatch: id %s vs %s' % (gp.id if gp else None, pid))
        check('all payloads survived the round trip', bad == 0, '(%d bad)' % bad)

    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
