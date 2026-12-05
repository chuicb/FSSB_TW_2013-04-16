# -*- coding: utf-8 -*-
"""Connection lifecycle for the lobby.

Chapter 6 assumed the client would accept 10007 (ready) and 10032 (enter lobby)
pushed by the server.  Chapter 7 disproved that: those two are *in-process UI
events* on the client, and neither of the two lobby dispatchers has a case for
them, so a server sending them gets silently dropped.

What the client does accept after the handshake is any id in
`fssb.lobby_ids.ALL`.  Of those, only 6011 and 6077 have confirmed meanings so
far: 6011 fills the whole player panel (name/SP/BP/items) and 6077 refreshes
SP/BP.  Both were verified against the real machine code, so those are the only
packets this module pushes.  Everything else stays unimplemented on purpose
rather than guessed at.

    handshake done -> AWAIT_LOGIN
    3005 received  -> LOGGED_IN, then push 6011 (full panel) and 6077 (SP/BP)

See analysis/06_login_flow.md, analysis/07_receive_dispatch.md and
analysis/08_part7_ui_interfaces.md.
"""
import logging

from fssb import lobby_ids
from fssb.login import describe, parse as parse_login
from fssb import lobby_entry, player_record, player_stats, room_list
from fssb.player_record import PlayerInfo
from fssb.player_stats import Stats as PlayerStats
from fssb.player_stats import build as build_stats

log = logging.getLogger('fssb.session')

ID_LOGIN = 3005

# Ids this module *used* to push and now deliberately does not.  Kept so the
# comments above and the tests agree on what was rejected.  (1101 moved to
# player_info.py; it is a P2P in-game packet, not a lobby one.)
#
# Note the asymmetry with lobby_entry: 6167/7415 are *incoming* only.  The
# client sends them when it walks into the lobby and never expects a reply, and
# neither dispatcher has a case for them, so pushing them back would be wrong.
REJECTED = {
    10007: 'in-process UI flag on the client; the lobby dispatchers have no case',
    10032: 'in-process UI switch; same',
    1101: 'a P2P in-game record, not a lobby packet',
}


def on_ready(conn):
    """Called once the handshake completes.

    We do not know yet which packet the lobby waits for, so we only log.  Any
    speculative push would either be ignored (harmless but misleading) or, if
    it collided with a real handler, parse garbage.
    """
    conn.state = 'AWAIT_LOGIN'
    log.info('%s: handshake complete, waiting for the client to talk', conn.peer)


def handle_login(conn, pkt):
    """Client answered with 3005, its credentials."""
    lg = parse_login(pkt.payload)
    if lg is None:
        log.warning('%s: 3005 with unrecognised payload (%d bytes)',
                    conn.peer, len(pkt.payload))
        return
    log.info('%s: %s', conn.peer, describe(pkt.payload))
    if lg.account:
        conn.player_name = lg.account
    conn.state = 'LOGGED_IN'
    log.info('%s: login recorded for %r', conn.peer, conn.player_name)

    # Two lobby packets are confirmed by machine code, so they are the only
    # things we push:
    #
    #   6011  the whole player panel (name + SP + BP + items), handler
    #         sub_70D5E0 which then calls sub_70F350 to fill the widgets
    #   6077  the lightweight SP/BP refresh, handler sub_71A0B0
    #
    # See analysis/09_player_info_6011.md and analysis/08 §8.3.
    #
    # NB: `conn.stats` is the transport's counter dict, so the player's
    # score line gets its own name.
    line = getattr(conn, 'player_stats', None) or PlayerStats(sp=0, bp=0)
    info = getattr(conn, 'player_info', None) or PlayerInfo(
        name=conn.player_name or '', sp=line.sp, bp=line.bp)
    conn.send_packet(player_record.ID, player_record.build(info))
    log.info('%s: sent 6011 %s', conn.peer, player_record.describe(
        player_record.build(info)))
    conn.send_packet(player_stats.ID, build_stats(line))
    log.info('%s: sent 6077 sp=%d bp=%d', conn.peer, line.sp, line.bp)


def handle_hello(conn, pkt):
    """6167 - the client announcing it is in the lobby.

    This is the moment the lobby starts asking for content, so it is where the
    server can push the room list (3002).  Until 6167 arrives the client is
    still building its own view and has nothing to fill.
    """
    log.info('%s: %s', conn.peer, lobby_entry.describe(pkt.payload,
                                                       lobby_entry.ID_HELLO))
    if conn.lobby_entry is None:
        conn.lobby_entry = lobby_entry.Entry()
    conn.lobby_entry.hello_len = len(pkt.payload)
    conn.state = 'IN_LOBBY'

    # 3002, kind 0: "show the public channel list".  Mode 1 / sub 1 gives view
    # state 10, which is the one that skips the trailing field dword - the
    # safest shape while we have no channels to advertise.
    chan = room_list.ChannelList(kind=room_list.KIND_CHANNEL, mode=1, sub=1)
    conn.send_packet(room_list.ID, room_list.build(chan))
    log.info('%s: sent %s', conn.peer, room_list.describe(
        room_list.build(chan)))


def handle_room_list_ack(conn, pkt):
    """3450 - the client acknowledging a 3002, one byte naming the mode.

    sub_709BA0 is the only sender of 3450 and its only caller is the tail of
    sub_709E00, so this byte is the client echoing back which 3002 it
    processed.  Nothing in the client consumes a reply to it.
    """
    log.info('%s: %s', conn.peer, room_list.describe_ack(pkt.payload))
    conn.room_list_ack = room_list.parse_ack(pkt.payload)


def handle_enter(conn, pkt):
    """7415 - the client's lobby-entry payload (a single 0xFFFFFFFF)."""
    log.info('%s: %s', conn.peer, lobby_entry.describe(pkt.payload,
                                                       lobby_entry.ID_ENTER))
    if conn.lobby_entry is None:
        conn.lobby_entry = lobby_entry.Entry()
    conn.lobby_entry.enter_payload = bytes(pkt.payload)


def handlers():
    return {
        ID_LOGIN: handle_login,
        room_list.ACK_ID: handle_room_list_ack,
        lobby_entry.ID_HELLO: handle_hello,
        lobby_entry.ID_ENTER: handle_enter,
    }
