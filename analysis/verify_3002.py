# -*- coding: utf-8 -*-
"""Run the REAL packet-3002 parser and check the mode-0 field mapping.

`sub_709E00` opens with a SEH frame (`mov eax, fs:[0]`), which unicorn's x86
cannot run, so this fabricates the frame and enters just after it - at
0x709E4B, where the payload cursor is initialised.

The frame the parser expects:

    [ebp-0x8484]  this
    [ebp+8]       a2  - payload pointer
    [ebp+12]      a3  - length

The mode-0 payload is four dwords: mode, kind, sub, field.  The handler maps
(kind, sub) onto a view state stored at this+648, and reads the trailing field
dword into this+572 unless the view state suppresses it.

Expected, from the two switches in the decompiled body:

    mode 0: sub 0->1  1->2  2->3  3->4      (view 2 skips the field)
    mode 1: sub 0->9  1->10 2->11 3->12     (view 10 skips the field)

Usage:  python3 analysis/verify_3002.py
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
THIS_FIELD = 572
THIS_VIEW = 648

#: (mode, sub) -> (expected view state, does it consume the field dword)
EXPECTED = [
    (0, 0, 1, True),
    (0, 1, 2, False),
    (0, 2, 3, True),
    (0, 3, 4, True),
    (1, 0, 9, True),
    (1, 1, 10, False),
    (1, 2, 11, True),
    (1, 3, 12, True),
]


def run_case(e, mode, sub, field=0xCAFE):
    """Feed one kind-0 payload to the real parser; return (view, field)."""
    mu = e.mu
    this = e.alloc(0x2000)
    payload = e.alloc(0x100)
    raw = struct.pack('<IIII', mode, 0, sub, field)    # mode, kind=0, sub, field
    mu.mem_write(payload, raw)

    base = e.esp0 - 0x20000
    mu.mem_write(base - 0x8484, struct.pack('<I', this))
    mu.mem_write(base + 8, struct.pack('<I', payload))
    mu.mem_write(base + 12, struct.pack('<I', len(raw)))

    mu.reg_write(UC_X86_REG_EBP, base)
    mu.reg_write(UC_X86_REG_ESP, base - 0x40)
    mu.reg_write(UC_X86_REG_ECX, this)
    try:
        mu.emu_start(ENTRY, 0x11111111, count=400000)
    except UcError:
        pass            # it walks into unmapped UI code once the parse is done

    view = struct.unpack('<I', mu.mem_read(this + THIS_VIEW, 4))[0]
    got_field = struct.unpack('<I', mu.mem_read(this + THIS_FIELD, 4))[0]
    return view, got_field


def main():
    from fssb import room_list

    e = Emu()
    e.mu.mem_write(CHKSTK, b'\xC3')          # __chkstk

    print('real sub_709E00, kind-0 payload (mode, sub) -> this+648 / this+572')
    ok = True
    for mode, sub, want_view, consumes in EXPECTED:
        view, field = run_case(e, mode, sub)
        field_ok = (field == 0xCAFE) if consumes else (field == 0)
        good = view == want_view and field_ok
        ok &= good
        model = room_list.ChannelList(kind=0, mode=mode, sub=sub)
        model_ok = (model.view == want_view
                    and model.field_read == consumes)
        ok &= model_ok
        print('  mode=%d sub=%d -> view %-3d (want %-3d)  field %-6s  model %s'
              % (mode, sub, view, want_view,
                 hex(field) if field else 'skipped',
                 'OK' if model_ok else 'MISMATCH'))

    print('\n%s' % ('ALL PASS' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
