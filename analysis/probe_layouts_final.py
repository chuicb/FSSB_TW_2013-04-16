# -*- coding: utf-8 -*-
"""Definitive header-layout derivation for BOTH directions, proven on the real code.

C->S  (EncodePacket 0x00C78BA0) : read the 8 bytes it emits for a known num/len.
S->C  (DecodePacket 0x00C78740) : feed bytes and see which slot moves num / len.
"""
import struct, sys
sys.path.insert(0,'analysis')
from emu import Emu
SKEY, CKEY = 0x11223344, 0x55667788

# ---------- C -> S ----------
e = Emu(); enc = e.alloc(0x200)
e.call_thiscall(0xC73070, enc, [SKEY, CKEY])
e.mu.mem_write(enc+4, struct.pack('<I',1))
Sk = bytes(e.mu.mem_read(enc,0x200))
print('== C->S EncodePacket ==')
print('keys: K2[+5E]=%04x K4[+68]=%08x X[+54]=%08x seed[+8C]=%08x' % (
    struct.unpack('<H',Sk[0x5e:0x60])[0], struct.unpack('<I',Sk[0x68:0x6c])[0],
    struct.unpack('<I',Sk[0x54:0x58])[0], struct.unpack('<I',Sk[0x8c:0x90])[0]))
for NUM,L in ((0x1234,0),(0xABCD,1),(0xABCD,2),(0xABCD,3),(0xABCD,4)):
    e.mu.mem_write(enc, Sk)
    buf=e.alloc(0x100)
    e.mu.mem_write(buf+8, b'\0'*L)
    e.mu.mem_write(buf+4, struct.pack('<HH', NUM, L))
    e.call_thiscall(0xC78BA0, enc, [buf, 8+L])
    h=bytes(e.mu.mem_read(buf,8))
    print('  num=%04x len=%d -> hdr %s' % (NUM,L,h.hex(' ')))

X=struct.unpack('<I',Sk[0x54:0x58])[0]
seed=struct.unpack('<I',Sk[0x8c:0x90])[0]
K2=struct.unpack('<H',Sk[0x5e:0x60])[0]
T=X^((seed+1)&0xffffffff)
print('  predicted tag (first pkt) = X ^ (seed+1) = %08x' % T)
nv=(0xABCD^K2)&0xffff; lv=(2^K2)&0xffff
print('  predicted num wire = %04x ; len wire = %04x' % (nv,lv))
print('  -> tag bytes should read B0=%02x B2=%02x B3=%02x B5=%02x (tag LSB at B0?)' % (T&0xff,(T>>16)&0xff,(T>>8)&0xff,(T>>24)&0xff))

# ---------- S -> C ----------
print('\n== S->C DecodePacket ==')
e2=Emu(); dec=e2.alloc(0x200)
e2.call_thiscall(0xC73070, dec, [SKEY,CKEY])
e2.mu.mem_write(dec+4,struct.pack('<I',1)); e2.mu.mem_write(dec+8,struct.pack('<I',1))
Sd=bytes(e2.mu.mem_read(dec,0x200))
X=struct.unpack('<I',Sd[0x54:0x58])[0]; ctr=struct.unpack('<I',Sd[0x90:0x94])[0]
r2=struct.unpack('<H',Sd[0x76:0x78])[0]; r4=struct.unpack('<I',Sd[0x84:0x88])[0]
T=X^((ctr+1)&0xffffffff)
print('keys: r2[+76]=%04x r4[+84]=%08x X=%08x ctr=%08x T=%08x' % (r2,r4,X,ctr,T))
def s2c(nlo,nhi,llo,lhi,label):
    e2.mu.mem_write(dec,Sd)
    NUM,L=0x1234,5; BODY=bytes(range(5))
    nv=(NUM^r2)&0xffff; lv=(L^r2)&0xffff
    h=bytearray(8)
    h[3]=T&0xff; h[7]=(T>>8)&0xff; h[1]=(T>>16)&0xff; h[5]=(T>>24)&0xff
    h[nlo]=nv&0xff; h[nhi]=(nv>>8)&0xff
    h[llo]=lv&0xff; h[lhi]=(lv>>8)&0xff
    b=bytearray(BODY)
    for i in range(len(b)): b[i]^=(r4>>(8*(i%4)))&0xff
    frame=bytes(h)+bytes(b)
    ring=e2.alloc(0x800); outb=e2.alloc(0x800); numo=e2.alloc(8)
    e2.mu.mem_write(ring,frame); e2.mu.mem_write(outb,bytes(b))
    gl=e2.call_thiscall(0xC78660,dec,[ring,0,len(frame)])
    r=e2.call_thiscall(0xC78740,dec,[ring,0,outb,L,numo])
    n=struct.unpack('<H',e2.mu.mem_read(numo,2))[0] if r==1 else None
    ob=bytes(e2.mu.mem_read(outb,L)) if r==1 else b''
    print('  %-26s gl=%s r=%s num=%s body=%s' % (label, gl, r, ('%04x'%n) if n is not None else '----', ob==BODY))
s2c(6,0,2,4,'num lo@6 hi@0, len 2/4')
s2c(0,6,2,4,'num lo@0 hi@6, len 2/4')
s2c(6,0,4,2,'num lo@6 hi@0, len 4/2')
