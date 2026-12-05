#!/usr/bin/env python3
"""
Reference model of the FreeStyle (FSSB_TW_2013-04-16) TCP packet stack.

  * CTCPPacketCoder  (C782E0 / C73070 / C73420 / C73480 / C78660 / C78740 / C78BA0)
  * 8-byte TCP frame header (CTCPClient::sub_C72AF0 / sub_C72330)
  * 5-byte application header (CPacketComposer C6F3E0 / CPacketDecomposer C6EDA0)

Everything here was derived from FreeStyleU_DEVM.exe.c and is byte-exact with
the client: a frame produced by encode_h2c() is accepted by the real client
(and by decode_h2c() here), and a frame produced by encode_c2h() is what the
real client's sub_C78740 expects.

Run:  python3 coder_ref.py          (self test + demo)
"""
import struct, sys

M32 = 0xFFFFFFFF
SKEY_XOR = 0x453AB2F9   # sub_5C8D60(): *a1 = 1161474809
CKEY_XOR = 0x177EEA12   # sub_5C8D60(): *a2 = 394193426

# opcodes of the transport layer itself
OP_HELLO = 10        # client -> server, plaintext, len 0
OP_KEYREQ = 11       # server -> client, plaintext, len >= 16
OP_KEYREPLY = 12     # client -> server, encoded, len 0
OP_KEEPALIVE = 20000 # both directions
OP_SEND_FAIL = 32118 # client -> server: u16 num, u32 result, u32 wsaerr


def u32(x):
    return x & M32


class Coder:
    """CTCPPacketCoder state (only the fields the TCP path touches)."""

    def __init__(self, skey, ckey):
        self.skey = u32(skey)
        self.ckey = u32(ckey)
        self.M = u32(self.skey ^ self.ckey)          # +84
        A = u32(self.M ^ 0xAAAAAAAA)                 # +140 (temporary)
        B = u32(self.M ^ 0x55555555)                 # +144 (temporary)
        # sub_C73480
        self.txk8 = (A >> 5) & 0xFF                  # +92
        self.txk16 = (A >> 9) & 0xFFFF               # +94
        self.txk8b = (A >> 17) & 0xFF                # +100
        self.txk32 = u32((self.ckey >> 21) | (A << 11))   # +104
        self.rxk8 = (B >> 3) & 0xFF                  # +116
        self.rxk16 = (B >> 7) & 0xFFFF               # +118
        self.rxk8b = (B >> 2) & 0xFF                 # +120
        self.rxk32 = u32((self.skey >> 5) | (B << 27))    # +132
        # the tail of sub_C73480 overwrites +140/+144 with the counters
        self.rx_counter = self.M & 0xFFF             # +144
        self.tx_counter = (self.M & 0xFFF) ^ 0xCCC   # +140
        # step registers (InitializeInstance)
        self.tx_s8, self.tx_s16, self.tx_s8b, self.tx_s32 = 5, 1, 9, 1023    # +248 +250 +252 +264
        self.rx_s8, self.rx_s16, self.rx_s8b, self.rx_s32 = 31, 12, 3, 11    # +268 +270 +276 +280

    # ---- key stepping -------------------------------------------------
    def _adv_tx(self):
        self.txk8 = (self.txk8 + self.tx_s8) & 0xFF;      self.tx_s8 = (self.tx_s8 + 1) & 0xFF
        self.txk16 = (self.txk16 + self.tx_s16) & 0xFFFF; self.tx_s16 = (self.tx_s16 + 1) & 0xFFFF
        self.txk8b = (self.txk8b + self.tx_s8b) & 0xFF;   self.tx_s8b = (self.tx_s8b + 1) & 0xFF
        self.txk32 = u32(self.txk32 + self.tx_s32);       self.tx_s32 = u32(self.tx_s32 + 1)

    def _adv_rx(self):
        self.rxk8 = (self.rxk8 + self.rx_s8) & 0xFF;      self.rx_s8 = (self.rx_s8 + 1) & 0xFF
        self.rxk16 = (self.rxk16 + self.rx_s16) & 0xFFFF; self.rx_s16 = (self.rx_s16 + 1) & 0xFFFF
        self.rxk8b = (self.rxk8b + self.rx_s8b) & 0xFF;   self.rx_s8b = (self.rx_s8b + 1) & 0xFF
        self.rxk32 = u32(self.rxk32 + self.rx_s32);       self.rx_s32 = u32(self.rx_s32 + 1)

    # ---- payload XOR (identical shape for both directions) ------------
    @staticmethod
    def _xor(buf, k32, k8, k16, k8b):
        b = bytearray(buf)
        i, n = 0, len(b)
        while n - i >= 8:
            struct.pack_into("<II", b, i,
                             struct.unpack_from("<I", b, i)[0] ^ k32,
                             struct.unpack_from("<I", b, i + 4)[0] ^ k32)
            i += 8
        if n - i >= 4:
            struct.pack_into("<I", b, i, struct.unpack_from("<I", b, i)[0] ^ k32)
            i += 4
        rem = n - i
        if rem == 1:
            b[i] ^= k8
        elif rem == 2:
            struct.pack_into("<H", b, i, struct.unpack_from("<H", b, i)[0] ^ k16)
        elif rem == 3:
            struct.pack_into("<H", b, i, struct.unpack_from("<H", b, i)[0] ^ k16)
            b[i + 2] ^= k8b
        return bytes(b)

    # ---- client -> server (sub_C78BA0) --------------------------------
    def encode_h2c(self, num, payload=b""):
        """Build a full frame exactly like the client does (after the handshake)."""
        n = len(payload)
        self.tx_counter = u32(self.tx_counter + 1)
        tag = u32(self.tx_counter ^ self.M)
        lo, hi = self.txk16 & 0xFF, (self.txk16 >> 8) & 0xFF
        hdr = bytes([
            tag & 0xFF,                    # 0  tag.b0
            (num & 0xFF) ^ lo,             # 1  num_lo  ^ txk16.lo
            (tag >> 16) & 0xFF,            # 2  tag.b2
            (tag >> 8) & 0xFF,             # 3  tag.b1
            ((n >> 8) & 0xFF) ^ hi,        # 4  len_hi  ^ txk16.hi
            (tag >> 24) & 0xFF,            # 5  tag.b3
            ((num >> 8) & 0xFF) ^ hi,      # 6  num_hi  ^ txk16.hi
            (n & 0xFF) ^ lo,               # 7  len_lo  ^ txk16.lo
        ])
        body = self._xor(payload, self.txk32, self.txk8, self.txk16, self.txk8b)
        self._adv_tx()
        return hdr + body

    def peek_h2c(self, frame):
        """Server-side equivalent of sub_C78660 for a client frame: total length."""
        lo, hi = self.txk16 & 0xFF, (self.txk16 >> 8) & 0xFF
        return ((frame[7] ^ lo) | ((frame[4] ^ hi) << 8)) + 8

    def decode_h2c(self, frame):
        """Server side: (num, payload). Raises ValueError on a tag mismatch."""
        self.tx_counter = u32(self.tx_counter + 1)
        tag = frame[0] | (frame[3] << 8) | (frame[2] << 16) | (frame[5] << 24)
        if tag != u32(self.tx_counter ^ self.M):
            raise ValueError("tag mismatch")
        lo, hi = self.txk16 & 0xFF, (self.txk16 >> 8) & 0xFF
        num = ((frame[1] ^ lo) | ((frame[6] ^ hi) << 8))
        n = ((frame[7] ^ lo) | ((frame[4] ^ hi) << 8))
        body = self._xor(frame[8:8 + n], self.txk32, self.txk8, self.txk16, self.txk8b)
        self._adv_tx()
        return num, body

    # ---- server -> client (inverse of sub_C78740) ----------------------
    def encode_c2h(self, num, payload=b""):
        n = len(payload)
        self.rx_counter = u32(self.rx_counter + 1)
        tag = u32(self.rx_counter ^ self.M)
        lo, hi = self.rxk16 & 0xFF, (self.rxk16 >> 8) & 0xFF
        hdr = bytes([
            ((num >> 8) & 0xFF) ^ hi,      # 0  num_hi ^ rxk16.hi
            (tag >> 16) & 0xFF,            # 1  tag.b2
            (n & 0xFF) ^ lo,               # 2  len_lo ^ rxk16.lo
            tag & 0xFF,                    # 3  tag.b0
            ((n >> 8) & 0xFF) ^ hi,        # 4  len_hi ^ rxk16.hi
            (tag >> 24) & 0xFF,            # 5  tag.b3
            (num & 0xFF) ^ lo,             # 6  num_lo ^ rxk16.lo
            (tag >> 8) & 0xFF,             # 7  tag.b1
        ])
        body = self._xor(payload, self.rxk32, self.rxk8, self.rxk16, self.rxk8b)
        self._adv_rx()
        return hdr + body

    def peek_c2h(self, frame):
        """sub_C78660 on the client: total frame length from bytes 2 and 4."""
        lo, hi = self.rxk16 & 0xFF, (self.rxk16 >> 8) & 0xFF
        return ((frame[2] ^ lo) | ((frame[4] ^ hi) << 8)) + 8

    def decode_c2h(self, frame):
        """sub_C78740: (num, payload). Raises ValueError on a tag mismatch."""
        self.rx_counter = u32(self.rx_counter + 1)
        tag = frame[3] | (frame[7] << 8) | (frame[1] << 16) | (frame[5] << 24)
        if tag != u32(self.rx_counter ^ self.M):
            raise ValueError("tag mismatch")
        lo, hi = self.rxk16 & 0xFF, (self.rxk16 >> 8) & 0xFF
        num = ((frame[6] ^ lo) | ((frame[0] ^ hi) << 8))
        n = ((frame[2] ^ lo) | ((frame[4] ^ hi) << 8))
        body = self._xor(frame[8:8 + n], self.rxk32, self.rxk8, self.rxk16, self.rxk8b)
        self._adv_rx()
        return num, body


# ----------------------------------------------------------------------
# plaintext (pre-handshake) frames: [0..3]=0, [4..5]=num LE, [6..7]=len LE
# ----------------------------------------------------------------------
def plain_frame(num, payload=b""):
    return struct.pack("<IHH", 0, num & 0xFFFF, len(payload)) + payload


def make_keyreq(skey, ckey, total=16):
    """Server -> client num 11.  payload[3..6]=skey^K1, payload[7..10]=ckey^K2."""
    p = bytearray(total)
    struct.pack_into("<I", p, 3, u32(skey ^ SKEY_XOR))
    struct.pack_into("<I", p, 7, u32(ckey ^ CKEY_XOR))
    return plain_frame(OP_KEYREQ, bytes(p))


def parse_keyreq(payload):
    skey = struct.unpack_from("<I", payload, 3)[0] ^ SKEY_XOR
    ckey = struct.unpack_from("<I", payload, 7)[0] ^ CKEY_XOR
    return skey, ckey


# ----------------------------------------------------------------------
# application layer: CPacketComposer / CPacketDecomposer
# ----------------------------------------------------------------------
def compose(num, payload=b""):
    """5-byte header: [0]=checksum, [1..2]=num LE, [3..4]=payload len LE."""
    total = 5 + len(payload)
    assert total <= 0x4000
    b = bytearray(total)
    struct.pack_into("<HH", b, 1, num & 0xFFFF, len(payload))
    b[5:] = payload
    b[0] = sum(b[1:]) & 0xFF
    return bytes(b)


def decompose(buf):
    """Returns (num, payload). Raises ValueError when the checksum is wrong."""
    if len(buf) < 5 or len(buf) > 0x4000:
        raise ValueError("bad size")
    n = struct.unpack_from("<H", buf, 3)[0]
    if (sum(buf[1:5 + n]) & 0xFF) != buf[0]:
        raise ValueError("bad checksum")
    return struct.unpack_from("<H", buf, 1)[0], buf[5:5 + n]


def selftest():
    import os
    ok = True
    for _ in range(200):
        skey, ckey = int.from_bytes(os.urandom(4), "little"), int.from_bytes(os.urandom(4), "little")
        cli = Coder(skey, ckey)          # the client
        srv_tx = Coder(skey, ckey)       # server: "tx" = client's tx keys
        srv_rx = Coder(skey, ckey)       # server: "rx" = client's rx keys
        # handshake
        f = make_keyreq(skey, ckey)
        assert f[4] | (f[5] << 8) == 11
        assert parse_keyreq(f[8:]) == (skey, ckey)
        # client -> server
        for _ in range(30):
            num = int.from_bytes(os.urandom(2), "little")
            n = int.from_bytes(os.urandom(1), "little") % 300
            pay = os.urandom(n)
            fr = cli.encode_h2c(num, pay)
            assert srv_tx.peek_h2c(fr) == len(fr), "server peek"
            assert srv_tx.decode_h2c(fr) == (num, pay), "h2c roundtrip"
            # server -> client
            num2 = int.from_bytes(os.urandom(2), "little")
            pay2 = os.urandom(n)
            fr2 = srv_rx.encode_c2h(num2, pay2)
            assert cli.peek_c2h(fr2) == len(fr2), "client peek"
            assert cli.decode_c2h(fr2) == (num2, pay2), "c2h roundtrip"
        # app layer
        for _ in range(30):
            num = int.from_bytes(os.urandom(2), "little")
            pay = os.urandom(int.from_bytes(os.urandom(1), "little") % 200)
            assert decompose(compose(num, pay)) == (num, pay)
    print("selftest OK (200 sessions x 30 frames each direction + app layer)")
    return ok


def demo():
    skey, ckey = 0x11223344, 0x55667788
    c = Coder(skey, ckey)
    print("skey=%08X ckey=%08X M=%08X" % (skey, ckey, c.M))
    print("txk8=%02X txk16=%04X txk8b=%02X txk32=%08X" % (c.txk8, c.txk16, c.txk8b, c.txk32))
    print("rxk8=%02X rxk16=%04X rxk8b=%02X rxk32=%08X" % (c.rxk8, c.rxk16, c.rxk8b, c.rxk32))
    print("tx_counter=%08X rx_counter=%08X" % (c.tx_counter, c.rx_counter))
    print("plain hello   :", plain_frame(OP_HELLO).hex())
    print("key request   :", make_keyreq(skey, ckey).hex())
    print("first h2c (12):", c.encode_h2c(OP_KEYREPLY).hex())
    print("first c2h (11):", Coder(skey, ckey).encode_c2h(20000).hex())
    print("app 1000      :", compose(1000, struct.pack("<IIf", 1, 2, 3.0)).hex())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
    else:
        demo()
        selftest()
