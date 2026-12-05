#!/usr/bin/env python3
"""Emulate CTCPPacketCoder::Encode/Decode to confirm the wire layout empirically."""
import struct, sys
from unicorn import *
from unicorn.x86_const import *

DATA = open('FreeStyleU_DEVM.exe', 'rb').read()


def pe_sections():
    e_lfanew = struct.unpack_from('<I', DATA, 0x3C)[0]
    nsec = struct.unpack_from('<H', DATA, e_lfanew + 6)[0]
    opt = e_lfanew + 24
    ib = struct.unpack_from('<I', DATA, opt + 28)[0]
    out = []
    so = opt + struct.unpack_from('<H', DATA, e_lfanew + 20)[0]
    for i in range(nsec):
        o = so + 40 * i
        name = DATA[o:o + 8].rstrip(b'\0').decode()
        vsize, va, rsize, raw = struct.unpack_from('<IIII', DATA, o + 8)
        if raw == 0 or raw + min(vsize, rsize) > len(DATA):
            continue
        out.append((name, ib + va, vsize, raw, rsize))
    return ib, out, struct.unpack_from('<I', DATA, opt + 16)[0]


IB, SECS, SIZEIMAGE = pe_sections()
STACK = 0x2000000
STACKSZ = 0x100000
HEAP = 0x5000000
HEAPSZ = 0x400000
MEMCPY = 0xFE0CC4


TRAP = 0xDE00000


def setup():
    mu = Uc(UC_ARCH_X86, UC_MODE_32)
    def mapall(base, size):
        mu.mem_map(base & ~0xFFF, ((size + (base & 0xFFF)) + 0xFFF) & ~0xFFF)
    for name, va, vsize, raw, rsize in SECS:
        if vsize == 0 or name in ('.rsrc', '.export', '.import'):
            continue
        mapall(va, max(vsize, rsize))
        mu.mem_write(va, DATA[raw:raw + min(vsize or rsize, rsize)])
    mapall(STACK, STACKSZ)
    mapall(HEAP, HEAPSZ)
    mu.mem_write(0x11A8344, b'\0\0\0\0')  # __security_cookie
    mu.mem_map(TRAP, 0x1000)
    mu.mem_write(TRAP, b'\xf4')             # hlt -> emulation stops here
    return mu


def memcpy_hook(mu, addr, size, ud):
    esp = mu.reg_read(UC_X86_REG_ESP)
    dst, src, n = struct.unpack('<III', mu.mem_read(esp + 4, 12))
    data = bytes(mu.mem_read(src, n))
    mu.mem_write(dst, data)
    mu.reg_write(UC_X86_REG_EAX, dst)
    mu.reg_write(UC_X86_REG_ESP, esp + 4)
    mu.reg_write(UC_X86_REG_EIP, struct.unpack('<I', mu.mem_read(esp, 4))[0])


def call(mu, fn, ecx, args, timeout=200000):
    """__thiscall-like call: push args, ecx=this; stop at the return address."""
    mu.reg_write(UC_X86_REG_ECX, ecx)
    sp = STACK + STACKSZ - 0x1000
    frame = struct.pack('<I', TRAP)          # return address (lowest address)
    for a in args:                           # arg1 .. argN
        frame += struct.pack('<I', a)
    mu.mem_write(sp, frame)
    mu.reg_write(UC_X86_REG_ESP, sp)
    mu.reg_write(UC_X86_REG_EBP, sp)
    # tolerate `ret N` in callee: run to TRAP, or stop as soon as EIP leaves
    # the .text range of the target function (ret N / jump table)
    try:
        mu.emu_start(fn, TRAP, count=timeout)
    except UcError as e:
        if str(e) != 'Invalid memory fetch':
            raise
    return mu


if __name__ == '__main__':
    for a in (b'',):
        pass
