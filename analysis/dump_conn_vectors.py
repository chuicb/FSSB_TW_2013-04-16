# -*- coding: utf-8 -*-
"""Golden vectors for the connection layer: what a *client* puts on the wire.

The TS connection tests need inbound bytes.  They could fake a client by
calling ServerCoder with swapped keys, but that is a guess dressed as a test -
if both sides made the same mistake the test would still pass.  So the bytes
come from the Python oracle, which was itself checked against the machine code
by analysis/verify_coder.py.

    .venv/bin/python analysis/dump_conn_vectors.py
"""
import json
import sys

sys.path.insert(0, 'server')

from fssb import ids
from fssb.coder import ServerCoder, BareCoder
from fssb.packet import build_game_packet
from dump_coder_vectors import _ClientSide

SKEY = 0x11223344
CKEY = 0x55667788
OUT = 'ts/test/vectors/connection.json'


def hx(b):
    return b.hex()


def run_handshake_reply():
    """Drive the real Python Connection through #10 and return its #11 frame."""
    import asyncio

    from fssb import transport

    captured = []

    class FakeWriter(object):
        def write(self, data):
            captured.append(bytes(data))

        def get_extra_info(self, _name):
            return ('test', 0)

    class FakeReader(object):
        pass

    conn = transport.Connection.__new__(transport.Connection)
    # minimal re-init so nothing is half-constructed
    conn.__init__(FakeReader(), FakeWriter(), SKEY, CKEY, {}, None)
    conn._on_connect_request(b'')
    if len(captured) != 1:
        raise AssertionError('expected one #11 frame, got %d' % len(captured))
    frame = captured[0]
    num = frame[4] | (frame[5] << 8)
    ln = frame[6] | (frame[7] << 8)
    assert num == ids.KEY_EXCHANGE, num
    assert ln == 16, ln
    assert len(frame) == 8 + ln, len(frame)
    return frame[8:]      # strip the bare header -> payload only


def main():
    assert hasattr(BareCoder, 'frame_len'), 'oracle changed shape'

    bare = BareCoder()
    # _ClientSide drives the model's own client-encode path - the same code
    # verify_coder.py exercises through the real binary.  Do not fake a client
    # by swapping the keys into ServerCoder: if both sides made the same
    # mistake, both this fixture and the test would agree and still be wrong.
    # ★ One fresh client per distinct connection.  The framed counter advances
    #   on every encode, so generating several vectors from one instance makes
    #   all but the first undecodable by a server that starts at counter 0 --
    #   which is what a real connection does.  Each case below uses its own
    #   instance so that it stands alone.

    cases = {}

    # --- handshake, unframed -------------------------------------------
    cases['connect_request'] = hx(bare.encode(ids.TCP_CONNECT, b''))
    cases['key_confirm'] = hx(bare.encode(ids.KEY_CONFIRM, b''))
    # The #11 reply.  Do NOT hand-build this: an earlier version of this file
    # wrote the raw key instead of key^constant and the "oracle" agreed with a
    # buggy TS implementation, which is exactly the failure mode fixtures exist
    # to prevent.  Run the real Python Connection and capture what it writes.
    cases['expected_key_exchange'] = hx(run_handshake_reply())

    # --- framed game packets (C->S) ------------------------------------
    def framed(pid, payload, skip=0):
        cli = _ClientSide(SKEY, CKEY)
        for _ in range(skip):
            cli.encode(ids.CHANNEL_GAME, b'')      # burn counter ticks
        return hx(cli.encode(ids.CHANNEL_GAME, build_game_packet(pid, payload)))

    # Each of these is the first framed frame of its own connection.
    cases['framed_empty'] = framed(3450, b'')
    cases['framed_one_byte'] = framed(3450, b'\x07')
    cases['framed_multi'] = framed(3450, b'\x01\x02\x03\x04\x05')
    cases['framed_unknown_id'] = framed(9999, b'\xab')
    # A second frame on a live connection, for tests that feed two in a row.
    cases['framed_second'] = framed(3450, b'\x08', skip=1)

    # --- what the server should emit for the same packet ---------------
    # One fresh S->C coder per vector: the encoder has its own counter.
    cases['server_framed_one_byte'] = hx(
        ServerCoder(SKEY, CKEY).encode(ids.CHANNEL_GAME,
                                       build_game_packet(3450, b'\x07')))
    cases['server_framed_3450_empty'] = hx(
        ServerCoder(SKEY, CKEY).encode(ids.CHANNEL_GAME,
                                       build_game_packet(3450, b'')))

    # --- pipelined stream: #12 immediately followed by a game packet ---
    # A fresh client so the counters start at zero, matching a real connection
    # where the client's first framed frame is also its first counter tick.
    pipe = _ClientSide(SKEY, CKEY)
    stream = (bare.encode(ids.KEY_CONFIRM, b'')
              + pipe.encode(ids.CHANNEL_GAME, build_game_packet(3450, b'\x07')))
    cases['pipelined'] = hx(stream)

    # --- a corrupted frame: the first game frame with one byte flipped ----
    # Taken from the pipelined stream so the counter matches what the server
    # expects on its very first framed frame.
    piped = bytes.fromhex(cases['pipelined'])
    twelve = len(bare.encode(ids.KEY_CONFIRM, b''))
    first_game = bytearray(piped[twelve:])
    first_game[2] ^= 0x01
    cases['corrupted_first_game_frame'] = hx(bytes(first_game))

    doc = {
        'note': 'generated by analysis/dump_conn_vectors.py; do not hand-edit',
        'skey': SKEY,
        'ckey': CKEY,
        'cases': cases,
    }
    with open(OUT, 'w') as f:
        json.dump(doc, f, indent=2, sort_keys=True)
        f.write('\n')
    print('wrote %s: %d cases' % (OUT, len(cases)))


if __name__ == '__main__':
    main()
