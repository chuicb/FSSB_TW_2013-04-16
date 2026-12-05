# -*- coding: utf-8 -*-
"""Cross-verify the 5-byte game-layer header against the REAL Composer/Decomposer code."""
import struct, sys, random
sys.path.insert(0,'analysis')
from emu import Emu
e = Emu()

def build_via_real_composer(pid, fields):
    """fields: list of ('u8'|'u16'|'u32'|'f32', value)"""
    comp = e.alloc(0x4020)
    e.call_thiscall(0xC6F3E0, comp, [pid])          # ctor
    for t, v in fields:
        if t == 'u8':   e.call_thiscall(0xC6F680, comp, [v & 0xff])
        elif t == 'u16':e.call_thiscall(0xC6F5C0, comp, [v & 0xffff])
        elif t == 'u32':e.call_thiscall(0xC6F780, comp, [v & 0xffffffff])
        elif t == 'f32':e.call_thiscall(0xC6F880, comp, [struct.unpack('<I',struct.pack('<f',v))[0]])
    e.call_thiscall(0xC6F4C0, comp)                 # Finalize
    n = e.call_thiscall(0xC6F920, comp)             # cursor == total length
    return bytes(e.mu.mem_read(comp+4, n)), n

def parse_with_real_decomposer(pkt, n):
    src = e.alloc(0x4100)
    e.mu.mem_write(src, pkt + bytes(0x4100-len(pkt)))
    dec = e.alloc(0x4020)
    e.call_thiscall(0xC6EDA0, dec, [])
    ok = e.call_thiscall(0xC6EF10, dec, [src, n])
    return dict(ok=ok & 0xff,
                valid=struct.unpack('<I', e.mu.mem_read(dec+16392,4))[0],
                pid=struct.unpack('<H', e.mu.mem_read(dec+5,2))[0] & 0xffff,
                plen=struct.unpack('<H', e.mu.mem_read(dec+7,2))[0],
                total=e.call_thiscall(0xC6F020, dec) & 0xffff,
                buf=bytes(e.mu.mem_read(dec+4, min(n,32))))

def my_checksum(pkt):
    return sum(pkt[1:]) & 0xff

print('=== 1. composer emits the header I claim ===')
okc = 0
for trial in range(60):
    pid = random.randrange(0, 20007)
    nf  = random.randrange(0, 6)
    fields = []
    body = bytearray()
    for _ in range(nf):
        t = random.choice(['u8','u16','u32','f32'])
        if t=='u8':   v=random.randrange(256);        body += struct.pack('<B',v)
        elif t=='u16':v=random.randrange(65536);      body += struct.pack('<H',v)
        elif t=='u32':v=random.randrange(1<<32);      body += struct.pack('<I',v)
        else:         v=random.uniform(-1e3,1e3);     body += struct.pack('<f',v)
        fields.append((t,v))
    pkt, n = build_via_real_composer(pid, fields)
    plen = struct.unpack('<H', pkt[3:5])[0]
    good = (len(pkt)==n==plen+5 and struct.unpack('<H',pkt[1:3])[0]==pid
            and pkt[0]==my_checksum(pkt) and bytes(pkt[5:])==bytes(body))
    if not good:
        print('  MISMATCH pid=%d %s' % (pid, pkt.hex())); break
    okc += 1
print('  composer format matches my model: %d/60' % okc)

print('=== 2. real decomposer accepts my packets / rejects corruption ===')
okd = 0; rej = 0
for trial in range(60):
    pid = random.randrange(0, 20007)
    body = bytes(random.randrange(256) for _ in range(random.randrange(0,50)))
    plen = len(body)
    pkt = bytearray(5+plen)
    pkt[0]=0; pkt[1]=pid&0xff; pkt[2]=pid>>8; pkt[3]=plen&0xff; pkt[4]=plen>>8
    pkt[5:]=body
    pkt[0]=sum(pkt[1:])&0xff
    r = parse_with_real_decomposer(bytes(pkt), len(pkt))
    if r['ok']==1 and r['valid']==1 and r['pid']==pid and r['plen']==plen and r['total']==len(pkt):
        okd += 1
    else:
        print('  DECODE FAIL pid=%d %s' % (pid, r)); break
    # corrupt one BODY byte only (corrupting the length field makes the client read
    # past its buffer -- see note in the doc; we test well-formed length here)
    bad = bytearray(pkt)
    if plen: bad[5 + random.randrange(plen)] ^= 0xff
    else:    bad[0] ^= 0xff
    r2 = parse_with_real_decomposer(bytes(bad), len(bad))
    if r2['ok']==0 and r2['valid']==0: rej += 1
    else: print('  CORRUPTION NOT DETECTED %s' % bytes(bad).hex()); break
print('  accepted: %d/60 ; corruption rejected: %d/60' % (okd, rej))
