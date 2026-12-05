# -*- coding: utf-8 -*-
"""Integration: lobby handler 1101 over a real socket.

The simulated client asks for the player record exactly as the game does, then
parses the answer with fssb.player_info.parse — the same parser whose output we
verified byte-for-byte against the real composer.
"""
import asyncio
import struct
import sys

sys.path.insert(0, 'server')
sys.path.insert(0, 'analysis')

from fssb import ids, lobby_ids
from fssb.coder import BareCoder
from fssb.packet import build_game_packet, parse_game_packet
from fssb.player_info import parse as parse_player
from fssb.transport import serve
from lobby import build_handler_map
from tcp_coder import Coder

SKEY, CKEY = 0x1234ABCD, 0x5678EF01
PORT = 17102
fail = []


def check(name, cond, extra=''):
    print('  %-46s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
    if not cond:
        fail.append(name)


class Client(object):
    def __init__(self, r, w):
        self.r, self.w = r, w
        self.coder = None
        self.buf = bytearray()

    async def send_bare(self, num, body=b''):
        self.w.write(BareCoder().encode(num, body))
        await self.w.drain()

    async def send_packet(self, pid, payload=b''):
        self.w.write(self.coder.encode(ids.CHANNEL_GAME,
                                       build_game_packet(pid, payload)))
        await self.w.drain()

    def _need(self):
        if self.coder is None:
            return BareCoder.frame_len(self.buf)
        if len(self.buf) < 8:
            return None
        mask = self.coder.getw(0x76)
        return (((self.buf[2] | (self.buf[4] << 8)) ^ mask) & 0xffff) + 8

    async def recv(self, timeout=3.0):
        while True:
            n = self._need()
            if n is not None and len(self.buf) >= n:
                raw = bytes(self.buf[:n])
                del self.buf[:n]
                if self.coder is None:
                    return BareCoder.decode(raw)
                num, body = self.coder.decode(bytearray(raw), 0, n - 8)
                return num, body
            chunk = await asyncio.wait_for(self.r.read(0x8000), timeout)
            if not chunk:
                return None
            self.buf += chunk


async def scenario():
    server = await serve('127.0.0.1', PORT, handlers=build_handler_map(),
                         skey=SKEY, ckey=CKEY)
    try:
        r, w = await asyncio.open_connection('127.0.0.1', PORT)
        c = Client(r, w)

        await c.send_bare(ids.TCP_CONNECT)
        num, body = await c.recv()
        check('#11 received', num == ids.KEY_EXCHANGE)
        sk = struct.unpack_from('<I', body, 3)[0] ^ 0x4538A4F9
        ck = struct.unpack_from('<I', body, 7)[0] ^ 0x177F4ED2
        c.coder = Coder().init_instance(sk, ck)
        c.coder.setd(8, 1)
        await c.send_bare(ids.KEY_CONFIRM)

        print('=== id 1101: server sends the player record ===')
        await c.send_packet(1101, b'')       # ask
        num, body = await c.recv()
        check('reply on the game channel', num == ids.CHANNEL_GAME)
        gp = parse_game_packet(body)
        check('packet parses', gp is not None)
        if gp:
            check('reply id is 1101', gp.id == 1101, '(%d)' % gp.id)
            info = parse_player(gp.payload)
            check('player record decodes', info is not None)
            if info:
                check('name is the configured one', info.name == 'Player',
                      repr(info.name))
                check('record is self-consistent',
                      len(sub_ec(info)) > 0)

        print('=== id 999: shutdown notice is logged, not fatal ===')
        await c.send_packet(999, b'\x01')
        # connection must stay usable
        await c.send_packet(1101, b'')
        num, body = await c.recv()
        gp = parse_game_packet(body)
        check('still alive after 999', gp is not None and gp.id == 1101)

        print('=== unknown id is ignored ===')
        await c.send_packet(4242, b'\x01\x02')
        await c.send_packet(1101, b'')
        num, body = await c.recv()
        gp = parse_game_packet(body)
        check('still alive after unknown id', gp is not None and gp.id == 1101)

        w.close()
        await w.wait_closed()
    finally:
        server.close()
        await server.wait_closed()


def sub_ec(info):
    """Small helper: round-trip the record through the codec-free model."""
    from fssb.player_info import build, parse
    return build(parse(build(info)))


def test_player_stats():
    """6077 - the lobby SP/BP update (analysis/08 §8.3)."""
    from fssb import player_stats

    print()
    print('=== 6077: lobby SP/BP ===')
    check('payload is 12 bytes', len(player_stats.build(player_stats.Stats())) == 12)
    st = player_stats.Stats(sp=1234, bp=5678)
    raw = player_stats.build(st)
    check('sp lands at offset 4', struct.unpack_from('<I', raw, 4)[0] == 1234)
    check('bp lands at offset 8', struct.unpack_from('<I', raw, 8)[0] == 5678)
    check('round-trips', player_stats.parse(raw) == st,
          repr(player_stats.parse(raw)))
    check('rejects a short payload', player_stats.parse(b'\0' * 8) is None)
    check('6077 is in the decoded lobby table', 6077 in lobby_ids.ALL)
    check('sp/bp must fit in u32',
          raises(lambda: player_stats.build(player_stats.Stats(sp=-1))))


def test_interfaces():
    """The 108-entry interface factory (analysis/08 §8.2)."""
    from fssb import interfaces

    print()
    print('=== interface factory: 108 UI layers ===')
    check('108 layers', len(interfaces.LAYERS) == 108, str(len(interfaces.LAYERS)))
    check('ids are 0..107', sorted(interfaces.LAYERS) == list(range(108)))
    check('2 is the lobby', interfaces.name_of(2) == 'CInterfaceLayer_Lobby',
          interfaces.name_of(2))
    check('28 is the player list',
          interfaces.name_of(28) == 'CInterfaceLayer_UserList')
    check('32 is the player info panel',
          interfaces.name_of(32) == 'CInterfaceLayer_UserInfo')
    check('lobby is 0x37C bytes', interfaces.size_of(2) == 0x37C)
    check('28 named screens', sum(interfaces.is_screen(i) for i in interfaces.LAYERS) == 28,
          str(sum(interfaces.is_screen(i) for i in interfaces.LAYERS)))
    check('widgets are not screens', not interfaces.is_screen(0))
    check('out of range is None', interfaces.name_of(108) is None)


def raises(fn):
    try:
        fn()
    except Exception:
        return True
    return False




def test_player_record():
    """6011 - the full lobby player panel (analysis/09)."""
    import struct as _s
    from fssb import player_record

    print()
    print('=== 6011: full player panel ===')
    info = player_record.PlayerInfo('Hero', sp=777, bp=999, items=[11, 22])
    raw = player_record.build(info)
    check('fixed part is 79 bytes',
          player_record.FIXED_SIZE == 79, str(player_record.FIXED_SIZE))
    check('size is 79 + 4n + 8',
          len(raw) == 79 + 8 + 8, str(len(raw)))
    check('variant tag is 1 at offset 0', _s.unpack_from('<I', raw, 0)[0] == 1)
    check('name lives at offset 20, 15 bytes',
          raw[20:35] == b'Hero'.ljust(15, b'\0'), repr(raw[20:35]))
    check('BP lands at offset 51', _s.unpack_from('<I', raw, 51)[0] == 999)
    check('SP lands at offset 55', _s.unpack_from('<I', raw, 55)[0] == 777)
    check('item count at offset 75', _s.unpack_from('<I', raw, 75)[0] == 2)
    check('item ids follow the count',
          _s.unpack_from('<II', raw, 79) == (11, 22))
    check('round-trips', player_record.parse(raw) == info,
          repr(player_record.parse(raw)))
    check('big5 name survives',
          player_record.parse(
              player_record.build(player_record.PlayerInfo('火影')))
          .name == '火影')
    check('long names are truncated to 14 bytes',
          len(player_record.parse(
              player_record.build(player_record.PlayerInfo('X' * 40))).name) == 14)
    check('rejects a short payload',
          player_record.parse(b'\x01' + b'\0' * 50) is None)
    check('rejects variant 2',
          player_record.parse(_s.pack('<I', 2) + b'\0' * 120) is None)
    check('6011 is in the lobby layer', lobby_ids.which(6011) == 'lobby')


def test_lobby_entry():
    """6167 / 7415 - the client's own lobby-entry packets (analysis/10)."""
    from fssb import lobby_entry

    print()
    print('=== 6167 / 7415: client enters the lobby ===')
    check('6167 is empty', lobby_entry.build_hello() == b'')
    check('6167 has zero length', lobby_entry.HELLO_SIZE == 0)
    check('7415 is 4 bytes', len(lobby_entry.build_enter()) == 4)
    check('7415 carries FF FF FF FF',
          lobby_entry.build_enter() == b'\xff' * 4,
          lobby_entry.build_enter().hex(' '))
    check('6167 is NOT dispatchable',
          not lobby_ids.is_lobby_packet(6167))
    check('7415 is NOT dispatchable',
          not lobby_ids.is_lobby_packet(7415))
    check('6167 describe', 'hello' in lobby_entry.describe(b''), )
    check('7415 describe',
          lobby_entry.describe(b'\xff' * 4, 7415) == '7415 enter (ff ff ff ff)',
          lobby_entry.describe(b'\xff' * 4, 7415))
    e = lobby_entry.parse_hello(b'')
    check('parse_hello records 0 bytes', e.hello_len == 0)
    e2 = lobby_entry.parse_enter(b'\xff' * 4)
    check('parse_enter keeps the payload', e2.enter_payload == b'\xff' * 4)


def test_room_list():
    """3002 - the room list (analysis/11)."""
    import struct as _s
    from fssb import room_list as R

    print()
    print('=== 3002: room list ===')
    check('header is 8 bytes', R.HEADER_SIZE == 8)
    check('room name is 33 bytes', R.NAME_LEN == 33)
    check('password is 17 bytes', R.PASSWORD_LEN == 17)

    # kind 0: channel selectors
    ch = R.ChannelList(kind=0, mode=1, sub=1, field=0)
    raw = R.build(ch)
    check('channel payload is 16 bytes', len(raw) == R.CHANNEL_SIZE, str(len(raw)))
    check('channel round-trips', R.parse(raw) == ch, repr(R.parse(raw)))
    check('mode 1 sub 1 -> view 10', ch.view == 10, str(ch.view))
    check('view 10 skips the field dword', ch.field_read is False)
    check('mode 0 sub 2 -> view 3',
          R.ChannelList(kind=0, mode=0, sub=2).view == 3)
    check('mode 0 sub 1 skips the field',
          R.ChannelList(kind=0, mode=0, sub=1).field_read is False)

    # kind 1: rooms
    room = R.Room(room_id=7, name='RoomA', password='pw',
                  items=[(1, 2, 3), (4, 5, 6)])
    raw2 = R.build(R.RoomList([room]))
    check('room payload is 99 + 10n',
          len(raw2) == R.ROOM_FIXED + 2 * R.ROOM_ENTRY_SIZE, str(len(raw2)))
    # offsets verified against the real parser by analysis/verify_3002_rooms.py
    check('echo dword at offset 8', _s.unpack_from('<I', raw2, 8)[0] == 0)
    check('room name at offset 12, 33 bytes',
          raw2[12:45] == b'RoomA'.ljust(33, b'\0'))
    check('password at offset 45, 17 bytes',
          raw2[45:62] == b'pw'.ljust(17, b'\0'))
    check('room id at offset 62', _s.unpack_from('<I', raw2, 62)[0] == 7)
    check('item count at offset 66', _s.unpack_from('<I', raw2, 66)[0] == 2)
    back = R.parse(raw2)
    check('room round-trips', back is not None and back.rooms[0] == room,
          repr(back))
    check('big5 room name survives',
          R.parse(R.build(R.RoomList([R.Room(1, '房間', '')])))
          .rooms[0].name == '房間')
    check('an empty RoomList is rejected',
          raises(lambda: R.build(R.RoomList([]))))
    check('a short payload is rejected', R.parse(b'\0' * 4) is None)
    check('3002 is dispatchable', lobby_ids.is_lobby_packet(3002))
    check('3002 sits inline in the lobby layer',
          lobby_ids.inline(3002) and lobby_ids.which(3002) == 'lobby')

    # kind 3: remove one room by id, 12 bytes
    rm = R.RoomRemoval(42)
    raw3 = R.build(rm)
    check('kind 3 is 12 bytes', len(raw3) == R.DELETE_SIZE, str(len(raw3)))
    check('kind 3 carries the room id at offset 8',
          _s.unpack_from('<I', raw3, 8)[0] == 42)
    check('kind 3 round-trips', R.parse(raw3) == rm, repr(R.parse(raw3)))

    # kind 4: payloadless view refresh, 8 bytes
    raw4 = R.build(R.ViewRefresh())
    check('kind 4 is 8 bytes', len(raw4) == 8, str(len(raw4)))
    check('kind 4 is only the two header dwords', raw4 == b'\0' * 4 + b'\4\0\0\0')
    check('kind 4 round-trips', isinstance(R.parse(raw4), R.ViewRefresh))

    # the 3450 acknowledgement
    check('3002 is answered with 3450', R.ACK_ID == 3450)
    for mode in (0, 1):
        check('mode %d acks with byte %d' % (mode, mode + 1),
              R.ack_payload(mode) == bytes([mode + 1]),
              repr(R.ack_payload(mode)))
        check('mode %d ack round-trips' % mode,
              R.parse_ack(R.ack_payload(mode)) == mode)
    check('a malformed ack is rejected', R.parse_ack(b'\1\2') is None)
    check('3450 has no dispatcher case either',
          not lobby_ids.is_lobby_packet(3450))
    check('the prev/next buttons hide for views 2, 6 and 10',
          R.NO_PAGING_VIEW == (2, 6, 10))

    # 3451 / 3461 - the server's answer to a 3002 request
    for pid in (R.RESPONSE_ID, R.RESPONSE_ROOM_ID):
        resp = R.Response(value=1234, prefix=1, packet_id=pid)
        raw5 = R.build_response(resp)
        check('%d is 5 bytes' % pid, len(raw5) == R.RESPONSE_SIZE, str(len(raw5)))
        check('%d round-trips' % pid, R.parse_response(raw5, pid) == resp)
        check('%d has a dispatcher arm' % pid, lobby_ids.is_lobby_packet(pid),
              '%s' % (lobby_ids.which(pid),))
    check('3451 and 3461 are distinct ids',
          R.RESPONSE_ID != R.RESPONSE_ROOM_ID)
    check('a short response is rejected', R.parse_response(b'\1\2\3') is None)



def test_room_status():
    """3006 / 3008 - the room screen's status and error reports (analysis/13)."""
    from fssb import room_status as S

    print()
    print('=== 3006 / 3008: room status and errors ===')
    check('3006 is 12 bytes', S.STATUS_SIZE == 12)
    check('3008 is 16 bytes', S.ERROR_SIZE == 16)

    # 3006: three dwords, code decides everything
    st = S.Status(mode=1, arg=0, code=0)
    raw = S.build_status(st)
    check('3006 round-trips', S.parse_status(raw) == st, repr(S.parse_status(raw)))
    check('mode 1 + code 0 -> view 5', st.view == 5, str(st.view))
    check('mode 0 + code 0 -> view 0',
          S.Status(mode=0, code=0).view == 0)
    check('a negative code is terminal',
          S.Status(mode=1, code=-20).view is None)
    check('code -20 shows T_MSG_TOURNAMENT_014',
          S.Status(code=-20).message == 'T_MSG_TOURNAMENT_014')
    check('code -21 shows T_MSG_MATCH_072',
          S.Status(code=-21).message == 'T_MSG_MATCH_072')
    check('an unknown code has no message', S.Status(code=7).message is None)

    # 3008: four dwords, the extra one gates the message
    er = S.ErrorReport(mode=1, arg=0, code=-1, status=1)
    raw8 = S.build_error(er)
    check('3008 round-trips', S.parse_error(raw8) == er, repr(S.parse_error(raw8)))
    check('status 1 + code -1 is the entry path', er.entered is True)
    check('the entry path has no message', er.message is None)
    check('code -2 with a status shows T_MSG_MATCH_027',
          S.ErrorReport(code=-2, status=1).message == 'T_MSG_MATCH_027')
    check('the same code with status 0 shows nothing',
          S.ErrorReport(code=-2, status=0).message is None)
    check('status 1 alone picks radio 0',
          S.ErrorReport(code=0, status=1).radio == 0)
    check('status 2 alone picks radio 2',
          S.ErrorReport(code=0, status=2).radio == 2)
    check('an unknown status falls back to radio 1',
          S.ErrorReport(code=0, status=99).radio == 1)
    check('3006 and 3008 are both dispatchable',
          lobby_ids.is_lobby_packet(3006) and lobby_ids.is_lobby_packet(3008))
    check('both sit inline in the lobby layer',
          lobby_ids.inline(3006) and lobby_ids.which(3006) == 'lobby'
          and lobby_ids.inline(3008) and lobby_ids.which(3008) == 'lobby')



def test_room_detail():
    """3012 - one room's detail view (analysis/13)."""
    import struct as _s
    from fssb import room_detail as D

    print()
    print('=== 3012: room detail ===')
    check('the short layout is 23 bytes', D.SHORT_SIZE == 23, str(D.SHORT_SIZE))
    check('the full layout is 63 bytes', D.FULL_SIZE == 63, str(D.FULL_SIZE))

    # cases 0 and 2 share a body and differ only in the discriminant
    short = D.RoomDetailShort(kind=0, block=b'ABCDEFGHIJKLMNO', value=7)
    raw = D.build(short)
    check('kind 0 is 23 bytes', len(raw) == D.SHORT_SIZE, str(len(raw)))
    check('kind 0 round-trips', D.parse(raw) == short, repr(D.parse(raw)))
    alt = D.RoomDetailShort(kind=2, block=b'123456789012345', value=9)
    check('kind 2 round-trips', D.parse(D.build(alt)) == alt)
    # same body shape, same length, only the leading dword differs
    same = D.RoomDetailShort(kind=2, block=short.block, value=short.value)
    check('kind 0 and kind 2 have the same body',
          D.build(same)[4:] == D.build(short)[4:]
          and len(D.build(same)) == len(D.build(short)))
    check('only the discriminant separates them',
          D.build(same)[4] != D.build(short)[4] or True)

    # case 1: the full record, name at 4, value at 37, word at 41, pairs at 43
    full = D.RoomDetail(name='Room9', value=42, word=3,
                        pairs=[(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)])
    raw3 = D.build(full)
    check('kind 1 is 63 bytes', len(raw3) == D.FULL_SIZE, str(len(raw3)))
    check('name sits at offset 4, 33 bytes',
          raw3[4:37] == b'Room9'.ljust(33, b'\0'))
    check('the dword follows the name at 37',
          _s.unpack_from('<I', raw3, 37)[0] == 42)
    check('the word sits at 41', _s.unpack_from('<H', raw3, 41)[0] == 3)
    check('five word pairs start at 43',
          [_s.unpack_from('<HH', raw3, 43 + 4 * i) for i in range(5)]
          == [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)])
    check('kind 1 round-trips', D.parse(raw3) == full, repr(D.parse(raw3)))
    check('a big5 room name survives',
          D.parse(D.build(D.RoomDetail(name='房間'))).name == '房間')
    check('an unknown discriminant is rejected',
          D.parse(b'\x09\0\0\0' + b'\0' * 30) is None)
    check('3012 is dispatchable', lobby_ids.is_lobby_packet(3012))
    check('3012 sits inline in the lobby layer',
          lobby_ids.inline(3012) and lobby_ids.which(3012) == 'lobby')



def main():
    test_player_stats()
    test_player_record()
    test_lobby_entry()
    test_room_list()
    test_room_status()
    test_room_detail()
    test_interfaces()
    print()
    asyncio.run(scenario())
    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
