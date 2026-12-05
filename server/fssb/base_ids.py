# -*- coding: utf-8 -*-
"""Base-class packet ids - CInterfaceLayer::sub_5EB290.

The receive path is three layers deep, not two:

    CInterfaceLayer::sub_5EB290          <- this file (66 ids)
      |-> handled here (36 ids)
      |-> forwarded to interface 76       (30 ids)

Interface 76 is CInterfaceLayer_Tournament, NOT "whatever interface is
current".  sub_5EB9C0 looks it up with `push 0x4C`, checks the alive flag at
iface+148 (sub_5F7F20), and calls ivtable[172].  If the interface does not
exist yet and the id is 8370, sub_8A3420 creates it first.  Anything else with
no interface goes to sub_8A9360, the tournament layer's OWN id switch, which
is not decoded yet.

So: 30 ids here are tournament feature packets, and 23 of them appear in
neither the lobby table nor the room table.  They are not something the server
needs to originate unless tournament support is being built.

Generated from analysis/base_dispatch.json.
"""

#: ids that sub_5EB290 forwards to the tournament interface instead of handling
FORWARDED = frozenset([8066, 8362, 8363, 8365, 8367, 8370, 8372, 8375, 8385, 8388, 8390, 8392, 8394, 8395, 8397, 8398, 8399, 8400, 8401, 8407, 8410, 8414, 8416, 8417, 8418, 8421, 8422, 8424, 8426, 10022])

#: ids this layer handles itself -> {id: callee}
HANDLERS = {
    1024: 'sub_5F5E00',
    1032: 'sub_5F5D50',
    1501: 'sub_602840',
    5504: 'sub_5F5F60',
    6057: 'sub_5EC5E0',
    6082: 'sub_5FC7E0',
    6194: 'sub_5F5EB0',
    6195: 'sub_5F5EB0',
    6196: 'sub_5F5EB0',
    6220: 'sub_5ECC80',
    6222: 'sub_5FBBC0',
    6420: 'VT[44]',
    6421: 'VT[45]',
    6422: 'VT[47]',
    6423: 'VT[46]',
    6827: 'sub_600860',
    6828: 'sub_600670',
    6894: 'sub_602D60',
    8281: 'VT[56]',
    8373: 'sub_5EC1C0',
    8377: 'sub_5EBF80',
    8378: 'sub_5EBB50',
    8381: 'sub_5FA120',
    8387: 'sub_5EBD10',
    8403: 'sub_5F9920',
    8404: 'sub_5F9BC0',
    8413: 'sub_5EBAF0',
    8419: 'sub_601EC0',
    8430: 'sub_601230',
    8431: 'sub_601100',
    8432: 'VT[60]',
    8450: 'VT[59]',
    8760: 'sub_5EC920',
    9181: 'sub_5FC330',
    9185: 'sub_5FBF60',
    40003: 'VT[61]',
}

ALL = frozenset(HANDLERS) | FORWARDED


def handler(packet_id):
    """Callee for an id handled at this layer, or None if forwarded/unknown."""
    return HANDLERS.get(packet_id)


def is_forwarded(packet_id):
    return packet_id in FORWARDED
