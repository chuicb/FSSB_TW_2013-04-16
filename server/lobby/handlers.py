# -*- coding: utf-8 -*-
"""First-pass lobby and room handlers.

Scope note: this is a *transport-level* milestone, not a playable server.  Every
handler here answers with a syntactically valid packet so the client advances
state instead of timing out.  Payload contents are filled from the field tables
in analysis/incoming_packets.json where the semantic meaning is obvious; the
rest echo zeros and are marked TODO.

Registering a handler:
    handlers = build_handler_map()
    await fssb.transport.serve(handlers=handlers)
"""
import logging

from fssb.fields import Reader, Writer
from fssb import ids

log = logging.getLogger('fssb.lobby')

# --------------------------------------------------------------------- helper
def echo(conn, pkt):
    """Default: log and do nothing.  Keeps the connection alive."""
    log.debug('echo id=%d len=%d', pkt.id, len(pkt.payload))


def _ack(conn, pid, payload=b''):
    conn.send_packet(pid, payload)


# ------------------------------------------------------------------- LOBBY
# sub_6F1310 covers 38 ids.  Only the ones whose meaning is established are
# listed; the rest fall through to echo().
LOBBY = {}


def lobby_1(conn, pkt):
    """id 1: S->C presence/heartbeat-ish, no readable fields in the client."""
    _ack(conn, 1, b'')


def lobby_2(conn, pkt):
    """id 2: client->server here, but the handler sub_A245B0 also serves S->C 2.

    sub_A245B0 reads: u8,u8,u8,u8,u8, then 8 coords (f32 or u16-compressed).
    TODO: semantics of each field not yet established.
    """
    echo(conn, pkt)


def lobby_4(conn, pkt):
    echo(conn, pkt)


def lobby_5(conn, pkt):
    echo(conn, pkt)


def lobby_13(conn, pkt):
    echo(conn, pkt)


def lobby_34(conn, pkt):
    echo(conn, pkt)


def lobby_35(conn, pkt):
    echo(conn, pkt)


def lobby_36(conn, pkt):
    echo(conn, pkt)


def lobby_44(conn, pkt):
    echo(conn, pkt)


def lobby_900(conn, pkt):
    """id 900: appears in both lobby and room dispatchers — a shared error code."""
    log.info('%s: server returned code 900 (generic failure/notice)', conn.peer)
    echo(conn, pkt)


def lobby_999(conn, pkt):
    """id 999: the client closes the window when it sees this (see analysis/03)."""
    log.warning('%s: client will shut down on id 999', conn.peer)
    echo(conn, pkt)


for _pid in (1, 2, 4, 5, 13, 34, 35, 36, 44, 900, 999):
    LOBBY[_pid] = locals().get('lobby_%d' % _pid, echo)

# ------------------------------------------------------------------- ROOM
# sub_82DBC0 covers 29 distinct ids.  Room state ownership lives here later.
ROOM = {}
for _pid in (1, 2, 3, 4, 5, 6, 7, 8, 12, 13, 14, 15, 16, 17, 20, 21,
             22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 41, 900):
    ROOM[_pid] = echo


# --------------------------------------------------------------- registration
def build_handler_map(extra=None):
    """Merge lobby + room handlers; explicit handlers always win."""
    m = {}
    m.update(LOBBY)
    m.update(ROOM)
    if extra:
        m.update(extra)
    return m
