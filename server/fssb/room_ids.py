# -*- coding: utf-8 -*-
"""Room-layer packet ids - CInterfaceLayer_Room::sub_80D250.

This is the OTHER dispatcher.  `sub_6F4690` is the lobby layer (96 ids, see
`lobby_ids.py`); this one is the room layer and carries **107 ids**.  They are
separate switches on separate objects, so an id can appear in both with
different handlers.

Generated from analysis/room_dispatch.json, which was extracted from the
decompiled CInterfaceLayer_Room::sub_80D250.

The three vtable arms (5202 -> vt+192, 6084 -> vt+196, 7112 -> nested) mean the
real handler lives behind a virtual call and cannot be named from this switch
alone.
"""

HANDLERS = {
    1501: 'sub_841350',
    3004: 'sub_5FFB60',
    3052: 'sub_80F640',
    3461: 'sub_83F3E0',
    3514: 'sub_840F60',
    4002: 'sub_81AE40',
    4006: 'sub_8306A0',
    4010: 'sub_812930',
    4014: 'sub_8239F0',
    5002: 'sub_819DD0',
    5061: 'sub_80F3E0',
    5202: 'sub_813C60',
    6017: 'sub_813C60',
    6021: 'sub_80E3B0',
    6025: 'sub_818590',
    6026: 'sub_80EEF0',
    6030: 'sub_816B00',
    6033: 'sub_819BF0',
    6039: 'sub_81B900',
    6041: 'sub_81BAC0',
    6047: 'sub_819600',
    6054: 'sub_836CC0',
    6055: 'sub_80EB90',
    6076: 'sub_817690',
    6084: 'sub_823BA0',
    6087: 'sub_823BA0',
    6090: 'sub_823C00',
    6122: 'sub_80EF80',
    6132: 'sub_83BDF0',
    6142: 'sub_81ADD0',
    6144: 'sub_83C210',
    6146: 'sub_83BC90',
    6172: 'sub_821FC0',
    6174: 'sub_83B980',
    6176: 'sub_83BB30',
    6186: 'sub_81AA60',
    6199: 'sub_842490',
    6306: 'sub_822FB0',
    6308: 'sub_823930',
    6311: 'sub_823470',
    6314: 'sub_8234D0',
    6317: 'sub_823990',
    6331: 'sub_822640',
    6336: 'sub_822D80',
    6340: 'sub_822160',
    6341: 'sub_823B40',
    6344: 'sub_839F30',
    6346: 'sub_83A6A0',
    6348: 'sub_839D00',
    6350: 'sub_83A470',
    6712: 'sub_823710',
    6728: 'sub_823010',
    6730: 'sub_823070',
    6763: 'sub_80E780',
    6803: 'sub_840E80',
    6807: 'sub_840EF0',
    6835: 'sub_8168C0',
    6896: 'sub_843240',
    7018: 'sub_817470',
    7025: 'sub_817990',
    7092: 'sub_81EAC0',
    7094: 'sub_81E9D0',
    7097: 'sub_83F3A0',
    7100: 'sub_843AA0',
    7101: 'sub_843900',
    7112: 'sub_779C80',
    7301: 'sub_835420',
    7304: 'sub_835F40',
    7420: 'sub_81AC50',
    7422: 'sub_81AD10',
    8004: 'sub_834150',
    8008: 'sub_81AE40',
    8010: 'sub_8350E0',
    8012: 'sub_836890',
    8014: 'sub_834A90',
    8017: 'sub_835400',
    8024: 'sub_8132F0',
    8028: 'sub_81ECC0',
    8050: 'sub_83CF10',
    8056: 'sub_80F530',
    8060: 'sub_80F490',
    8070: 'sub_818590',
    8072: 'sub_83CFA0',
    8073: 'sub_83E8D0',
    8075: 'sub_83E990',
    8077: 'sub_83EDE0',
    8079: 'sub_83F090',
    8280: 'sub_80EC60',
    8316: 'sub_80EA90',
    8408: 'sub_834E10',
    8496: 'sub_80F5C0',
    8601: 'sub_834B00',
    8610: 'sub_834F10',
    8701: 'sub_80F340',
    8703: 'sub_80F370',
    8711: 'sub_80F040',
    8751: 'sub_811D00',
    9301: 'sub_5FCCF0',
    9303: 'sub_5FD2F0',
    10022: 'sub_83BEF0',
    32100: 'sub_83D060',
    32102: 'sub_83D320',
    32106: 'sub_83D520',
    32108: 'sub_83DB10',
    32110: 'sub_83DC70',
    32112: 'sub_83E120',
    32114: 'sub_83E6C0',
}

ALL = frozenset(HANDLERS)


def handler(packet_id):
    """Return the handler name for a room-layer id, or None."""
    return HANDLERS.get(packet_id)


def is_room_packet(packet_id):
    return packet_id in HANDLERS
