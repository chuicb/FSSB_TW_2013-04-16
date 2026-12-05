# -*- coding: utf-8 -*-
"""Capture exactly what the real sub_C72AF0 writes to the socket during handshake.

We stub sub_C79280 (WSASend wrapper) and dump the WSABUF contents.
"""
import sys, struct
sys.path.insert(0,'analysis')
from emu import Emu
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import *

e = Emu()
mu = e.mu

CAP = {}
def hook_wsasend(uc, addr, size, ud):
    sp = uc.reg_read(UC_X86_REG_ESP)
    def rd(o): return struct.unpack('<I', uc.mem_read(sp+o,4))[0]
    # __thiscall(this=SOCKET*, lpBuffers, cnt, lpSent, flags, ov, cr)  -> stdcall, callee pops
    bufs, cnt = rd(4), rd(8)
    b = struct.unpack('<II', uc.mem_read(bufs, 8))
    CAP['data'] = bytes(uc.mem_read(b[0], b[1]))
    uc.reg_write(UC_X86_REG_EAX, 1)   # TRUE
    uc.reg_write(UC_X86_REG_EIP, rd(0))
    uc.reg_write(UC_X86_REG_ESP, sp + 4 + 6*4)   # thiscall stdcall: ret + 6 stack args
mu.hook_add(UC_HOOK_CODE, hook_wsasend, begin=0xC79280, end=0xC79280)

cli = e.alloc(0x8300)
sock = e.alloc(0x20)
mu.mem_write(cli + 8, struct.pack('<I', sock))     # [+8] = SOCKET object
mu.mem_write(cli + 4, struct.pack('<I', 1))        # connected
mu.mem_write(cli + 0x805C, b'\0'*0x200)            # coder at +32860

print('=== initial state: coder[+4]=0, coder[+8]=0 (handshake) ===')
e.call_thiscall(0xC72AF0, cli, [10, 0, 0, 0])
print('  #10 ->', CAP['data'].hex(' ') if 'data' in CAP else '<nothing sent>')

# now mimic what ProcessCoderPacket does before replying #12
mu.mem_write(cli + 0x805C + 4, struct.pack('<I', 1))   # allow encode
mu.mem_write(cli + 0x805C + 8, struct.pack('<I', 1))   # framing mode
e.call_thiscall(0xC73070, cli + 0x805C, [0x11223344, 0x55667788])
print('=== after init (coder[+4]=1, coder[+8]=1) ===')
e.call_thiscall(0xC72AF0, cli, [12, 0, 0, 0])
print('  #12 ->', CAP['data'].hex(' ') if 'data' in CAP else '<nothing sent>')
