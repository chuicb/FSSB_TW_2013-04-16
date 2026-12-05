# -*- coding: utf-8 -*-
"""The receive path is three layers deep - check all three tables.

`sub_6F4690` is the lobby layer (96 ids).  `CInterfaceLayer_Room::sub_80D250` is
the room layer (107 ids).  They are separate switches on separate objects, and
43 ids appear in both - usually pointing at different handlers.  A server that
routes purely by packet id would send the wrong thing once a player is in a
room, so the distinction has to be representable.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', '..'))

from fssb import (base_common_ids, base_ids, lobby_ids, room_ids,
                  tournament_ids)


def main():
    ok = True

    def check(label, cond, detail=''):
        nonlocal ok
        print('  %-52s %s %s' % (label, 'OK' if cond else 'FAIL', detail))
        ok = ok and cond

    check('room table has 107 ids', len(room_ids.ALL) == 107,
          str(len(room_ids.ALL)))
    check('lobby table has 96 ids', len(lobby_ids.ALL) == 96,
          str(len(lobby_ids.ALL)))

    # the packet this chapter is about
    check('4010 -> sub_812930 (in-room player list)',
          room_ids.handler(4010) == 'sub_812930',
          str(room_ids.handler(4010)))
    check('4010 in the lobby layer is a different handler',
          lobby_ids.HANDLERS.get(4010) == 'sub_B0CDE0',
          str(lobby_ids.HANDLERS.get(4010)))
    check('3002 is not a room-layer packet',
          not room_ids.is_room_packet(3002))

    # no handler may be a shared singleton getter
    for name, table in (('lobby', lobby_ids.HANDLERS),
                        ('room', room_ids.HANDLERS)):
        getters = [k for k, v in table.items() if v == 'sub_68E9F0']
        check('%s layer has no singleton-getter handlers' % name,
              not getters, str(getters))

    # the overlap must be visible, not silently lost
    both = set(lobby_ids.ALL) & set(room_ids.ALL)
    check('43 ids overlap between the two layers', len(both) == 43,
          str(len(both)))
    differing = [i for i in both
                 if lobby_ids.HANDLERS.get(i) != room_ids.HANDLERS.get(i)]
    check('most overlapping ids resolve differently per layer',
          len(differing) > 30, '%d of %d' % (len(differing), len(both)))
    check('9301 is one of the few that agree',
          lobby_ids.HANDLERS.get(9301) == room_ids.HANDLERS.get(9301))

    # ---- the base layer: CInterfaceLayer::sub_5EB290 --------------------
    print()
    print('  base layer (CInterfaceLayer::sub_5EB290):')
    # The third audit round corrected this whole block.  sub_5EB290 is a
    # compare tree: only the cmp immediates followed immediately by a je are
    # cases.  Counting every cmp gave 66; the machine has 22.  Likewise only
    # three je's reach 0x5EB860 (the block that calls sub_5EB9C0), so three
    # ids are forwarded, not thirty.  These assertions used to lock in the
    # wrong numbers.
    check('22 ids at the base layer', len(base_ids.ALL) == 22,
          str(len(base_ids.ALL)))
    check('19 handled here / 3 forwarded to interface 76',
          (len(base_ids.HANDLERS), len(base_ids.FORWARDED)) == (19, 3),
          '%d/%d' % (len(base_ids.HANDLERS), len(base_ids.FORWARDED)))
    check('the forwarded three are 5002/8066/10022',
          base_ids.FORWARDED == frozenset([5002, 8066, 10022]),
          str(sorted(base_ids.FORWARDED)))
    check('8370 is NOT forwarded by the base layer',
          not base_ids.is_forwarded(8370))
    check('6420 -> VT[44] (vtable +0xB0)',
          base_ids.handler(6420) == 'VT[44]', str(base_ids.handler(6420)))
    check('6420/6421/6422/6423 map to VT 44/45/47/46',
          [base_ids.handler(i) for i in (6420, 6421, 6422, 6423)]
          == ['VT[44]', 'VT[45]', 'VT[47]', 'VT[46]'])

    # ---- the tournament layer: sub_8A9510 -------------------------------
    print()
    print('  tournament layer (CInterfaceLayer_Tournament::sub_8A9510):')
    check('30 ids dispatched by sub_8A9510',
          len(tournament_ids.ALL) == 30, str(len(tournament_ids.ALL)))
    check('every forwarded id is handled by the tournament layer',
          base_ids.FORWARDED <= tournament_ids.ALL,
          str(sorted(base_ids.FORWARDED - tournament_ids.ALL)))
    check('the one gap is 8365, dropped silently',
          tournament_ids.DROPPED == frozenset([8365]),
          str(sorted(tournament_ids.DROPPED)))

    check('8370 -> sub_8AAC70', tournament_ids.handler(8370) == 'sub_8AAC70',
          str(tournament_ids.handler(8370)))
    check('8372 is a vtable slot, not a plain function',
          tournament_ids.handler(8372) == 'VT[57]',
          str(tournament_ids.handler(8372)))
    # resolve VT[57] for real.  sub_8A9510 sits in slot 43 (+0xAC) of the
    # tournament vtable - that is the slot sub_5EB9C0 calls - so the vtable
    # base is that reference minus 43 slots, and slot 57 can then be read.
    import struct
    exe = os.path.join(HERE, '..', '..', 'FreeStyleU_DEVM.exe')
    if os.path.exists(exe):
        import pefile
        pe = pefile.PE(exe)
        img = pe.get_memory_mapped_image()
        base = pe.OPTIONAL_HEADER.ImageBase
        # the vtable stores RVAs, not VAs (dispatch_precise reads them the
        # same way), so 0x8A9510 is stored literally as 00 95 8A 00
        ref = img.find(struct.pack('<I', 0x8A9510))
        vtab = (ref - 43 * 4) if ref >= 0 else None
        slot57 = (struct.unpack_from('<I', img, vtab + 57 * 4)[0]
                  if vtab is not None else None)
        check('tournament vtable slot 57 is sub_8AE5E0',
              slot57 == 0x8AE5E0, hex(slot57) if slot57 else 'not found')
        check('slot 43 (+0xAC) is the packet dispatcher sub_8A9510',
              vtab is not None and
              struct.unpack_from('<I', img, vtab + 43 * 4)[0] == 0x8A9510)
    else:
        print('  (EXE not present, skipping vtable resolution)')

    # direction: nothing here is client->server except the request ids
    check('22 request ids', len(tournament_ids.REQUESTS) == 22,
          str(len(tournament_ids.REQUESTS)))
    check('no request id doubles as a server->client id',
          not (set(tournament_ids.REQUESTS) & tournament_ids.ALL))
    check('8369 elicits 8370',
          tournament_ids.response_for(8369) == 8370,
          str(tournament_ids.response_for(8369)))
    check('8360 elicits 8362',
          tournament_ids.response_for(8360) == 8362,
          str(tournament_ids.response_for(8360)))

    # ---- the base-class common layer: sub_5ECE70 ------------------------
    print()
    print('  base-class common layer (CInterfaceLayer::sub_5ECE70):')
    check('61 ids', len(base_common_ids.ALL) == 61, str(len(base_common_ids.ALL)))
    check('1501 -> sub_602840, agreeing with base_ids',
          base_common_ids.handler(1501) == 'sub_602840'
          and base_ids.handler(1501) == 'sub_602840',
          str(base_common_ids.handler(1501)))
    only_here = [i for i in base_common_ids.ALL
                 if i not in lobby_ids.ALL and i not in room_ids.ALL
                 and i not in base_ids.ALL and i not in tournament_ids.ALL]
    check('52 ids exist only in this table', len(only_here) == 52,
          str(len(only_here)))
    # the binary-search pivots must NOT be counted as cases.  A naive scan of
    # every `cmp [ebp-0xc], imm` over-reports; the pivots are not cases.
    # 61 = 38 inline cmp/je arms + 23 ids reached through three jump tables
    # (0x5ED760 / 0x5ED830 / 0x5ED8D8).  Those tables index 568 values, but
    # 545 of them land on the shared empty exit 0x5ED759 and are not handled.
    check('6757 and 5314 are real cases, not pivots',
          base_common_ids.is_base_common(6757)
          and base_common_ids.is_base_common(5314))
    check('the five pivot-only values are not cases',
          [i for i in (143, 173, 249, 3016, 3018)
           if base_common_ids.is_base_common(i)] == [])
    # Layer two is called UNCONDITIONALLY - the `break` in sub_5E77E0 only
    # leaves the unwrap loop.  So an id in both layers really is handled
    # twice, by design, each layer doing its own half of the work.
    twice = sorted(set(base_common_ids.ALL) & set(lobby_ids.ALL))
    check('8 ids are handled twice, by design', len(twice) == 8, str(twice))

    only_base = [i for i in base_ids.ALL
                 if i not in lobby_ids.ALL and i not in room_ids.ALL]
    check('15 ids exist ONLY at the base layer', len(only_base) == 15,
          str(len(only_base)))

    # the three tables must not be confused for each other
    check('lobby handler is not reused as a base handler',
          lobby_ids.HANDLERS.get(1501) != base_ids.handler(1501))
    check('room handler is not reused as a base handler',
          room_ids.HANDLERS.get(1501) != base_ids.handler(1501))

    print()
    print('%s' % ('ALL PASS' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
