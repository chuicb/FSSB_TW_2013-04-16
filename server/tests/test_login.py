# -*- coding: utf-8 -*-
"""Full session: handshake -> 10007 -> invite -> 3005 -> 10032 -> 1101.

This is the flow the real client follows (analysis/06).  The simulated client
sends a real 3005 built by fssb.login and checks that the server answers in the
order the client's state machine expects.
"""
import asyncio
import struct
import sys

sys.path.insert(0, 'server')
sys.path.insert(0, 'analysis')

from fssb import ids, lobby_ids, lobby_entry
from fssb.coder import BareCoder
from fssb.login import Login, build as build_login, parse as parse_login
from fssb.packet import build_game_packet, parse_game_packet
from fssb.player_info import parse as parse_player
from fssb.transport import serve
from lobby import build_handler_map, on_ready
from tcp_coder import Coder

SKEY, CKEY = 0xFEEDFACE, 0x0BADCAFE
PORT = 17103
fail = []


class Capture(object):
    """Collect the server's log lines so we can assert on the session state."""

    def __init__(self):
        self.lines = []

    def __call__(self, conn):
        self.lines.append(conn)

    def text(self):
        return [getattr(c, 'state', '?') for c in self.lines]


captured = Capture()


def check(name, cond, extra=''):
    print('  %-48s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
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

    async def recv_packet(self, timeout=3.0):
        """Read frames until a game packet arrives; return (id, payload)."""
        while True:
            need = self._need()
            if need is not None and len(self.buf) >= need:
                raw = bytes(self.buf[:need])
                del self.buf[:need]
                if self.coder is None:
                    num, body = BareCoder.decode(raw)
                    return ('frame', num, body)
                num, body = self.coder.decode(bytearray(raw), 0, need - 8)
                gp = parse_game_packet(body)
                return ('packet', gp.id, gp.payload) if gp else ('bad', 0, b'')
            chunk = await asyncio.wait_for(self.r.read(0x8000), timeout)
            if not chunk:
                return None
            self.buf += chunk

    def _need(self):
        if self.coder is None:
            return BareCoder.frame_len(self.buf)
        if len(self.buf) < 8:
            return None
        mask = self.coder.getw(0x76)
        return (((self.buf[2] | (self.buf[4] << 8)) ^ mask) & 0xffff) + 8


async def scenario():
    def tracked_ready(conn):
        captured(conn)
        on_ready(conn)

    server = await serve('127.0.0.1', PORT, handlers=build_handler_map(),
                         skey=SKEY, ckey=CKEY, on_ready=tracked_ready)
    try:
        r, w = await asyncio.open_connection('127.0.0.1', PORT)
        c = Client(r, w)

        print('=== handshake ===')
        await c.send_bare(ids.TCP_CONNECT)
        kind, num, body = await c.recv_packet()
        check('#11 received', num == ids.KEY_EXCHANGE)
        sk = struct.unpack_from('<I', body, 3)[0] ^ 0x4538A4F9
        ck = struct.unpack_from('<I', body, 7)[0] ^ 0x177F4ED2
        c.coder = Coder().init_instance(sk, ck)
        c.coder.setd(8, 1)
        await c.send_bare(ids.KEY_CONFIRM)

        print('=== server stays quiet (chapter 7) ===')
        # 10007 / 10032 / 1101 are NOT pushable: the client's lobby dispatchers
        # have no case for them (analysis/07).  A correct server sends nothing
        # until the client speaks.
        check('10007 is not a lobby packet',
              not lobby_ids.is_lobby_packet(10007))
        check('10032 is not a lobby packet',
              not lobby_ids.is_lobby_packet(10032))
        check('1101 is not a lobby packet',
              not lobby_ids.is_lobby_packet(1101))
        # 96, not the 158 an earlier decoder reported: sub_6F4690 routes through
        # byte-remap tables, and a byte of 10 means "no case here".  Reading the
        # pointer tables by raw index invented 62 ids that never existed
        # (analysis/15).  79/119/170/203 were among them.
        check('lobby table is the 96 decoded ids',
              len(lobby_ids.ALL) == 96, '(%d)' % len(lobby_ids.ALL))
        check('the 62 phantom ids are gone',
              not any(lobby_ids.is_lobby_packet(p)
                      for p in (79, 119, 170, 203)))
        check('6077 still routes to sub_71A0B0',
              lobby_ids.handler(6077) == 'sub_71A0B0',
              str(lobby_ids.handler(6077)))
        check('7077 is a different packet from 6077',
              lobby_ids.handler(7077) == 'sub_6F7270'
              and lobby_ids.handler(6077) != lobby_ids.handler(7077),
              '%s vs %s' % (lobby_ids.handler(7077),
                            lobby_ids.handler(6077)))
        check('6011 is a lobby packet', lobby_ids.is_lobby_packet(6011))
        check('6011 is in the lobby layer',
              lobby_ids.which(6011) == 'lobby', str(lobby_ids.which(6011)))

        print('=== client sends 3005 unprompted ===')
        lg = Login(account='testacct', password='hunter2', variant=0,
                   a3=7, a4=9)
        raw = build_login(lg)
        check('3005 is 74 bytes', len(raw) == 74, '(%d)' % len(raw))
        await c.send_packet(3005, raw)

        # the server pushes exactly two things, both machine-code verified:
        # 6011 (whole player panel) then 6077 (SP/BP refresh)
        from fssb import player_record, player_stats
        first = await c.recv_packet(timeout=1.0)
        check('server pushes 6011 after 3005',
              first is not None and first[1] == 6011, repr(first and first[1]))
        info = player_record.parse(first[2]) if first else None
        check('6011 payload decodes', info is not None,
              repr(first and len(first[2])))
        check('6011 carries the account name',
              info is not None and info.name == 'testacct',
              repr(info and info.name))

        second = await c.recv_packet(timeout=1.0)
        check('then 6077', second is not None and second[1] == 6077,
              repr(second and second[1]))
        st = player_stats.parse(second[2]) if second else None
        check('6077 payload decodes', st is not None,
              repr(second and second[2].hex(' ')))
        try:
            extra = await c.recv_packet(timeout=0.4)
        except asyncio.TimeoutError:
            extra = None
        check('and nothing else', extra is None, repr(extra))

        print('=== variant B (74-byte login) ===')
        lg1 = Login(account='acct2', password='pw2', variant=1,
                    a3=1, a4=2, a5=3, a6=4, a7=5)
        raw1 = build_login(lg1)
        check('variant B is 74 bytes', len(raw1) == 74, '(%d)' % len(raw1))
        await c.send_packet(3005, raw1)
        got = await c.recv_packet(timeout=1.0)
        check('variant B also gets 6011',
              got is not None and got[1] == 6011, repr(got and got[1]))
        got2 = await c.recv_packet(timeout=1.0)
        check('variant B also gets 6077',
              got2 is not None and got2[1] == 6077, repr(got2 and got2[1]))

        check('the session moved to LOGGED_IN',
              captured.text() == ['LOGGED_IN'], repr(captured.text()))
        check('the server recorded the account name',
              [c.player_name for c in captured.lines] == ['acct2'],
              repr([c.player_name for c in captured.lines]))

        w.close()
        await w.wait_closed()
    finally:
        server.close()
        await server.wait_closed()


def test_login_codec():
    print('=== 3005 codec ===')
    for variant, size in ((0, 74), (1, 74)):
        lg = Login(account='abc', password='xyz', variant=variant, a3=5, a4=6)
        raw = build_login(lg)
        check('variant %d -> %d bytes' % (variant, size), len(raw) == size,
              '(%d)' % len(raw))
        back = parse_login(raw)
        check('variant %d round-trips' % variant,
              back is not None and back.account == 'abc'
              and back.password == 'xyz' and back.variant == variant)
    check('variant 0 tail', build_login(Login(variant=0))[66:74] == b'\xff' * 8)
    # fixed-size fields must be NUL padded, not length prefixed
    raw = build_login(Login(account='ab'))
    check('account field is 33 bytes', raw[8:41] == b'ab' + b'\0' * 31)
    check('password field is 17 bytes', raw[41:58] == b'\0' * 17)
    check('rejects bad length', parse_login(b'\0' * 40) is None)
    check('rejects bad variant', parse_login(b'\x09' + b'\0' * 65) is None)


async def entry_scenario():
    """The client walks into the lobby: it sends 6167 then 7415 (analysis/10)."""
    seen = []

    def tracked(conn):
        seen.append(conn)
        on_ready(conn)

    server = await serve('127.0.0.1', PORT + 1, handlers=build_handler_map(),
                         skey=SKEY, ckey=CKEY, on_ready=tracked)
    try:
        r, w = await asyncio.open_connection('127.0.0.1', PORT + 1)
        c = Client(r, w)

        await c.send_bare(ids.TCP_CONNECT)
        _, num, body = await c.recv_packet()
        sk = struct.unpack_from('<I', body, 3)[0] ^ 0x4538A4F9
        ck = struct.unpack_from('<I', body, 7)[0] ^ 0x177F4ED2
        c.coder = Coder().init_instance(sk, ck)
        c.coder.setd(8, 1)
        await c.send_bare(ids.KEY_CONFIRM)

        await c.send_packet(3005, build_login(
            Login(account='walker', password='pw')))
        # drain the two packets the server pushes on login
        await c.recv_packet(timeout=2.0)
        await c.recv_packet(timeout=2.0)

        print()
        print('=== client enters the lobby: 6167 then 7415 ===')
        check('6167 is empty', lobby_entry.build_hello() == b'')
        check('7415 carries 0xFFFFFFFF',
              lobby_entry.build_enter() == b'\xff' * 4)
        check('6167 has no dispatcher case',
              not lobby_ids.is_lobby_packet(6167))
        check('7415 has no dispatcher case',
              not lobby_ids.is_lobby_packet(7415))

        await c.send_packet(lobby_entry.ID_HELLO, lobby_entry.build_hello())
        await c.send_packet(lobby_entry.ID_ENTER, lobby_entry.build_enter())

        # 6167 is the trigger for the room list, so exactly one 3002 comes back
        from fssb import room_list
        got = await c.recv_packet(timeout=1.0)
        check('6167 triggers a 3002', got is not None and got[1] == 3002,
              repr(got and got[1]))
        ch = room_list.parse(got[2]) if got else None
        check('3002 decodes', ch is not None, repr(got and len(got[2])))
        check('3002 asks for the public channel list',
              isinstance(ch, room_list.ChannelList) and ch.view == 10,
              repr(ch))
        # the client answers every processed 3002 with a one-byte 3450
        await c.send_packet(3450, room_list.ack_payload(ch.mode))
        await asyncio.sleep(0.15)
        check('3450 is recorded', seen[0].room_list_ack == ch.mode,
              repr(seen[0].room_list_ack))
        try:
            extra = await c.recv_packet(timeout=0.5)
        except asyncio.TimeoutError:
            extra = None
        check('and 7415 gets no reply', extra is None,
              repr(extra and extra[1]))
        check('the connection survived both', not w.is_closing())
        check('state moved to IN_LOBBY',
              seen and seen[0].state == 'IN_LOBBY',
              repr(seen and seen[0].state))
        check('the 7415 payload was recorded',
              seen and seen[0].lobby_entry is not None
              and seen[0].lobby_entry.enter_payload == b'\xff' * 4,
              repr(seen and getattr(seen[0], 'lobby_entry', None)))
        w.close()
    finally:
        server.close()


def main():
    test_login_codec()
    print()
    asyncio.run(scenario())
    asyncio.run(entry_scenario())
    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
