# -*- coding: utf-8 -*-
"""Brute-force the S->C header layout by checking GetPacketLen AND DecodePacket together.
Fresh emulator per hypothesis; the tag is fixed at (3,7,1,5) with value X^(ctr+1)."""
import struct, sys, itertools, os, contextlib
sys.path.insert(0,'analysis')
from emu import Emu
SKEY, CKEY = 0x11223344, 0x55667788
TAG_POS=(3,7,1,5)
NUM, LEN = 0x1234, 3
BODY = b'\x11\x22\x33'

def mk():
    e=Emu(); c=e.alloc(0x200)
    e.call_thiscall(0xC73070,c,[SKEY,CKEY])
    e.mu.mem_write(c+4,struct.pack('<I',1)); e.mu.mem_write(c+8,struct.pack('<I',1))
    S=bytes(e.mu.mem_read(c,0x100))
    ring=e.alloc(0x8000); outb=e.alloc(0x8000); numo=e.alloc(4)
    return dict(e=e,c=c,S=S,ring=ring,outb=outb,numo=numo,
                X=struct.unpack('<I',S[0x54:0x58])[0], ctr=struct.unpack('<I',S[0x90:0x94])[0],
                K2=struct.unpack('<H',S[0x5e:0x60])[0], r2=struct.unpack('<H',S[0x76:0x78])[0],
                K4=struct.unpack('<I',S[0x68:0x6c])[0], r4=struct.unpack('<I',S[0x84:0x88])[0])

def xor_body(b,k4):
    o=bytearray(b); i,rem=0,len(b)
    while rem>=4:
        for j in range(4): o[i+j]^=(k4>>(8*j))&0xff
        i+=4; rem-=4
    return bytes(o)

g = mk()
print('X=%08x ctr=%08x K2=%04x r2=%04x K4=%08x r4=%08x' % (g['X'],g['ctr'],g['K2'],g['r2'],g['K4'],g['r4']))

def attempt(num_pos, num_key, len_pos, len_key):
    s = mk(); e=s['e']
    T = s['X'] ^ ((s['ctr']+1)&0xffffffff)
    h = bytearray(8)
    for k,p in enumerate(TAG_POS): h[p] = (T>>(8*k))&0xff
    h[num_pos[0]] = (NUM & 0xff) ^ (num_key & 0xff)
    h[num_pos[1]] = ((NUM>>8) & 0xff) ^ ((num_key>>8)&0xff)
    h[len_pos[0]] = (LEN & 0xff) ^ (len_key & 0xff)
    h[len_pos[1]] = ((LEN>>8) & 0xff) ^ ((len_key>>8)&0xff)
    frame = bytes(h) + xor_body(BODY, s['r4'])
    e.mu.mem_write(s['ring'], frame)
    with open(os.devnull,'w') as dn, contextlib.redirect_stdout(dn):
        try:
            gl = e.call_thiscall(0xC78660, s['c'], [s['ring'], 0, len(frame)])
        except Exception:
            gl = None
    ok_len = (gl == len(frame))
    body_wire = frame[8:8+LEN]
    e.mu.mem_write(s['outb'], body_wire+b'\0'*(0x8000-len(body_wire)))
    with open(os.devnull,'w') as dn, contextlib.redirect_stdout(dn):
        try:
            r = e.call_thiscall(0xC78740, s['c'], [s['ring'], 0, s['outb'], LEN, s['numo']])
        except Exception:
            r = None
    num = struct.unpack('<H', e.mu.mem_read(s['numo'],2))[0] if r==1 else None
    ob = bytes(e.mu.mem_read(s['outb'], LEN)) if r==1 else None
    return ok_len, gl, r, num, ob

free = (0,2,4,6)
keyopts = [('plain',0x0000),('^K2',g['K2']),('^r2',g['r2']),('^K2^r2',g['K2']^g['r2'])]
print('\nsweep: num_pos x num_key x len_pos x len_key')
found=[]
for np_ in itertools.permutations(free,2):
    for lenp in itertools.permutations([p for p in free if p not in np_],2):
        for nk_lbl,nk in keyopts:
            for lk_lbl,lk in keyopts:
                ok_len, gl, r, num, ob = attempt(np_, nk, lenp, lk)
                if ok_len and r==1 and num==NUM and ob==BODY:
                    found.append((np_,nk_lbl,lenp,lk_lbl))
                    print('PASS num%slabel lo@%d hi@%d | len lo@%d hi@%d' % (np_[0],np_[1],lenp[0],lenp[1]))
print('\ntotal:',len(found))
