# -*- coding: utf-8 -*-
"""Golden vectors for the TypeScript port of packet 3002.

The Python builder is the oracle: its every offset was pinned by running the
real parser under unicorn (analysis/verify_3002_rooms.py, 14 fields + cursor).

    .venv/bin/python analysis/dump_3002_vectors.py
"""
import json
import os
import sys

sys.path.insert(0, 'server')

from fssb import room_list as R

OUT = os.path.join('ts', 'test', 'vectors', 'room_list.json')


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cases = []

    # every (mode, sub) for channel lists, including the short views 2 and 10
    for mode in (0, 1):
        for sub in range(4):
            for field in (0, 0xCAFEBABE):
                p = R.ChannelList(kind=0, mode=mode, sub=sub, field=field)
                raw = R.build(p)
                cases.append({
                    'kind': 'channel', 'mode': mode, 'sub': sub, 'field': field,
                    'payload': raw.hex(), 'len': len(raw),
                })

    # rooms with 0..3 items, all the named fields populated
    for n in range(4):
        room = R.Room(
            room_id=0x11223344 + n, name='ROOM%d' % n, password='pw%d' % n,
            extra={
                'field_15': n, 'field_16': 0xBB + n, 'field_17': 0xCC + n,
                'field_42': 0xDD + n, 'field_39': 0x5, 'field_40': 0x66,
                'field_41': 0x77, 'field_19': 0x88,
                'field_18_lo': 0x99, 'field_18_hi': 0xAA,
            },
            items=[(i * 3 + 1, i * 3 + 2, i * 3 + 3) for i in range(n)])
        for kind in (1, 2):
            raw = R.build(R.RoomList([room], kind=kind))
            cases.append({
                'kind': 'rooms', 'roomKind': kind, 'n': n,
                'roomId': room.room_id, 'name': room.name, 'password': room.password,
                'payload': raw.hex(), 'len': len(raw),
            })

    # delete and refresh
    raw = R.build(R.RoomRemoval(42))
    cases.append({'kind': 'delete', 'roomId': 42, 'payload': raw.hex(), 'len': len(raw)})
    raw = R.build(R.ViewRefresh())
    cases.append({'kind': 'refresh', 'payload': raw.hex(), 'len': len(raw)})

    # the 3450 acknowledgement byte for each mode
    acks = [{'mode': m, 'byte': R.ack_payload(m).hex()} for m in (0, 1)]

    doc = {
        'note': 'oracle: server/fssb/room_list.py, pinned by '
                'analysis/verify_3002_rooms.py against the real parser',
        'cases': cases,
        'acks': acks,
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(doc, f, indent=2)
        f.write('\n')
    print('wrote %s: %d payload cases' % (OUT, len(cases)))


if __name__ == '__main__':
    main()
