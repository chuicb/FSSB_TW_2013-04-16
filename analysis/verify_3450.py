# -*- coding: utf-8 -*-
"""Run the REAL 3450 composer (sub_709BA0) instead of only reading it.

The ledger carried 3450 as grade A on static evidence alone - `add al,1` at
0x709BC0 and `push 1` at 0x709BE9 were read but never executed.

sub_709BA0(this, mode) builds a one-byte payload and sends it as id 0x0D7A
(3450) through sub_C6E600.

Reading the send arguments off the stack does not work here: at 0x709C27 the
id has only just been pushed, and by the time all three are in place the frame
has already been rewritten.  Instead this watches 0x709C31, the instruction
right after the send returns, and reads the builder's own buffer:

    [ebp-0x2010]  start of the payload buffer
    [ebp-0x2018]  running write cursor, so length = cursor - start

That is the exact byte range sub_C6E600 was handed.

    .venv/bin/python analysis/verify_3450.py
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import UC_X86_REG_EBP

from emu import Emu

ENTRY = 0x709BA0
AFTER_SEND = 0x709C31       # first instruction after `call sub_C6E600`


BUF_BASE = -0x2010
BUF_CURSOR = -0x2018


def run(mode):
    """Call sub_709BA0(mode); return (length, payload) the send was given."""
    e = Emu()
    mu = e.mu
    seen = {}

    def after_send(uc, addr, size, _):
        ebp = uc.reg_read(UC_X86_REG_EBP)
        base = ebp + BUF_BASE
        cur = struct.unpack('<I', bytes(uc.mem_read(ebp + BUF_CURSOR, 4)))[0]
        n = cur - base
        seen['len'] = n
        try:
            seen['data'] = bytes(uc.mem_read(base, n))
        except UcError:
            seen['data'] = None
        return True

    mu.hook_add(UC_HOOK_CODE, after_send, begin=AFTER_SEND, end=AFTER_SEND)
    this = e.alloc(0x4000)
    try:
        e.call_thiscall(ENTRY, this, [mode])
    except UcError:
        pass
    return seen


def main():
    bad = 0

    def check(what, cond, detail=''):
        nonlocal bad
        if cond:
            print('  %-44s OK %s' % (what, detail))
        else:
            bad += 1
            print('  %-44s FAIL %s' % (what, detail))

    print('3450 sub_709BA0 - one byte, (mode + 1) & 0xFF')
    print()

    for mode in (0, 1, 2, 3, 4, 0x10, 0xFE, 0xFF, 0x100, 0x120):
        want = (mode + 1) & 0xFF
        got = run(mode)
        data = got.get('data')
        check('mode 0x%02X -> 0x%02X' % (mode, want),
              data == bytes([want]),
              'got %s' % (data.hex() if data else 'never reached the send'))

    print()
    got = run(5)
    check('the send length is exactly 1', got.get('len') == 1,
          str(got.get('len')))

    print()
    print('=== the Python implementation must agree with the machine ===')
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'server'))
    from fssb.room_list import ack_payload
    for mode in (0, 1, 2, 3, 4, 0xFE, 0xFF, 0x100, 0x120):
        got = run(mode)
        check('fssb.room_list.ack_payload(0x%02X)' % mode,
              got.get('data') == ack_payload(mode),
              'machine %s vs python %s'
              % (got.get('data').hex() if got.get('data') else None,
                 ack_payload(mode).hex()))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
