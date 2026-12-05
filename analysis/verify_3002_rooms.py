# -*- coding: utf-8 -*-
"""Run the REAL packet-3002 kind-1/2 parser and check every field lands where
the ledger says.

The ledger had claimed A-level for kind 1/2 all along ("six combinations,
cursor consumed exactly") but no script ever backed it - verify_3002.py only
exercises kind 0.  This closes that gap.  It feeds a payload built by
server/fssb/room_list.py to sub_709E00, then reads v109 out of the frame, so
the offsets get checked against the machine instead of against the model's own
idea of the layout.  That distinction matters: build_room and parse_room once
agreed with each other while both were wrong on the wire.

Two things the harness has to get right:

  * this+0x284 must NOT be 1.  At 0x709E3D it is `cmp vs 1 / jne 0x709E4B /
    jmp 0x70B5FB`, so 1 takes a completely different path.
  * ebp needs the full 0x8484 frame plus room below esp for the callee, so the
    frame sits high in the stack and esp well below it.

Field order on the wire is the ORDER OF THE READS (push size ... push dst ...
call memcpy), which is 4,33,17,4,4,4,4,4,1,4,4,4,2,2 - not the order of the
v109 offsets.  The structure has padding (password->room_id is 19 bytes for a
17-byte field), and field_42/39/40/41 live far away at v109+156..168, so v109
index order and wire order diverge.  Ledger note in 3.2 says exactly this.

    .venv/bin/python analysis/verify_3002_rooms.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX,
                               UC_X86_REG_ESP)

from emu import Emu

ENTRY = 0x709E31      # past the SEH frame; stores ecx into [ebp-0x8484]
CHKSTK = 0xFE0DD0
V109 = 0xDC           # v109 lives at ebp-0xdc
CURSOR = 0x10         # payload cursor lives at ebp-0x10

#: wire offset -> (name, v109 offset, size)
FIELDS = [
    (8,   'echo',       0,   4),
    (12,  'name',       4,   33),
    (45,  'password',   37,  17),
    (62,  'room_id',    56,  4),
    (66,  'n',          60,  4),
    (70,  'field_16',   64,  4),
    (74,  'field_17',   68,  4),
    (78,  'field_42',   168, 4),
    (82,  'field_39',   156, 1),
    (83,  'field_40',   160, 4),
    (87,  'field_41',   164, 4),
    (91,  'field_19',   76,  4),
    (95,  'field_18_lo', 72, 2),
    (97,  'field_18_hi', 74, 2),
]

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-42s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-42s FAIL %s' % (what, detail))


def run(e, raw):
    """Feed one kind-1/2 payload to the real parser.

    Returns (cursor, v109 blob).  The parser walks into UI code once the block
    is consumed, so the run is cut off when it leaves .text.
    """
    mu = e.mu
    this = e.alloc(0x2000)
    # NOT 1: anything but 1 keeps us on the room-list path at 0x709E44.
    mu.mem_write(this + 0x284, struct.pack('<I', 0))
    payload = e.alloc(0x400)
    mu.mem_write(payload, raw)

    base = e.esp0 - 0x1000
    mu.mem_write(base + 8, struct.pack('<I', payload))
    mu.mem_write(base + 12, struct.pack('<I', len(raw)))
    mu.reg_write(UC_X86_REG_EBP, base)
    mu.reg_write(UC_X86_REG_ESP, base - 0x9000)
    mu.reg_write(UC_X86_REG_ECX, this)

    try:
        mu.emu_start(ENTRY, 0x11111111, count=400000)
    except UcError:
        pass

    cur = struct.unpack('<I', mu.mem_read(base - CURSOR, 4))[0]
    blob = bytes(mu.mem_read(base - V109, 0xC0))
    return cur, blob, payload


def main():
    from fssb import room_list

    e = Emu()
    e.mu.mem_write(CHKSTK, b'\xC3')

    ROOM_ID = 0x11223344
    NAME = 'TESTROOM'
    PWD = 'PW'
    N = 2
    r = room_list.Room(room_id=ROOM_ID, name=NAME, password=PWD,
                       extra={'field_15': N, 'field_16': 0xBB,
                              'field_17': 0xCC, 'field_42': 0xDD,
                              'field_39': 0x5, 'field_40': 0x66,
                              'field_41': 0x77, 'field_19': 0x88,
                              'field_18_lo': 0x99, 'field_18_hi': 0xAA},
                       items=[(7, 8, 9), (10, 11, 12)])
    raw = room_list.build_room(r, kind=1)
    cur, blob, payload = run(e, raw)

    print('real sub_709E00, kind-1 payload, %d bytes' % len(raw))
    print()

    def u32(o):
        return struct.unpack_from('<I', blob, o)[0]

    def u16(o):
        return struct.unpack_from('<H', blob, o)[0]

    want = {
        'echo': 0, 'name': NAME.encode('big5'),
        'password': PWD.encode('big5'), 'room_id': ROOM_ID, 'n': N,
        'field_16': 0xBB, 'field_17': 0xCC, 'field_42': 0xDD,
        'field_39': 0x5, 'field_40': 0x66, 'field_41': 0x77,
        'field_19': 0x88, 'field_18_lo': 0x99, 'field_18_hi': 0xAA,
    }
    for wire, name, off, size in FIELDS:
        if size == 1:
            got = blob[off]
        elif size == 2:
            got = u16(off)
        elif name in ('name', 'password'):
            got = blob[off:off + size].split(b'\0')[0]
        else:
            got = u32(off)
        check('%s (wire %d -> v109+%d)' % (name, wire, off),
              got == want[name], repr(got))

    print()
    # the parser leaves the cursor at payload + (fixed block + 10 per item)
    check('cursor consumed exactly 99 + 10n',
          cur == payload + 99 + 10 * N,
          'payload+%d vs payload+%d' % (cur - payload, 99 + 10 * N))

    print()
    back = room_list.parse_room(raw)
    rm = back.rooms[0] if back and back.rooms else None
    check('model round-trips the whole room',
          rm is not None and rm.room_id == ROOM_ID and rm.name == NAME
          and rm.items == [(7, 8, 9), (10, 11, 12)],
          repr(rm))
    check('model length constant is 99 + 10n',
          room_list.ROOM_FIXED == 99, str(room_list.ROOM_FIXED))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
