# -*- coding: utf-8 -*-
"""Run the REAL 4002 / 8008 handler (sub_81AE40) and check the mode fork.

Both ids land in the same function, so one verifier covers both.

sub_81AE40 opens with a SEH frame (mov eax, fs:[0]) that unicorn's x86 can't
run, so this fabricates the frame and enters at 0x81AE68, where the payload
cursor gets set up.

What the machine actually does with payload[0..3]:

    0x81AE8F  cmp [ebp-0x14], 0
    0x81AE93  jne 0x81B5BE        -> not 0, fork again
    0x81B5BE  cmp [ebp-0x14], 1
    0x81B5C2  jne 0x81B84F        -> not 1 either, third path

So mode is a three-way selector (0 / 1 / 2+), not a boolean.  An earlier note
in the ledger called anything nonzero an "error path"; that was wrong and this
script pins down the real fork points.

    .venv/bin/python analysis/verify_4002.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX,
                               UC_X86_REG_ESP)

from emu import Emu

ENTRY = 0x81AE68          # past the SEH frame: mov [ebp-0x1e8], ecx
MODE1 = 0x81B5BE          # the "mode != 0" continuation
MODE2 = 0x81B84F          # the "mode != 1" continuation
MODE0 = 0x81AE99          # the "mode == 0" body

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-52s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-52s FAIL %s' % (what, detail))


def run(payload, stop_at):
    """Run sub_81AE40 until it reaches stop_at; report whether it did."""
    e = Emu()
    mu = e.mu
    mu.mem_write(0xFE0DD0, b'\xC3')          # __chkstk
    this = e.alloc(0x2000)
    P = e.alloc(0x400)
    mu.mem_write(P, payload)

    base = e.esp0 - 0x1000
    mu.mem_write(base + 8, struct.pack('<I', P))
    mu.mem_write(base + 12, struct.pack('<I', len(payload)))
    mu.reg_write(UC_X86_REG_EBP, base)
    mu.reg_write(UC_X86_REG_ESP, base - 0x2000)
    mu.reg_write(UC_X86_REG_ECX, this)

    hit = []
    trace = []

    def spy(uc, addr, size, _):
        trace.append(addr)
        if addr == stop_at:
            hit.append(addr)
            uc.emu_stop()
            return False
        return True

    mu.hook_add(UC_HOOK_CODE, spy, begin=ENTRY, end=0x81B900)
    try:
        mu.emu_start(ENTRY, 0x11111111, count=200000)
    except UcError:
        pass
    return bool(hit), trace


def main():
    print('=== 4002 / 8008 sub_81AE40 - leave room ===')
    print()

    # mode 0 -> the normal body, which reads its flags and switches interface
    ok0, t0 = run(struct.pack('<I', 0), MODE0)
    check('mode 0 reaches the normal body at 0x81ae99', ok0)
    check('mode 0 never reaches 0x81b5be', MODE1 not in t0)

    print()
    # mode 1 -> its own path
    ok1, t1 = run(struct.pack('<I', 1), MODE1)
    check('mode 1 reaches 0x81b5be', ok1,
          'then 0x81b84f reached: %s' % (MODE2 in t1))

    print()
    # mode 2 -> straight to the third path
    ok2, t2 = run(struct.pack('<I', 2), MODE2)
    check('mode 2 reaches 0x81b84f directly', ok2)
    check('mode 2 skips 0x81ae99', MODE0 not in t2)

    print()
    check('mode is a three-way selector, not a boolean',
          ok0 and ok1 and ok2)

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
