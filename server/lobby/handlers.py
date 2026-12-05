# -*- coding: utf-8 -*-
"""Lobby and room handlers.

These are transport-level handlers: they keep the client alive and answer with
syntactically valid packets.  Only 1101 (player info) is semantically known;
everything else acknowledges or logs.

Semantics established so far
----------------------------
1101  player info, both directions, fully byte-verified against the real
      composer (see analysis/05 and server/fssb/player_info.py).
      The server sends it so the lobby can render the user-info panel:
      name / SP / BP / trophy / skill list.

999   the client posts WM_CLOSE when the payload's first byte is non-zero.
1021  the client calls sub_5FD010 (teardown) likewise.
3107/3108  single dword payload -> sub_712F50 / sub_713080.

Everything else in the lobby switch (38 ids) calls UI update routines that read
fields via the readers catalogued in analysis/04.
"""
import logging
import struct

from fssb import ids
from fssb.player_info import PlayerInfo, build as build_player_info

from . import session

log = logging.getLogger('fssb.lobby')

DEFAULT_NAME = 'Player'


def echo(conn, pkt):
    """Default: log and do nothing.  Keeps the connection alive."""
    log.debug('id=%d len=%d', pkt.id, len(pkt.payload))


def _ack(conn, pid, payload=b''):
    conn.send_packet(pid, payload)


# --------------------------------------------------------------------- lobby
def lobby_player_info(conn, pkt):
    """Serve the player record.  The client may request it or send its own."""
    try:
        incoming = pkt.id == 1101 and len(pkt.payload) > 4
    except Exception:
        incoming = False
    if incoming:
        log.info('%s: client player record (%d bytes)', conn.peer, len(pkt.payload))
    info = PlayerInfo(
        a=conn.game_id or 1001,
        name=conn.player_name,
        b=0,
        c=0,            # SP
        d=0,            # BP
        e=0,
        f=0.0,
        skills=[],
        g=0,            # trophy-ish
    )
    conn.send_packet(1101, build_player_info(info))


def lobby_goodbye(conn, pkt):
    """999: the client is shutting down when payload[0] != 0."""
    flag = pkt.payload[0] if pkt.payload else 0
    log.info('%s: id 999 (shutdown flag=%d)', conn.peer, flag)


def lobby_teardown(conn, pkt):
    """1021: client tears the connection down when payload[0] != 0."""
    flag = pkt.payload[0] if pkt.payload else 0
    log.info('%s: id 1021 (teardown flag=%d)', conn.peer, flag)


def lobby_dword_event(conn, pkt):
    """3107 / 3108: one dword, forwarded to a UI routine."""
    v = struct.unpack_from('<I', pkt.payload, 0)[0] if len(pkt.payload) >= 4 else None
    log.info('%s: id %d dword=%s', conn.peer, pkt.id, v)


# The lobby switch (sub_6F1310) covers these ids.  Anything not registered here
# falls through to echo() via build_handler_map.
LOBBY = {
    1101: lobby_player_info,
    999: lobby_goodbye,
    1021: lobby_teardown,
    3107: lobby_dword_event,
    3108: lobby_dword_event,
}


# ---------------------------------------------------------------------- room
# sub_82DBC0 covers 29 distinct ids.  Room state ownership lives here later.
ROOM = {}


# --------------------------------------------------------------- registration
def build_handler_map(extra=None):
    """Merge room + lobby + session handlers; explicit handlers always win."""
    m = dict(ROOM)
    m.update(LOBBY)
    m.update(session.handlers())
    if extra:
        m.update(extra)
    return m


def on_ready(conn):
    """Drive the post-handshake sequence (see lobby/session.py)."""
    session.on_ready(conn)
