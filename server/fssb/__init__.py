# -*- coding: utf-8 -*-
"""FSSB TW server — protocol layer.

Pure, socket-free building blocks so every piece can be unit-tested against the
real client code under unicorn (see analysis/verify_*.py).

Layers, outermost first:

    TCP byte stream
      └─ CTCPPacketCoder frame   (8-byte coded header + XORed body)   [coder.py]
           └─ game packet        (5-byte header: checksum, id, len)   [packet.py]
                └─ payload       (typed fields, see analysis/03 & 04)

During the handshake the coder is in "bare" mode: no encoding at all, but the
same 8-byte header is present with only [4..5]=num and [6..7]=len populated.
"""
from .coder import ServerCoder, BareCoder
from .packet import GamePacket, build_game_packet, parse_game_packet
from . import codec, ids, schemas

__all__ = ['ServerCoder', 'BareCoder', 'GamePacket', 'build_game_packet',
           'parse_game_packet', 'codec', 'ids', 'schemas']
