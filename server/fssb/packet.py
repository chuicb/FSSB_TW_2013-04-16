# -*- coding: utf-8 -*-
"""The game packet layer: 5-byte header + payload.

Verified against the real composer (sub_C6F480/sub_C6F4C0) and decomposer
(sub_C6EF10) — see analysis/verify_game_packet.py, 60/60 x3.

    [0]    checksum  = sum(bytes[1 .. payloadLen+4]) & 0xFF
    [1..2] packet id = LE u16              <- the dispatcher key
    [3..4] payloadLen= LE u16
    [5..]  payload

Total length = payloadLen + 5, valid range 5..0x4000.

⚠ The client only checks `payloadLen <= 0x4000` and then sums
`bytes[1 .. payloadLen+4]`, so a packet that claims a huge payloadLen while
being physically short makes it read out of bounds (analysis/02 §2.1.1).
Never rely on that: always emit payloadLen == len(payload).
"""
import struct

MAX_PACKET = 0x4000
HEADER_LEN = 5


def checksum(buf):
    """Sum of every byte except the checksum byte itself, mod 256.

    `buf` starts at the id field, i.e. buf[0..1]=id, buf[2..3]=len, buf[4..]=payload.
    """
    return sum(buf) & 0xFF


class GamePacket(object):
    """A decoded game packet."""

    __slots__ = ('id', 'payload')

    def __init__(self, pid, payload):
        self.id = pid
        self.payload = payload

    def __repr__(self):
        return 'GamePacket(id=%d, %d bytes)' % (self.id, len(self.payload))


def build_game_packet(pid, payload=b''):
    """Assemble the 5-byte header + payload."""
    payload = bytes(payload)
    if len(payload) + HEADER_LEN > MAX_PACKET:
        raise ValueError('payload too long: %d' % len(payload))
    body = bytearray(4 + len(payload))
    struct.pack_into('<H', body, 0, pid & 0xffff)
    struct.pack_into('<H', body, 2, len(payload))
    body[4:] = payload
    return bytes([checksum(body)]) + bytes(body)


def parse_game_packet(buf):
    """Validate and split a game packet.

    Returns a GamePacket, or None if the packet is malformed.
    Rejects (rather than reproducing) the client's OOB read: we require the
    declared payload length to match the bytes actually present.
    """
    if len(buf) < HEADER_LEN:
        return None
    want = struct.unpack_from('<H', buf, 3)[0]
    if len(buf) != want + HEADER_LEN:
        return None
    if checksum(buf[1:]) != buf[0]:
        return None
    pid = struct.unpack_from('<H', buf, 1)[0]
    return GamePacket(pid, bytes(buf[HEADER_LEN:]))
