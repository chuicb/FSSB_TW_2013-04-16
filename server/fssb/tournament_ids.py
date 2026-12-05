# -*- coding: utf-8 -*-
"""Tournament layer packet ids - CInterfaceLayer_Tournament::sub_8A9510.

The third and last table in the receive path.  sub_5EB290 forwards 30 ids here;
sub_8A9510 dispatches 30 cases; the only one it does not cover is 8365, which is
therefore dropped silently (it appears exactly once in the whole image - as a case
label in sub_5EB290).

Direction matters more than layout here: NONE of these 30 ids is ever sent by the
client.  The client only sends the 22 request ids in REQUESTS, all through
sub_C6E600(id, len, buf).  So a server rewrite only has to BUILD these packets;
it never has to parse them.

Most handlers reply with a T_MSG_TOURNAMENT_* chat line assembled from LOCAL state
(5 of them read no payload at all), so the layout table is only partly decoded.
Payload offsets below are byte offsets - verified in the disassembly, where a2 is
advanced by `add edx, 4` between 4-byte FE0CC4 (memcpy) calls, not by DWORD
arithmetic.
"""

#: server -> client; id -> handler entry in the image
SERVER_TO_CLIENT = {
    5002  : 'sub_8A9930',  # T_MSG_CHAT_001
    8066  : 'sub_8ADB50',  # T_MSG_MATCH_072/TOURNAMENT_014
    8362  : 'sub_8AA110',
    8363  : 'sub_8AA7E0',
    8367  : 'sub_8AB4C0',
    8370  : 'sub_8AAC70',  # T_MSG_MATCH_045
    8372  : 'VT[57]'   ,
    8375  : 'sub_8AC440',  # TOURNAMENT_037/CAMPCOMPETION_001
    8385  : 'sub_8ABB80',
    8388  : 'sub_8AAB50',  # TOURNAMENT_001
    8390  : 'sub_8ABE40',  # TOURNAMENT_002
    8392  : 'sub_8AC0C0',  # TOURNAMENT_003
    8394  : 'sub_8AC5F0',
    8395  : 'sub_8AD7C0',  # TOURNAMENT_013
    8397  : 'sub_8AC2E0',  # TOURNAMENT_004
    8398  : 'sub_8AD2A0',  # TOURNAMENT_011
    8399  : 'sub_8AD490',  # TOURNAMENT_012/019
    8400  : 'sub_8AC830',  # TOURNAMENT_005/006/022
    8401  : 'sub_8ACDF0',
    8407  : 'sub_8AE560',  # TOURNAMENT_007
    8410  : 'sub_8AE250',
    8414  : 'sub_8A9090',  # TOURNAMENT_028/029
    8416  : 'sub_8A98D0',
    8417  : 'sub_8A9040',  # TOURNAMENT_023
    8418  : 'sub_8A9260',  # TOURNAMENT_032
    8421  : 'sub_8B3380',  # TOURNAMENT_037
    8422  : 'sub_8B45C0',  # TOURNAMENT_045
    8424  : 'sub_8B4CF0',  # CHAR_031/TOURNAMENT_043/044
    8426  : 'sub_8B4A70',
    10022 : 'sub_8B30A0',  # SHOUT_002/004/017
}

#: client -> server request id -> the response id it elicits
REQUESTS = {
    8360  : 8362  ,
    8361  : 8363  ,
    8366  : 8367  ,
    8368  : 8370  ,
    8369  : 8370  ,
    8371  : 8372  ,
    8374  : 8375  ,
    8376  : 8375  ,
    8384  : 8385  ,
    8386  : 8388  ,
    8389  : 8390  ,
    8391  : 8392  ,
    8393  : 8394  ,
    8396  : 8398  ,
    8402  : 8400  ,
    8406  : 8407  ,
    8409  : 8410  ,
    8411  : 8410  ,
    8412  : 8414  ,
    8415  : 8417  ,
    8423  : 8422  ,
    8425  : 8424  ,
}

#: forwarded by the base layer but handled nowhere - the client drops it
DROPPED = frozenset([8365])

ALL = frozenset(SERVER_TO_CLIENT)


def handler(packet_id):
    return SERVER_TO_CLIENT.get(packet_id)


def response_for(request_id):
    """Response id the server should answer a client request with."""
    return REQUESTS.get(request_id)


def is_dropped(packet_id):
    return packet_id in DROPPED

TMSG = {
    5002  : 'T_MSG_CHAT_001',
    8066  : 'T_MSG_MATCH_072/TOURNAMENT_014',
    8370  : 'T_MSG_MATCH_045',
    8375  : 'TOURNAMENT_037/CAMPCOMPETION_001',
    8388  : 'TOURNAMENT_001',
    8390  : 'TOURNAMENT_002',
    8392  : 'TOURNAMENT_003',
    8395  : 'TOURNAMENT_013',
    8397  : 'TOURNAMENT_004',
    8398  : 'TOURNAMENT_011',
    8399  : 'TOURNAMENT_012/019',
    8400  : 'TOURNAMENT_005/006/022',
    8407  : 'TOURNAMENT_007',
    8414  : 'TOURNAMENT_028/029',
    8417  : 'TOURNAMENT_023',
    8418  : 'TOURNAMENT_032',
    8421  : 'TOURNAMENT_037',
    8422  : 'TOURNAMENT_045',
    8424  : 'CHAR_031/TOURNAMENT_043/044',
    10022 : 'SHOUT_002/004/017',
}
