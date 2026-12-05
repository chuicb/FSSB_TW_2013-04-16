# -*- coding: utf-8 -*-
"""The room layer has its own dispatcher - check the table and what it implies.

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

from fssb import lobby_ids, room_ids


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

    print()
    print('%s' % ('ALL PASS' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
