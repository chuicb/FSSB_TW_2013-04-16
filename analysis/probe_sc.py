# -*- coding: utf-8 -*-
"""Verify the S->C layout now that the harness pops args correctly."""
import struct, sys
sys.path.insert(0,'analysis')
from emu import Emu
SKEY, CKEY = 0x11223344, 0x55667788
e=Emu(); c=e.alloc(0x200)
e.call_thiscall(0xC73070,c,[SKEY,CKEY])
e.mu.mem_write(c+4,struct.pack('<I',1)); e.mu.mem_write(c+8,struct.pack('<I',1))
S=bytes(e.mu.mem_read(c,0x200))
X   = struct.unpack('<I',S[0x54:0x58])[0]
ctr = struct.unpack('<I',S[0x90:0x94])[0]
k1,k2,k3,k4 = S[0x74], struct.unpack('<H',S[0x76:0x78])[0], S[0x78], struct.unpack('<I',S[0x84:0x88])[0]
print('X=%08x ctr=%d  keys: b1=%02x w2=%04x b3=%02x d4=%08x' % (X,ctr,k1,k2,k3,k4))
T = X ^ ((ctr+1)&0xffffffff)
def build(num, body, len_key, num_key, tag_pos=(3,7,1,5), num_pos=(0,6), len_pos=(2,4)):
    L=len(body)
    h=bytearray(8)
    for i,p in enumerate(tag_pos): h[p]=(T>>(8*i))&0xff
    nv=(num^num_key)&0xffff; lv=(L^len_key)&0xffff
    h[num_pos[0]]=nv&0xff; h[num_pos[1]]=(nv>>8)&0xff
    h[len_pos[0]]=lv&0xff; h[len_pos[1]]=(lv>>8)&0xff
    b=bytearray(body)
    for i in range(0,len(b),4):
        for j in range(4):
            if i+j<len(b): b[i+j]^=(k4>>(8*j))&0xff
    return bytes(h)+bytes(b), T
tests=[(0x1234,b''),(0x0001,b'\xaa'),(0xbeef,b'\x01\x02'),(0xffff,bytes(range(3))),
       (0x0042,bytes(range(4))),(0x7777,bytes(range(8))),(0x0102,bytes(range(13)))]
for lk in (0, k2):
    print('--- len_key=%04x ---' % lk)
    for num,body in tests:
        e.mu.mem_write(c, S)   # restore state (counter rolls each call)
        frame,T = build(num, body, lk, k2)
        ring=e.alloc(0x800); outb=e.alloc(0x800); numo=e.alloc(8)
        e.mu.mem_write(ring,frame); e.mu.mem_write(outb,b'\0'*0x800)
        gl=e.call_thiscall(0xC78660,c,[ring,0,len(frame)])
        r=e.call_thiscall(0xC78740,c,[ring,0,outb,len(body),numo])
        n=struct.unpack('<H',e.mu.mem_read(numo,2))[0] if r==1 else None
        ob=bytes(e.mu.mem_read(outb,len(body))) if r==1 else b''
        print('  num=%04x L=%2d gl=%s/%d r=%d num=%s body=%s' % (
            num,len(body),gl,len(frame),r,('%04x'%n) if n is not None else '----',
            'OK' if ob==body else ob.hex()))
