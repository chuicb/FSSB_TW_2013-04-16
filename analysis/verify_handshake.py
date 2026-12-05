# -*- coding: utf-8 -*-
"""Ground truth for the bare (handshake) framing, via the real sub_C78BA0.

Bare mode  = coder[+4]==1 (connected) but coder[+8]==0 (no framing yet)
Framed mode= coder[+4]==1 and coder[+8]==1 (after ProcessCoderPacket on #11)
"""
import sys, struct
sys.path.insert(0, 'analysis')
from emu import Emu

SKEY, CKEY = 0x11223344, 0x55667788


def mk(num, body):
    b = bytearray(8 + len(body))
    b[4:6] = struct.pack('<H', num)
    b[6:8] = struct.pack('<H', len(body))
    b[8:] = body
    return bytes(b)


e = Emu()
mu = e.mu
ok = bad = 0

print('=== bare mode: encoder must be identity on the header ===')
c = e.alloc(0x200)
buf = e.alloc(0x4000)
for num, body in ((10, b''), (11, bytes(range(16))), (65535, b'\xAA' * 40)):
    w = mk(num, body)
    mu.mem_write(buf, w)
    e.call_thiscall(0xC78BA0, c, [buf, len(w), 0, 0])
    out = bytes(mu.mem_read(buf, len(w)))
    good = (out == w)
    ok += good
    bad += (not good)
    print('  num=%-5d len=%-3d %s' % (num, len(body), 'identity OK' if good else 'CHANGED'))

print('\n=== framed mode: encoder must produce a real 8-byte coded header ===')
c2 = e.alloc(0x200)
e.call_thiscall(0xC73070, c2, [SKEY, CKEY])
# ★ InitializeInstance resets [+4] and [+8] to 0, so they must be set AFTER it.
#   ProcessCoderPacket does exactly this: InitializeInstance(), then
#   unbuffered(+8, 1), then SetOwningNode(+4, 1).
mu.mem_write(c2 + 4, struct.pack('<I', 1))
mu.mem_write(c2 + 8, struct.pack('<I', 1))
for num, body in ((32118, b'\x01\x02\x03'), (32118, b'')):
    w = mk(num, body)
    mu.mem_write(buf, w)
    e.call_thiscall(0xC78BA0, c2, [buf, len(w), 0, 0])
    out = bytes(mu.mem_read(buf, len(w)))
    differs = (out != w)
    ok += differs
    bad += (not differs)
    print('  num=%-5d len=%-3d %s' % (num, len(body), 'encoded OK' if differs else 'NOT ENCODED!'))
    print('    %s' % out[:16].hex(' '))

print('\n%d OK / %d FAIL' % (ok, bad))
sys.exit(1 if bad else 0)
