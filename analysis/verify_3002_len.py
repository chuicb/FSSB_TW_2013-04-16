# -*- coding: utf-8 -*-
"""Does a 12-byte kind-0 payload behave the same as a 16-byte one?

The ledger says "length 16, or 12 when the view is 2 or 10".  That phrasing
suggests 12 is required in those cases.  Running the real handler shows
something more uncomfortable:

  * views 1 / 3 / 4 read the field dword.  Feed them 12 bytes and the handler
    does NOT complain - it copies whatever follows the payload and stores it at
    this+572.  A silent wrong value.
  * views 2 / 10 never read it, so 12 and 16 behave identically.

Conclusion: a server should always emit 16 bytes.  12 is at best pointless and
at worst a silent corruption.  This script encodes that.

    .venv/bin/python analysis/verify_3002_len.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX,
                               UC_X86_REG_ESP)

from emu import Emu

ENTRY = 0x709E4B
CHKSTK = 0xFE0DD0
THIS_VIEW = 648
THIS_FIELD = 572

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-52s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-52s FAIL %s' % (what, detail))


def run(e, mode, sub, field, plen):
    mu = e.mu
    this = e.alloc(0x2000)
    payload = e.alloc(0x100)
    raw = struct.pack('<IIII', mode, 0, sub, field)[:plen]
    mu.mem_write(payload, raw)

    base = e.esp0 - 0x20000
    mu.mem_write(base - 0x8484, struct.pack('<I', this))
    mu.mem_write(base + 8, struct.pack('<I', payload))
    mu.mem_write(base + 12, struct.pack('<I', plen))
    mu.reg_write(UC_X86_REG_EBP, base)
    mu.reg_write(UC_X86_REG_ESP, base - 0x40)
    mu.reg_write(UC_X86_REG_ECX, this)
    try:
        mu.emu_start(ENTRY, 0x11111111, count=400000)
    except UcError:
        pass
    view = struct.unpack('<I', mu.mem_read(this + THIS_VIEW, 4))[0]
    fl = struct.unpack('<I', mu.mem_read(this + THIS_FIELD, 4))[0]
    return view, fl


def main():
    e = Emu()
    e.mu.mem_write(CHKSTK, b'\xC3')
    FIELD = 0xCAFE

    print('sub_709E00 kind-0: 16-byte vs 12-byte payload')
    print()
    print('  %-4s %-6s %-6s %-10s %-10s' % ('sub', 'view', 'len', 'view out', 'field out'))
    rows = {}
    for sub in range(4):
        for plen in (16, 12):
            view, fl = run(e, 0, sub, FIELD, plen)
            rows[(sub, plen)] = (view, fl)
            print('  %-4d %-6s %-6d %-10d 0x%08X'
                  % (sub, '', plen, view, fl))
        print()

    print('views 0,2,3 read the field; view 1 does not')
    for sub in (0, 2, 3):
        v16, f16 = rows[(sub, 16)]
        v12, f12 = rows[(sub, 12)]
        check('sub=%d view is stable across lengths' % sub, v16 == v12,
              '%d vs %d' % (v16, v12))
        check('sub=%d reads the field when 16 bytes are sent' % sub,
              f16 == FIELD, '0x%08X' % f16)
        check('sub=%d silently yields 0 when 12 bytes are sent' % sub,
              f12 == 0, '0x%08X' % f12)

    v16, f16 = rows[(1, 16)]
    v12, f12 = rows[(1, 12)]
    check('sub=1 (view 2) ignores the field either way',
          v16 == v12 == 2 and f16 == 0 and f12 == 0,
          'view %d/%d field 0x%X/0x%X' % (v16, v12, f16, f12))

    # the model must agree with the machine
    from fssb import room_list
    for sub in range(4):
        v = room_list.ChannelList(kind=0, mode=0, sub=sub).view
        check('model view for sub=%d matches the machine' % sub,
              v == rows[(sub, 16)][0], '%s vs %d' % (v, rows[(sub, 16)][0]))

    print()
    print('=> a server should always send 16 bytes; 12 buys nothing')
    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
