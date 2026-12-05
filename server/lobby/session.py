# -*- coding: utf-8 -*-
"""Connection lifecycle for the lobby.

Chapter 6 assumed the client would accept 10007 (ready) and 10032 (enter lobby)
pushed by the server.  Chapter 7 disproved that: those two are *in-process UI
events* on the client, and neither of the two lobby dispatchers has a case for
them, so a server sending them gets silently dropped.

What the client does accept after the handshake is any id in
`fssb.lobby_ids.ALL`.  The packet that carries the player's own record is not
known yet; until it is, this module keeps its behaviour honest:

    handshake done -> mark the session LOGGED_IN and record what the client sent

Nothing is pushed speculatively.  `EXPECTED` documents the ids a real server
would have to send, so the gap stays visible instead of being papered over.

See analysis/06_login_flow.md and analysis/07_receive_dispatch.md.
"""
import logging

from fssb import lobby_ids
from fssb.login import describe, parse as parse_login

log = logging.getLogger('fssb.session')

ID_LOGIN = 3005

# Ids this module *used* to push and now deliberately does not.  Kept so the
# comments above and the tests agree on what was rejected.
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


def handlers():
    return {ID_LOGIN: handle_login}
