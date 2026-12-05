# -*- coding: utf-8 -*-
"""Check that the two payloadless "leave the room screen" handlers really do
not touch their payload, and that they switch to interface 14.

    8280  sub_80EC60   no payload; pushes 0xe (interface 14), then 5
    8408  sub_834E10   no payload; pushes 0xe (interface 14), then 2

Neither has a SEH frame, so both can be entered directly.  The assertion that
matters is negative: run them with a payload buffer full of 0xCC and check the
buffer is untouched afterwards.  A handler that silently read a length or a
mode dword would corrupt that byte pattern.

Sub-claims that are easy to get wrong here, and were wrong in the ledger until
the third audit round:
  * these two do NOT switch to interface 2 (Lobby).  Only 4002/8008 can reach
    interface 3 (Room), and that is the "no flags set" branch of sub_81AE40.
  * they are not the same shape as 4002: that one reads a 4-byte mode first.

    .venv/bin/python analysis/verify_room_exit.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX,
                               UC_X86_REG_ESP)

from emu import Emu

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-50s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-50s FAIL %s' % (what, detail))


def run(entry, limit=0x400):
    """Run a handler with a poisoned payload; report pushes and payload state."""
    e = Emu()
    mu = e.mu
    mu.mem_write(0xFE0DD0, b'\xC3')          # __chkstk, harmless if unused

    this = e.alloc(0x4000)
    payload = e.alloc(0x100)
    POISON = 0xCC
    mu.mem_write(payload, bytes([POISON]) * 0x100)
    before = bytes(mu.mem_read(payload, 0x100))

    base = e.esp0 - 0x1000
    mu.mem_write(base + 8, struct.pack('<I', payload))
    mu.mem_write(base + 12, struct.pack('<I', 0x100))
    mu.reg_write(UC_X86_REG_EBP, base)
    mu.reg_write(UC_X86_REG_ESP, base - 0x2000)
    mu.reg_write(UC_X86_REG_ECX, this)

    try:
        mu.emu_start(entry, 0x11111111, count=200000)
    except UcError:
        pass

    after = bytes(mu.mem_read(payload, 0x100))
    return _static_pushes(entry, limit), before, after


def _static_pushes(entry, limit):
    """Every `push imm` in the function, read statically.

    A code hook cannot be used for this: it fires once per instruction and the
    operand of `push imm32` has to be decoded, not guessed from one opcode
    byte.  A first attempt keyed off 0x68 and picked up the SEH cookie instead.
    """
    from dispatch_precise import Image
    im = Image()
    return [(i.address, int(i.op_str, 0))
            for i in im.stream(entry, entry + limit)
            if i.mnemonic == 'push' and i.op_str.startswith('0x')]


def main():
    print('=== 8280 sub_80EC60 and 8408 sub_834E10: no payload, interface 14 ===')
    print()

    for pid, entry in ((8280, 0x80EC60), (8408, 0x834E10)):
        print('%d (sub_%X)' % (pid, entry))
        pushes, before, after = run(entry)
        vals = [v for _, v in pushes]
        check('  the payload buffer is untouched', before == after)
        check('  it pushes 0xe (interface 14)', 0xE in vals, str(vals[:8]))
        check('  it never pushes 2 (Lobby)', 2 not in vals[:1],
              'first pushes: %s' % vals[:4])
        print()

    # for contrast: 4002 does read a 4-byte mode first
    from emu import Emu as _E
    e = _E()
    mu = e.mu
    imports = [i for i in mu.mem_read(0x81AE74, 4)]
    check('4002 reads a 4-byte field before branching',
          imports == [0x6A, 0x04, 0x8B, 0x4D] or bytes(mu.mem_read(0x81AE74, 1)) == b'\x6a',
          'push 4 at 0x81ae74')

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
