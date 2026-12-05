# -*- coding: utf-8 -*-
"""Final cross-verification of analysis/tcp_coder.ServerCoder against the REAL exe bytes."""
import struct, sys, random
sys.path.insert(0,'analysis')
from emu import Emu
from tcp_coder import ServerCoder
SKEY, CKEY = 0x11223344, 0x55667788
e = Emu()
srv = ServerCoder(SKEY, CKEY)

# ---- S -> C : server model encodes, real client DecodePacket + GetPacketLen must accept ----
cc = e.alloc(0x200); e.call_thiscall(0xC73070, cc, [SKEY, CKEY])
e.mu.mem_write(cc+4, struct.pack('<I',1)); e.mu.mem_write(cc+8, struct.pack('<I',1))
ring = e.alloc(0x8000); off = 0; good = 0
N = 300
for t in range(N):
    L = random.randint(0, 40)
    body = bytes(random.randrange(256) for _ in range(L))
    num = random.randrange(0x10000)
    frame = srv.srv_encode(num, body)
    e.mu.mem_write(ring+off, frame)
    gl = e.call_thiscall(0xC78660, cc, [ring, off, len(frame)])
    outb = e.alloc(0x4000); numo = e.alloc(8)
    e.mu.mem_write(outb, frame[8:])
    r  = e.call_thiscall(0xC78740, cc, [ring, off, outb, L, numo])
    got_num = struct.unpack('<H', e.mu.mem_read(numo, 2))[0] if r == 1 else None
    got_body = bytes(e.mu.mem_read(outb, L)) if r == 1 else b''
    if gl != len(frame) or r != 1 or got_num != num or got_body != body:
        print('S->C FAIL t=%d L=%d gl=%s/%d r=%d num=%s/%04x body_ok=%s' %
              (t, L, gl, len(frame), r, got_num, num, got_body == body)); break
    off += len(frame); good += 1
print('S->C : %d/%d packets accepted by the real client decoder' % (good, N))

# ---- C -> S : real client EncodePacket, server model must decode ----
srv2 = ServerCoder(SKEY, CKEY)
enc = e.alloc(0x200); e.call_thiscall(0xC73070, enc, [SKEY, CKEY])
e.mu.mem_write(enc+4, struct.pack('<I',1))
good2 = 0
for t in range(N):
    L = random.randint(0, 40)
    body = bytes(random.randrange(256) for _ in range(L))
    num = random.randrange(0x10000)
    buf = e.alloc(0x100)
    e.mu.mem_write(buf+8, body)
    e.mu.mem_write(buf+4, struct.pack('<HH', num, L))
    e.call_thiscall(0xC78BA0, enc, [buf, 8+L])
    frame = bytes(e.mu.mem_read(buf, 8+L))
    res = srv2.srv_decode(frame)
    if res != (num, body):
        print('C->S FAIL t=%d' % t, None if res is None else (res[0], res[1].hex())); break
    good2 += 1
print('C->S : %d/%d packets decoded by the server model' % (good2, N))

if good == N and good2 == N:
    print('ALL PASS')
    sys.exit(0)
print('FAILED')
sys.exit(1)
