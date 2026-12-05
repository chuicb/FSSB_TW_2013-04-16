# -*- coding: utf-8 -*-
"""Check packet direction: which ids does the client send, and which does it accept?

The ledger used to infer direction from "is this id in a dispatch table".  That
is wrong for exactly one id, and this script pins it down.

7101 is sent by the client (empty payload) when the user presses the Back
button, AND it has a receive case in both the lobby and the room tables:

    lobby  sub_725D10   ignores the payload, switches to interface 3 (Room)
    room   sub_843900   shows T_MSG_MATCH_080

So direction must be read from the send sites (sub_C6E600 / sub_C6E650), never
from table membership.

    .venv/bin/python analysis/verify_direction.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'server'))

from fssb import (base_common_ids, base_ids, lobby_ids, room_ids,
                  tournament_ids)

C_SOURCE = os.path.join(os.path.dirname(__file__), '..', 'FreeStyleU_DEVM.exe.c')

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-56s OK %s' % (what, detail))
    else:
        bad += 1
        print('  %-56s FAIL %s' % (what, detail))


def sent_ids():
    src = open(C_SOURCE, encoding='utf-8', errors='replace').read()
    ids = {int(m) for m in re.findall(r'sub_C6E600\((\d+)', src)}
    ids |= {int(m) for m in re.findall(r'sub_C6E650\(\s*\d+\s*,\s*(\d+)', src)}
    return ids


def main():
    sent = sent_ids()
    tables = {
        'lobby': set(lobby_ids.ALL),
        'room': set(room_ids.ALL),
        'base66': set(base_ids.ALL),
        'common': set(base_common_ids.ALL),
        'tournament': set(tournament_ids.ALL),
    }
    handled = set().union(*tables.values())

    print('=== direction is decided by send sites, not by tables ===')
    both = sorted(sent & handled)
    # 7101 was long the only bidirectional id.  8500 joined it once
    # sub_5ECE70 grew from 38 to 61: it has one send site (opaque blob) and a
    # real handler at layer one (sub_5EEC50).  Both are genuine; the earlier
    # "exactly one" was true only while the layer-one table was incomplete.
    check('two ids are both sent and handled', both == [7101, 8500], str(both))
    check('8500 is handled at layer one only',
          8500 in tables['common']
          and 8500 not in tables['lobby']
          and 8500 not in tables['room'],
          'common=%s lobby=%s room=%s'
          % (8500 in tables['common'], 8500 in tables['lobby'],
             8500 in tables['room']))
    check('7101 is in the lobby table', 7101 in tables['lobby'])
    check('7101 is in the room table', 7101 in tables['room'])
    check('the lobby handler differs from the room handler',
          lobby_ids.handler(7101) != room_ids.handler(7101),
          '%s vs %s' % (lobby_ids.handler(7101), room_ids.handler(7101)))

    print()
    print('=== the tournament ids are receive-only ===')
    t = tables['tournament']
    check('no tournament id is ever sent', not (sent & t),
          str(sorted(sent & t)))
    check('all 30 tournament ids are in the table', len(t) == 30, str(len(t)))

    print()
    print('=== the ids that only the client sends ===')
    # these appear in no table at all, which is correct: the server handles them
    # itself rather than dispatching them back to the client
    for pid in (3005, 6167, 7415, 3450, 7202):
        check('%d is sent but never handled' % pid,
              pid in sent and pid not in handled,
              'sent=%s handled=%s' % (pid in sent, pid in handled))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
