# -*- coding: utf-8 -*-
"""Run the REAL sub_71A0B0 under unicorn and check the 6077 field mapping.

The decompiler says payload[4] -> +3916 and payload[8] -> +3912, and that
+3916/+3912 are the SP/BP cells (because 1416 + 625*4 = 3916).  This runs the
actual machine code with a stubbed player-data block and stubbed UI setter, so
the offsets are verified against the binary instead of the pseudocode.

Usage:  python3 analysis/verify_6077.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP,
                               UC_X86_REG_ESP)

from emu import Emu

FN = 0x71A0B0
SETTER = 0xC440E0
VT_SLOT = 0x5C          # vfn[23] - note: BYTE offset, not index*4
FIELD_SP = 3916         # v12 + 1416 + 625*4
FIELD_BP = 3912         # v12 + 1416 + 624*4


def main():
    e = Emu()
    mu = e.mu
    # sub_71A0B0 only formats SP when dword_11B68F4 == 0 (it is the "hide
    # stats" switch, set non-zero in the shipped image); force it so the
    # text-formatting path runs too.
    mu.mem_write(0x11B68F4, b'\0\0\0\0')
    datablk = e.alloc(0x8000)
    thisptr = e.alloc(0x200)
    fake = e.alloc(0x200)
    vt = e.alloc(0x400)
    slot = e.alloc(4)

    def stub(fn, value=0):
        """__thiscall getter with no args: set EAX, pop just the return addr."""
        def hook(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            uc.reg_write(UC_X86_REG_EAX, value)
            uc.reg_write(UC_X86_REG_EIP,
                         struct.unpack('<I', uc.mem_read(sp, 4))[0])
            uc.reg_write(UC_X86_REG_ESP, sp + 4)
        mu.hook_add(UC_HOOK_CODE, hook, begin=fn, end=fn)

    stub(slot, datablk)
    mu.mem_write(fake, struct.pack('<I', vt))
    mu.mem_write(vt + VT_SLOT, struct.pack('<I', slot))
    mu.mem_write(thisptr + 36 * 4, struct.pack('<I', fake))
    mu.mem_write(thisptr + 50 * 4, struct.pack('<I', 0x1111))
    mu.mem_write(thisptr + 51 * 4, struct.pack('<I', 0x2222))

    payload = e.alloc(0x40)
    mu.mem_write(payload, struct.pack('<III', 0xDEAD, 1234, 5678))
    e.call_thiscall(FN, thisptr, [payload, 12])

    sp = struct.unpack('<I', mu.mem_read(datablk + FIELD_SP, 4))[0]
    bp = struct.unpack('<I', mu.mem_read(datablk + FIELD_BP, 4))[0]

    print('real sub_71A0B0, payload = (0xDEAD, 1234, 5678)')
    print('  [0] 0xDEAD -> discarded                 (by design)')
    print('  [1] 1234   -> +3916 = %-6d  %s'
          % (sp, 'OK' if sp == 1234 else 'MISMATCH'))
    print('  [2] 5678   -> +3912 = %-6d  %s'
          % (bp, 'OK' if bp == 5678 else 'MISMATCH'))

    ok = sp == 1234 and bp == 5678
    print('\n%s' % ('ALL PASS' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
