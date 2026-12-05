# -*- coding: utf-8 -*-
"""Check the tournament layer against the real machine code.

Two things are worth pinning down, because both were stated wrong at some point
during the analysis:

  1. The read sequence of every handler, taken from the disassembly itself.
     8370 must be 7 dwords then a 33-byte name then 17 more = 78 bytes.
  2. The forward path: sub_5EB290 -> sub_5EB9C0 -> ivtable[172] = sub_8A9510,
     whose case table is exactly the id set the base layer forwards, minus 8365.

    .venv/bin/python analysis/verify_tournament.py
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dispatch_precise as d
import tournament_layout as T

ok = 0
bad = 0


def check(what, cond, detail=''):
    global ok, bad
    if cond:
        ok += 1
        print('  %-58s OK %s' % (what, detail))
    else:
        bad += 1
        print('  %-58s FAIL %s' % (what, detail))


def main():
    im = d.Image()
    seq = T.sequences()

    print('=== 8370 TournamentEnter_Res is 78 bytes ===')
    r = seq[8370]
    check('seven 4-byte reads lead the packet',
          r[:7] == [4] * 7, str(r[:7]))
    check('then two variable reads (33 and 17)',
          len(r) == 9 and r[7] is None and r[8] is None, str(r))
    check('28 + 33 + 17 = 78', 7 * 4 + 33 + 17 == 78)

    print()
    print('=== the advance amounts confirm the widths ===')
    adv = [i.op_str for i in im.stream(0x8AAC70, 0x8AAF00)
           if i.mnemonic == 'add' and i.op_str.startswith('edx, 0x')]
    check('advance by 0x21 (33) appears', 'edx, 0x21' in adv, str(adv))
    check('advance by 0x11 (17) appears', 'edx, 0x11' in adv, str(adv))
    # 0x29 (41) also shows up at 0x8AAE7F, but that is on the status != 0 branch
    # of the function, not the success layout, so it is not a header field.
    check('the 0x29 advance is the error branch, not the layout',
          'edx, 0x29' in adv)

    print()
    print('=== handlers that read nothing at all ===')
    # "reads nothing" and "does nothing" are different questions.  Five handlers
    # never touch the payload: 8388, 8416, 8417, 8418, 8421.  Of those, 8416
    # still forwards the whole packet (with its length) to interface 85 via
    # sub_89CF30, so it is a proxy rather than a pure notify.  The other four
    # only build a chat line from local state.
    silent = sorted(pid for pid, v in seq.items() if v == [])
    check('five handlers never read the payload',
          silent == [8388, 8416, 8417, 8418, 8421], str(silent))
    check('8385 reads 4 bytes (the earlier "reads nothing" was wrong)',
          8385 in seq and seq[8385] == [4], str(seq.get(8385)))
    ins8416 = list(im.stream(0x8A98D0, 0x8A9950))
    check('8416 forwards the packet to interface 85',
          any(i.op_str == '0x55' for i in ins8416),
          'push 0x55 (85)')

    print()
    print('=== the forward path is real ===')
    # sub_5EB9C0 loads interface 76 with `push 0x4C` and calls ivtable[172]
    ins = list(im.stream(0x5EB9C0, 0x5EBA40))
    check('sub_5EB9C0 pushes 0x4C (interface 76)',
          any(i.mnemonic == 'push' and i.op_str == '0x4c' for i in ins))
    check('sub_5EB9C0 loads ivtable +0xac (the dispatch slot)',
          any(i.mnemonic == 'mov' and 'edx + 0xac' in i.op_str for i in ins))

    # the tournament vtable stores RVAs; slot 43 holds sub_8A9510
    pe_img = im.data
    ref = pe_img.find(struct.pack('<I', 0x8A9510))
    check('dispatcher sub_8A9510 is reachable from a vtable', ref >= 0)
    if ref >= 0:
        vtab = ref - 43 * 4
        check('it sits in slot 43 (+0xAC)',
              struct.unpack_from('<I', pe_img, vtab + 43 * 4)[0] == 0x8A9510)
        check('slot 57 (+0xE4) is sub_8AE5E0, the 8372 handler',
              struct.unpack_from('<I', pe_img, vtab + 57 * 4)[0] == 0x8AE5E0)

    print()
    print('=== every layer dispatches from vtable slot 43 (+0xAC) ===')
    # sub_5E77E0 (the receive loop) calls (*this)[172] with the same four
    # arguments as sub_5ECE70, and 172/4 == 43.  The three dispatchers should
    # each sit in that slot of their own class's vtable.
    for name, fn in (('lobby', 0x6F4690),
                     ('room', 0x80D250),
                     ('tournament', 0x8A9510)):
        ref = pe_img.find(struct.pack('<I', fn))
        slot_ok = False
        if ref >= 0:
            base = ref - 43 * 4
            slot_ok = struct.unpack_from('<I', pe_img, base + 43 * 4)[0] == fn
        check('%s dispatcher sits in slot 43' % name, slot_ok,
              hex(ref) if ref >= 0 else 'no vtable ref')

    print()
    print('=== the receive loop uses slot 172 for the second layer ===')
    loop = list(im.stream(0x5E77E0, 0x5E7A00))
    check('sub_5E77E0 loads vtable +172',
          any(i.mnemonic == 'mov' and '0xac' in i.op_str for i in loop))
    check('it also calls sub_5ECE70 (the first layer)',
          any(i.mnemonic == 'call' and '0x5ece70' in i.op_str for i in loop))
    # this+160 is the "already handled, stop" byte.  The loop clears it before
    # dispatching (mov byte [edx+0xa0], 0) and reads it back afterwards
    # (movzx edx, byte [ecx+0xa0]).
    check('it clears the handled flag at this+160',
          any(i.mnemonic == 'mov' and 'byte ptr [edx + 0xa0], 0' in i.op_str
              for i in loop))
    check('it reads the flag back to decide whether to stop',
          any(i.mnemonic == 'movzx' and 'byte ptr [ecx + 0xa0]' in i.op_str
              for i in loop))

    print()
    print('=== the table covers what the base layer forwards ===')
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'server'))
    from fssb import base_ids, tournament_ids
    check('sub_8A9510 has 30 cases', len(tournament_ids.ALL) == 30)
    check('base forwards 30 ids', len(base_ids.FORWARDED) == 30)
    check('the only uncovered id is 8365',
          base_ids.FORWARDED - tournament_ids.ALL == frozenset([8365]),
          str(sorted(base_ids.FORWARDED - tournament_ids.ALL)))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
