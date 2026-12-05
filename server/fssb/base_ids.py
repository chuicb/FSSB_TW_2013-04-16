# -*- coding: utf-8 -*-
"""Base-class packet ids - CInterfaceLayer::sub_5EB290.

Base-class packet ids - CInterfaceLayer::sub_5EB290.

    CInterfaceLayer::sub_5EB290          <- this file (22 ids)
      |-> handled here (19 ids)
      |-> forwarded to interface 76       (3 ids: 5002, 8066, 10022)

Interface 76 is CInterfaceLayer_Tournament, NOT "whatever interface is
current".  sub_5EB9C0 looks it up with `push 0x4C`, checks the alive flag at
iface+148 (sub_5F7F20), and calls ivtable[172].  Anything else with no
interface goes to sub_8A9360, the tournament layer's OWN id switch.

How to tell a case apart from a tree pivot: a `cmp dword ptr [ebp-8], imm`
only counts when a `je` sits within the next two instructions.  Counting every
cmp gives 66 here and 43 in sub_5ECE70; the real answers are 22 and 38.
verify_tournament.py::_jump_table_ids and the ledger's 3.7b warn about this -
it is the same mistake three times over.

The tournament layer itself is in tournament_ids.py (30 ids, dispatched by
sub_8A9510 via 4 compares + a 64-entry jump table).
"""

#: ids that sub_5EB290 forwards to the tournament interface instead of handling.
#: Only three `je`s jump to the block at 0x5EB860 that calls sub_5EB9C0:
#: 0x5EB2E0 (5002), 0x5EB3DE (8066), 0x5EB439 (10022).  An earlier version of
#: this file listed all 30 tournament ids here - that was a misreading of the
#: compare tree, corrected in the third audit round.
FORWARDED = frozenset([5002, 8066, 10022])

#: ids this layer handles itself -> {id: callee}
#: Re-derived from cmp + adjacent je.  The old table had 36 entries, of which
#: 19 (6194/6195/6196/6220/6222/8281/8373/8377/8378/8381/8387/8403/8404/
#: 8413/8419/8430/8431/8432/8450) are not cases here at all, and five real
#: cases (5002/6171/8066/8214/10022) were missing.
HANDLERS = {
    1024: 'sub_5F5E00',
    1032: 'sub_5F5D50',
    1501: 'sub_602840',
    5504: 'sub_5F5F60',
    6057: 'sub_5EC5E0',
    6082: 'sub_5FC7E0',
    6171: 'call edx',
    # These four index the layer's own vtable rather than calling a fixed
    # function.  Slot 46/47 are shared by all three layers; the lobby overrides
    # 44/45.  See analysis/verify_vtable_arms.py and ledger 3.7b.
    6420: 'VT[44]',   # +0xB0
    6421: 'VT[45]',   # +0xB4
    6422: 'VT[47]',   # +0xBC
    6423: 'VT[46]',   # +0xB8
    6827: 'sub_600860',
    6828: 'sub_600670',
    6894: 'sub_602D60',
    8214: 'sub_5ECAA0',
    8760: 'sub_5EC920',
    9181: 'sub_5FC330',
    9185: 'sub_5FBF60',
    40003: 'call eax',
}

ALL = frozenset(HANDLERS) | FORWARDED


def handler(packet_id):
    """Callee for an id handled at this layer, or None if forwarded/unknown."""
    return HANDLERS.get(packet_id)


def is_forwarded(packet_id):
    return packet_id in FORWARDED
