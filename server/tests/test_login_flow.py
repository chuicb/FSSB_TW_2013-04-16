# -*- coding: utf-8 -*-
"""Ground truth for packet 3005: run the *real* client functions under unicorn
and compare with fssb.login.build() byte for byte.

The decompiled sub_7121C0 reads as 66 bytes because Hex-Rays lost the tail; the
machine code writes 74.  This test is what fixes the length, so keep it.
"""
import struct
import sys

sys.path.insert(0, 'server')
sys.path.insert(0, 'analysis')

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_EAX

from emu import Emu
from fssb.login import Login, build, parse, SIZE

fail = []


def check(name, cond, extra=''):
    print('  %-52s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
    if not cond:
        fail.append(name)


def make_emu():
    e = Emu()
    mu = e.mu

    def stub_ret4(fn):
        def h(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            uc.reg_write(UC_X86_REG_EAX, 0)
            uc.reg_write(UC_X86_REG_EIP,
                         struct.unpack('<I', uc.mem_read(sp, 4))[0])
            uc.reg_write(UC_X86_REG_ESP, sp + 8)   # ret + 1 dword
        mu.hook_add(UC_HOOK_CODE, h, begin=fn, end=fn)

    stub_ret4(0xFE0DD0)          # __chkstk
    captured = {}

    def hook_send(uc, addr, size, ud):
        # sub_C6E600 is __cdecl: [sp]=ret, [sp+4]=id, [sp+8]=len, [sp+12]=ptr
        sp = uc.reg_read(UC_X86_REG_ESP)
        pid = struct.unpack('<I', uc.mem_read(sp + 4, 4))[0]
        ln = struct.unpack('<I', uc.mem_read(sp + 8, 4))[0]
        ptr = struct.unpack('<I', uc.mem_read(sp + 12, 4))[0]
        captured.update(pid=pid, len=ln,
                        data=bytes(uc.mem_read(ptr, ln)) if ln and ptr else b'')
        uc.reg_write(UC_X86_REG_EAX, 0)
        uc.reg_write(UC_X86_REG_EIP,
                     struct.unpack('<I', uc.mem_read(sp, 4))[0])
        uc.reg_write(UC_X86_REG_ESP, sp + 4 + 12)
    mu.hook_add(UC_HOOK_CODE, hook_send, begin=0xC6E600, end=0xC6E600)
    return e, mu, captured


def main():
    print('=== real machine code vs fssb.login ===')
    e, mu, captured = make_emu()
    acct = e.alloc(0x40)
    mu.mem_write(acct, b'testacct')
    pw = e.alloc(0x40)
    mu.mem_write(pw, b'testpw')
    mu.mem_write(0x11B6A99, b'\x00')     # force the short variant

    cases = (
        (0, 0x7121C0, [acct, pw, 11, 22, 0]),
        (1, 0x7125E0, [acct, pw, 11, 22, 33, 44, 55]),
    )
    for variant, fn, args in cases:
        captured.clear()
        e.call_thiscall(fn, 0, args)
        real = captured['data']
        mine = build(Login(account='testacct', password='testpw', variant=variant,
                           a3=11, a4=22, a5=33, a6=44, a7=55))
        norm = bytearray(real)
        if variant == 0:
            # bytes 4..7 are left uninitialised by the client; ignore them
            struct.pack_into('<I', norm, 4, 0)
        check('sub_%06X sends id 3005' % fn, captured['pid'] == 3005,
              '(%s)' % captured['pid'])
        check('sub_%06X sends %d bytes' % (fn, SIZE),
              captured['len'] == SIZE, '(%d)' % captured['len'])
        check('model matches sub_%06X' % fn, bytes(norm) == mine)
        lg = parse(real)
        check('parse(sub_%06X) recovers the credentials' % fn,
              lg is not None and lg.account == 'testacct'
              and lg.password == 'testpw' and lg.variant == variant)

    print('\n=== the 0/1 tag really selects the variant ===')
    a = build(Login(account='x', variant=0))
    b = build(Login(account='x', variant=1))
    check('variant tag is at offset 0', a[0] == 0 and b[0] == 1)
    check('variant 0 tail is -1,-1',
          a[66:74] == b'\xff' * 8, a[66:74].hex(' '))
    check('variant 1 tail is a5,a6', b[66:74] == struct.pack('<II', 0, 0))

    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
