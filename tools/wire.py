#!/usr/bin/env python3
"""Assembly-faithful wire model for CTCPPacketCoder / CTCPClient.

Every line below was taken from `objdump -d -M intel` of the shipped binary,
NOT from the Hex-Rays pseudocode.  The pseudocode is wrong about header byte
order (it reads `((_DWORD*)q)[k]` indices after the compiler had already
re-ordered 8 individual byte moves), so the byte permutation below is read
straight out of `sub_C78BA0` / `sub_C78740`.

  coder+0x04  u32  send_enable      (Encode gate)
  coder+0x08  u32  recv_enable      (Decode gate)
  coder+0x24  u32  c2s_seq          = K ^ c2s_acc, low 4 bytes go to the wire
  coder+0x34  u32  ckey             (2nd arg of InitializeInstance)
  coder+0x3C  u32  skey             (1st arg of InitializeInstance)
  coder+0x54  u32  K  = skey ^ ckey
  coder+0x5C  u8   c2s_k8   = E >> 5
  coder+0x5E  u16  c2s_k16  = E >> 9
  coder+0x64  u8   c2s_k8b  = E >> 17
  coder+0x68  u32  c2s_k32  = (E << 11) | (skey >> 21)
  coder+0x74  u8   s2c_k8   = D >> 3
  coder+0x76  u16  s2c_k16  = D >> 7
  coder+0x78  u8   s2c_k8b  = D >> 2
  coder+0x84  u32  s2c_k32  = (D << 27) | (skey >> 5)
  coder+0x8C  u32  c2s_acc  base (K & 0xFFF) ^ 0xCCC   (+1 per send)
  coder+0x90  u32  s2c_tag  base (K & 0xFFF)           (+1 per recv)
  where E = K ^ 0xAAAAAAAA, D = K ^ 0x55555555

Wire permutations (both 8-byte headers are "shuffled"):

  C2S  (client Encode -> what the server must parse)
    [0] = seq.b0      [1] = op.b0 ^ k16.b0    [2] = seq.b2    [3] = seq.b1
    [4] = len.b1 ^ k16.b1   [5] = seq.b3      [6] = op.b1 ^ k16.b1
    [7] = len.b0 ^ k16.b0
    len = PAYLOAD length (not total)

  S2C  (what the client Decode requires -> what the server must emit)
    [0] = op.b1 ^ k16.b1    [1] = tag.b2      [2] = len.b0 ^ k16.b0
    [3] = tag.b0            [4] = len.b1 ^ k16.b1   [5] = tag.b3
    [6] = op.b0 ^ k16.b0    [7] = tag.b1
    len = PAYLOAD length,  tag = K ^ (++s2c_tag)

Payload XOR stream is identical in shape for both directions:
  floor(n/8) blocks of the 32-bit key, then one 4-byte block, then 1/2/3 tail
  bytes using k8 / k16 / k16+k8b.
"""
import struct


def u32(x):
    return x & 0xFFFFFFFF


INIT = {
    0x10: 1726171, 0x14: 947603, 0x1C: 556267, 0x28: 17, 0x2C: 0,
    0x30: 887267, 0x40: 23297, 0x44: 331, 0x58: 740951, 0x60: 0,
    0x6C: 224947, 0x7C: 51169, 0x80: 1999993, 0x88: 397, 0x94: 1229,
    0x98: 0x1DA2C7, 0x9C: -128, 0xA4: 25, 0xA8: 127, 0xAC: -256,
    0xB0: 7, 0xB4: 40543, 0xB8: 975991, 0xC0: 153, 0xC4: -2048,
    0xC8: 21, 0xCC: 23, 0xD0: 2047, 0xD8: 11, 0xE0: 31, 0xE8: 9241,
    0xEC: 9011, 0xF0: 123, 0xF4: 198, 0xF8: 5, 0xFC: 9, 0x100: 8,
    0x104: 24, 0x108: 1023, 0x10C: 31, 0x114: 3, 0x118: 11, 0x11C: 1,
    0x120: 2, 0x124: 5, 0x128: 9, 0x12C: 17, 0x130: 31, 0x134: 11,
    0x138: 21, 0x13C: 73, 0x144: 4, 0x148: 9, 0x14C: -65536, 0x154: 255,
    0x158: 3, 0x160: 7, 0x164: 2, 0x168: 527419, 0x16C: 27, 0x170: 5,
    0x174: 487, 0x178: 5, 0x180: 0,
}
INIT16 = {0xFA: 1, 0x10E: 12}


class Coder:
    """Byte-addressed mirror of the 0x1xx-byte CTCPPacketCoder object."""

    def __init__(self, skey, ckey):
        self.m = bytearray(0x200)
        for off, v in INIT.items():
            struct.pack_into("<I", self.m, off, v & 0xFFFFFFFF)
        for off, v in INIT16.items():
            struct.pack_into("<H", self.m, off, v)
        self.m[0x180] = 0
        # ---- sub_C73070 tail: sub_C73420(skey) then sub_C73480(ckey)
        self.set_send_key(skey)
        self.set_recv_key(ckey)

    # byte accessors -----------------------------------------------------
    def b(self, o):
        return self.m[o]

    def w(self, o):
        return struct.unpack_from("<H", self.m, o)[0]

    def d(self, o):
        return struct.unpack_from("<I", self.m, o)[0]

    def sb(self, o, v):
        self.m[o] = v & 0xFF

    def sw(self, o, v):
        struct.pack_into("<H", self.m, o, v & 0xFFFF)

    def sd(self, o, v):
        struct.pack_into("<I", self.m, o, v & 0xFFFFFFFF)

    # ---- sub_C73420(skey)  (arg -> +0x3C) ------------------------------
    def set_send_key(self, skey):
        self.sd(0x3C, skey)
        self.sd(0x18, self.d(0x3C) ^ self.d(0x98))
        v = self.d(0x18)
        n = self.d(0xA4)                      # 25
        self.sd(0x18, u32((v << n) | (v >> (32 - n))))

    # ---- sub_C73480(ckey)  (arg -> +0x34) ------------------------------
    def set_recv_key(self, ckey):
        self.sd(0x34, ckey)
        K = u32(self.d(0x34) ^ self.d(0x3C))
        self.sd(0x54, K)
        E = u32(K ^ 0xAAAAAAAA)
        D = u32(K ^ 0x55555555)
        self.sd(0x8C, E)
        self.sd(0x90, D)
        self.sb(0x5C, E >> self.d(0x124))
        self.sw(0x5E, E >> self.d(0x128))
        self.sb(0x64, E >> self.d(0x12C))
        self.sd(0x68, u32((u32(E << self.d(0x134))) |
                          (self.d(0x34) >> self.d(0x138))))   # ckey>>21
        self.sb(0x74, D >> self.d(0x158))
        self.sw(0x76, D >> self.d(0x160))
        self.sb(0x78, D >> self.d(0x164))
        self.sd(0x84, u32((u32(D << self.d(0x16C))) |
                          (self.d(0x3C) >> self.d(0x170))))
        self.sd(0x90, K & 0xFFF)
        self.sd(0x8C, (K & 0xFFF) ^ 0xCCC)

    # ---- sub_C78E90 : advance the C2S sequence -------------------------
    def _advance_c2s(self):
        acc = u32(self.d(0x8C) + 1)
        self.sd(0x8C, acc)
        self.sd(0x24, u32(self.d(0x54) ^ acc))

    # ---- sub_C78BA0 : Encode (client -> server) ------------------------
    def encode(self, pkt):
        """pkt is the 8-byte-header + payload buffer built by sub_C72AF0
        (op at bytes 4..5, payload length at bytes 6..7).  Returns bytes."""
        n = len(pkt)
        assert self.d(0x04) or True
        self._advance_c2s()
        b = bytearray(pkt)
        k16 = self.w(0x5E)
        op = b[4] | (b[5] << 8)
        ln = b[6] | (b[7] << 8)
        opx = op ^ k16
        lnx = ln ^ k16
        seq = self.d(0x24)
        hdr = bytes([
            seq & 0xFF,
            opx & 0xFF,
            (seq >> 16) & 0xFF,
            (seq >> 8) & 0xFF,
            (lnx >> 8) & 0xFF,
            (seq >> 24) & 0xFF,
            (opx >> 8) & 0xFF,
            lnx & 0xFF,
        ])
        body = self._xor(b[8:], 0x68, 0x5C, 0x5E, 0x64)
        self._bump(0x5C, 0xF8, 0x5E, 0xFA, 0x64, 0xFC, 0x68, 0x108)
        return hdr + body

    # ---- sub_C78740 : Decode (server -> client) ------------------------
    def decode(self, pkt):
        """Returns (op, payload) or raises on a bad tag."""
        n = len(pkt)
        q = pkt
        seq = q[3] | (q[7] << 8) | (q[1] << 16) | (q[5] << 24)
        if not self._check_tag(seq):
            raise ValueError("tag mismatch: got %08X" % seq)
        k16 = self.w(0x76)
        op = ((q[6] | (q[0] << 8)) ^ k16) & 0xFFFF
        body = self._xor(q[8:], 0x84, 0x74, 0x76, 0x78)
        self._bump(0x74, 0x10C, 0x76, 0x10E, 0x78, 0x114, 0x84, 0x118)
        return op, body

    def _check_tag(self, seq):
        acc = u32(self.d(0x90) + 1)
        self.sd(0x90, acc)
        return acc == (self.d(0x54) ^ seq)

    # ---- shared payload PRNG ------------------------------------------
    def _xor(self, data, k32o, k8o, k16o, k8bo):
        b = bytearray(data)
        k32 = self.d(k32o)
        n, i = len(b), 0
        while n - i >= 8:
            for k in range(8):
                b[i + k] ^= (k32 >> (8 * k)) & 0xFF
            i += 8
        if n - i >= 4:
            for k in range(4):
                b[i + k] ^= (k32 >> (8 * k)) & 0xFF
            i += 4
        r = n - i
        if r == 1:
            b[i] ^= self.b(k8o)
        elif r == 2:
            b[i] ^= self.b(k16o)
            b[i + 1] ^= self.b(k16o + 1)
        elif r == 3:
            b[i] ^= self.b(k16o)
            b[i + 1] ^= self.b(k16o + 1)
            b[i + 2] ^= self.b(k8bo)
        return b

    def _bump(self, k8o, s8, k16o, s16, k8bo, s8b, k32o, s32):
        self.sb(k8o, self.b(k8o) + self.b(s8))
        self.sb(s8, self.b(s8) + 1)
        self.sw(k16o, self.w(k16o) + self.w(s16))
        self.sw(s16, self.w(s16) + 1)
        self.sb(k8bo, self.b(k8bo) + self.b(s8b))
        self.sb(s8b, self.b(s8b) + 1)
        self.sd(k32o, self.d(k32o) + self.d(s32))
        self.sd(s32, self.d(s32) + 1)


# ---------------------------------------------------------------------------
# counter-parts the *server* implementation needs
# ---------------------------------------------------------------------------
def client_build_c2s(coder, op, payload):
    """Exactly `sub_C72AF0` + `sub_C78BA0`."""
    n = len(payload)
    pkt = bytearray(8 + n)
    struct.pack_into("<H", pkt, 4, op & 0xFFFF)
    struct.pack_into("<H", pkt, 6, n & 0xFFFF)
    pkt[8:] = payload
    return coder.encode(pkt)


def server_parse_c2s(coder, wire):
    """What the server must implement: inverse of client_build_c2s."""
    if len(wire) < 8:
        raise ValueError("short")
    k16 = coder.w(0x5E)
    op = (wire[1] | (wire[6] << 8)) ^ k16
    ln = (wire[7] | (wire[4] << 8)) ^ k16
    seq = wire[0] | (wire[3] << 8) | (wire[2] << 16) | (wire[5] << 24)
    expect = u32(coder.d(0x8C) + 1)
    if expect != u32(coder.d(0x54) ^ seq):
        raise ValueError("c2s seq mismatch")
    coder.sd(0x8C, expect)
    body = coder._xor(wire[8:], 0x68, 0x5C, 0x5E, 0x64)
    coder._bump(0x5C, 0xF8, 0x5E, 0xFA, 0x64, 0xFC, 0x68, 0x108)
    if ln != len(body):
        raise ValueError("len %d != %d" % (ln, len(body)))
    return op, bytes(body)


def server_build_s2c(coder, op, payload):
    """Inverse of client `sub_C78740` / `sub_C78660`."""
    coder.sd(0x90, u32(coder.d(0x90) + 1))
    tag = u32(coder.d(0x54) ^ coder.d(0x90))
    k16 = coder.w(0x76)
    opx = (op ^ k16) & 0xFFFF
    lnx = (len(payload) ^ k16) & 0xFFFF
    hdr = bytes([
        (opx >> 8) & 0xFF,
        (tag >> 16) & 0xFF,
        lnx & 0xFF,
        tag & 0xFF,
        (lnx >> 8) & 0xFF,
        (tag >> 24) & 0xFF,
        opx & 0xFF,
        (tag >> 8) & 0xFF,
    ])
    body = coder._xor(payload, 0x84, 0x74, 0x76, 0x78)
    coder._bump(0x74, 0x10C, 0x76, 0x10E, 0x78, 0x114, 0x84, 0x118)
    return hdr + body


def client_probe_s2c_len(coder, wire):
    """Mirror of sub_C78660, enabled branch: returns payload length."""
    return ((wire[2] | (wire[4] << 8)) ^ coder.w(0x76)) & 0xFFFF


if __name__ == "__main__":
    SKEY, CKEY = 0x11223344, 0x55667788
    c = Coder(SKEY, CKEY)
    K = c.d(0x54)
    print("K=%08X  E=%08X  D=%08X" % (K, c.d(0x8C), c.d(0x90)))
    print("c2s  k8=%02X k16=%04X k8b=%02X k32=%08X" %
          (c.b(0x5C), c.w(0x5E), c.b(0x64), c.d(0x68)))
    print("s2c  k8=%02X k16=%04X k8b=%02X k32=%08X" %
          (c.b(0x74), c.w(0x76), c.b(0x78), c.d(0x84)))
    print("hdr_seed=%08X" % c.d(0x18))

    # --- C2S round trip: client encodes, server parses
    cli, srv = Coder(SKEY, CKEY), Coder(SKEY, CKEY)
    ok = 0
    for n in range(0, 40):
        pay = bytes((i * 7 + n) & 0xFF for i in range(n))
        wire = client_build_c2s(cli, 6704, pay)
        op, got = server_parse_c2s(srv, wire)
        assert op == 6704 and got == pay, (n, op, len(got))
        ok += 1
    print("C2S round trip: %d/40 payload sizes OK" % ok)
    print("  first frame:", client_build_c2s(Coder(SKEY, CKEY), 6704,
                                             bytes(range(41)))[:8].hex())

    # --- S2C round trip: server encodes, client decodes
    srv, cli = Coder(SKEY, CKEY), Coder(SKEY, CKEY)
    ok = 0
    for n in range(0, 40):
        pay = bytes((i * 5 + n) & 0xFF for i in range(n))
        wire = server_build_s2c(srv, 6030, pay)
        ln = client_probe_s2c_len(cli, wire)
        assert ln == n, (n, ln)
        op, got = cli.decode(wire)
        assert op == 6030 and got == pay, (n, op, len(got))
        ok += 1
    print("S2C round trip: %d/40 payload sizes OK" % ok)
    print("  first frame:", server_build_s2c(Coder(SKEY, CKEY), 6030,
                                             bytes(range(41)))[:8].hex())
