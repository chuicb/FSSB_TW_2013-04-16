# -*- coding: utf-8 -*-
"""Frame coders: the outermost layer of the FSSB TCP protocol.

There are two states, selected by two dwords inside the coder object:

    coder[+4] = "allowed to encode"   (SetOwningNode)
    coder[+8] = "framing enabled"     (unbuffered)

Client lifecycle (sub_C72710 → ProcessCoderPacket):

    connect()            coder[+4]=0  coder[+8]=0   ── no traffic
    after WSAConnect     coder[+4]=1  coder[+8]=0   ── BARE mode, sends #10
    after receiving #11  InitializeInstance(skey, ckey)
                         coder[+4]=1  coder[+8]=1   ── FRAMED mode, sends #12

★ InitializeInstance RESETS both flags to 0, and ProcessCoderPacket sets them
  again afterwards.  In our server we simply construct the coder fresh with
  both flags already on, which yields the same key state.

Bare frame (handshake, plaintext, verified against real sub_C78BA0):
    [0..3] = 0
    [4..5] = num  (LE u16)
    [6..7] = len  (LE u16)
    [8..]  = payload

Framed: 8-byte coded header + XORed body, see ServerCoder.
"""
import struct

from .tcp_coder import ServerCoder as _RawServerCoder


class BareCoder(object):
    """Plaintext framing used before the key exchange completes."""

    framing = False

    def encode(self, num, body=b''):
        h = bytearray(8)
        struct.pack_into('<H', h, 4, num & 0xffff)
        struct.pack_into('<H', h, 6, len(body) & 0xffff)
        return bytes(h) + bytes(body)

    # alias so callers can use one name
    srv_encode = encode

    @staticmethod
    def frame_len(buf):
        """Total frame length from the first 8 bytes, or None if incomplete."""
        if len(buf) < 8:
            return None
        return struct.unpack_from('<H', buf, 6)[0] + 8

    @staticmethod
    def decode(buf):
        """Split a complete bare frame into (num, body)."""
        if len(buf) < 8:
            return None
        num, ln = struct.unpack_from('<HH', buf, 4)
        if len(buf) < 8 + ln:
            return None
        return num, bytes(buf[8:8 + ln])


class ServerCoder(_RawServerCoder):
    """Framed-mode coder with the server-facing method names.

    Inherits the exact arithmetic validated 600/600 against the real exe
    (analysis/verify_coder.py).  `encode`/`decode` are thin aliases so that
    callers do not need to remember the srv_ prefix.
    """

    framing = True

    def __init__(self, skey, ckey):
        super(ServerCoder, self).__init__(skey, ckey)

    def encode(self, num, body=b''):
        return self.srv_encode(num, body)

    def decode(self, frame):
        return self.srv_decode(frame)

    @staticmethod
    def frame_len(buf, mask_word):
        """Total length of a Client->Server frame (8-byte header included).

        C->S layout puts len_lo at B7 and len_hi at B4, XORed with the current
        key word at coder[+0x5E].  (The S->C layout differs: it uses B2/B4,
        which is why the client's GetPacketLen cannot measure outbound frames.)

        Returns None if the header is not complete yet, -1 if the announced
        length is implausible.
        """
        if len(buf) < 8:
            return None
        ln = ((buf[7] | (buf[4] << 8)) ^ mask_word) & 0xffff
        if ln > 0x8000:
            return -1
        return ln + 8
