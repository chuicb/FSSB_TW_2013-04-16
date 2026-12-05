# -*- coding: utf-8 -*-
"""Unicorn harness for running the REAL CTCPPacketCoder code from FreeStyleU_DEVM.exe.

Conventions that matter:
  * every stubbed import follows the real ABI: cdecl imports are followed by
    `add esp,N` in the caller, so the hook only pops the return address;
    stdcall imports (GetLocalTime) clean their own args.
"""
import pefile, struct
from unicorn import *
from unicorn.x86_const import *

class Emu:
    def __init__(self, path='FreeStyleU_DEVM.exe'):
        self.pe = pefile.PE(path)
        self.base = self.pe.OPTIONAL_HEADER.ImageBase
        self.size = self.pe.OPTIONAL_HEADER.SizeOfImage
        self.mu = Uc(UC_ARCH_X86, UC_MODE_32)
        self.mu.mem_map(self.base, (self.size + 0xfff) & ~0xfff)
        for s in self.pe.sections:
            d = s.get_data()
            if d: self.mu.mem_write(self.base + s.VirtualAddress, d)
        self.STACK = 0x10000000
        self.mu.mem_map(self.STACK, 0x100000)
        self.esp0 = self.STACK + 0x80000
        self.HEAP = 0x20000000
        self.mu.mem_map(self.HEAP, 0x4000000)
        self.hp = self.HEAP + 0x10000
        self._hooks()
    def alloc(self, n, zero=True):
        a = (self.hp + 0xf) & ~0xf
        self.hp = a + n + 0x10
        if zero: self.mu.mem_write(a, b'\0' * n)
        return a
    def _hooks(self):
        mu = self.mu
        def rd32(sp, off): return struct.unpack('<I', mu.mem_read(sp + off, 4))[0]
        def pop_ret(uc, sp):
            uc.reg_write(UC_X86_REG_EIP, rd32(sp, 0))
            uc.reg_write(UC_X86_REG_ESP, sp + 4)
        def hook_memcpy(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            dst, src, n = rd32(sp,4), rd32(sp,8), rd32(sp,12)
            if n: uc.mem_write(dst, bytes(uc.mem_read(src, n)))
            pop_ret(uc, sp)                       # caller does add esp,0xc
        def hook_sprintf(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            dst, fmt = rd32(sp,4), rd32(sp,8)
            try: f = bytes(uc.mem_read(fmt,120)).split(b'\0')[0].decode('latin1')
            except UcError: f = ''
            args = [rd32(sp,12+4*i) for i in range(8)]
            ai=0; out=[]; i=0
            while i < len(f):
                if f[i]=='%':
                    j=i+1
                    while j<len(f) and f[j] in '0123456789': j+=1
                    w=f[i+1:j]; c=f[j] if j<len(f) else 'u'
                    if c=='u': out.append(('%'+w+'u')%args[ai]); ai+=1
                    i=j+1
                else: out.append(f[i]); i+=1
            try: uc.mem_write(dst, ''.join(out).encode('latin1')[:1020])
            except UcError: pass
            uc.reg_write(UC_X86_REG_EAX, dst)
            pop_ret(uc, sp)
        def hook_getlocaltime(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            uc.mem_write(rd32(sp,4), b'\0'*16)
            uc.reg_write(UC_X86_REG_EIP, rd32(sp,0))
            uc.reg_write(UC_X86_REG_ESP, sp + 8)  # stdcall, 1 arg
        def hook_getgamelog(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            uc.reg_write(UC_X86_REG_EAX, 0x12085A0)
            pop_ret(uc, sp)
        # patch the import thunks so accidental execution is harmless
        mu.mem_write(0xFE0C9C, b'\xC3')          # __security_check_cookie (fastcall)
        mu.mem_write(0xFD5CC0, b'\xC3')          # nullsub_28 / ostream writer (cdecl)
        mu.mem_write(0xFE0CC4, b'\xC3')          # memcpy thunk
        mu.mem_write(0xFE0CB8, b'\xC3')          # memset thunk
        def hook_memset(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            dst, val, n = rd32(sp,4), rd32(sp,8), rd32(sp,12)
            if n: uc.mem_write(dst, bytes([val & 0xff]) * n)
            pop_ret(uc, sp)                       # caller does add esp,0xc
        mu.hook_add(UC_HOOK_CODE, hook_memcpy,      begin=0xFE0CC4, end=0xFE0CC4)
        mu.hook_add(UC_HOOK_CODE, hook_memset,      begin=0xFE0CB8, end=0xFE0CB8)
        mu.hook_add(UC_HOOK_CODE, hook_sprintf,     begin=0xFE0CB2, end=0xFE0CB2)
        mu.hook_add(UC_HOOK_CODE, hook_getlocaltime,begin=0xF63900, end=0xF63900)
        mu.hook_add(UC_HOOK_CODE, hook_getgamelog,  begin=0xC73060, end=0xC73060)
    def call_thiscall(self, fn, this, args=()):
        mu = self.mu
        sp = self.esp0
        for a in reversed(args):
            sp -= 4; mu.mem_write(sp, struct.pack('<I', a & 0xffffffff))
        sp -= 4; mu.mem_write(sp, struct.pack('<I', 0x11111111))
        mu.reg_write(UC_X86_REG_ESP, sp)
        mu.reg_write(UC_X86_REG_ECX, this)
        try:
            mu.emu_start(fn, 0x11111111, count=500000)
        except UcError:
            pass
        return mu.reg_read(UC_X86_REG_EAX)
