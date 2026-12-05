# -*- coding: utf-8 -*-
"""Run the REAL 4002 / 8008 handler (sub_81AE40) - the "leave room" packet.

Both ids land in the same function, so one verifier covers both.  It has a SEH
prologue, so this enters just after it, the same way verify_3002.py does.

What the ledger claims:

    0   4   u32 mode; 0 means "leave normally"
            nonzero jumps to 0x81b5be (the error path)

    mode == 0 then checks this+0x765, this+0x766 and this+0x7e0:
        any nonzero -> switch interface to 14
        all zero    -> sub_596190(this, 3, this)

    .venv/bin/python analysis/verify_4002.py
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP,
                               UC_X86_REG_ECX, UC_X86_REG_EIP,
                               UC_X86_REG_ESP)

from emu import Emu

ENTRY = 0x81AE40
AFTER_SEH = 0x81AE68          # first instruction after the SEH frame is set up
ERROR_PATH = 0x81B5BE
CHKSTK = 0xFE0DD0

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-50s OK %s' % (what, detail))
    else:
        bad += 1
        print('  %-50s FAIL %s' % (what, detail))


def run(payload, flags=(0, 0, 0)):
    """Run sub_81AE40 with the given flags at this+0x765/0x766/0x7e0."""
    e = Emu()
    mu = e.mu
    mu.mem_write(CHKSTK, b'\xC3')
    trace = []
    pushes = []

    def spy(uc, addr, size, _):
        trace.append(addr)
        if addr == 0x596190:
            sp = uc.reg_read(UC_X86_REG_ESP)
            # sub_596190(this, mode, obj)
            rd = lambda o: struct.unpack('<I', bytes(uc.mem_read(sp + o, 4)))[0]
            pushes.append((rd(8), rd(12)))
            return False
        return True

    this = e.alloc(0x2000)
    mgr = e.alloc(0x400)
    vt = e.alloc(0x200)
    # this+0x90 -> vfn[0x5c] returns mgr; mgr's vfn[0x2c] returns a shell
    mu.mem_write(this + 0x90, struct.pack('<I', mgr))
    mu.mem_write(mgr, struct.pack('<I', vt))
    shell = e.alloc(0x400)
    mu.mem_write(vt + 0x5C, struct.pack('<I', 0x10000 | 1))     # placeholder
    # flags the handler reads
    mu.mem_write(this + 0x765, bytes([flags[0]]))
    mu.mem_write(this + 0x766, bytes([flags[1]]))
    mu.mem_write(this + 0x7E0, struct.pack('<I', flags[2]))

    P = e.alloc(0x400)
    mu.mem_write(P, payload)

    mu.hook_add(UC_HOOK_CODE, spy, begin=ENTRY, end=ENTRY + 0x800)

    # enter after the SEH prologue, with a fabricated frame
    sp = e.esp0
    for a in (len(payload), P):
        sp -= 4
        mu.mem_write(sp, struct.pack('<I', a))
    mu.mem_write(sp - 4, struct.pack('<I', 0x11111111))
    mu.reg_write(UC_X86_REG_ESP, sp - 4)
    mu.reg_write(UC_X86_REG_ECX, this)
    # [ebp-0xc] must be a valid handler record; null is fine for our purposes
    mu.reg_write(UC_X86_REG_EBP, sp + 0x200)
    try:
        mu.emu_start(AFTER_SEH, 0x11111111, count=200000)
    except UcError:
        pass
    return trace, pushes


def main():
    print('=== 4002 / 8008 sub_81AE40 - leave room ===')
    print()

    # mode 0 on the normal path
    trace, pushes = run(struct.pack('<I', 0))
    check('mode 0 does not take the error branch',
          ERROR_PATH not in trace)
    check('it reaches the interface switch', len(pushes) > 0, str(pushes))

    print()
    # mode != 0 must divert to the error path
    trace2, _ = run(struct.pack('<I', 1))
    check('mode 1 goes to the error path at 0x81b5be',
          ERROR_PATH in trace2,
          'reached' if ERROR_PATH in trace2 else 'never reached')

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
