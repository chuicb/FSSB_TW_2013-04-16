"""TCP/UDP wire codec evidence: coder object layout, header maps, keys, and round-trips.

The audited client's `CTCPPacketCoder` lives at CTCPClient+32860 (`C73070` InitializeInstance,
`C78BA0` EncodePacket, `C78740`/`C78660` DecodePacket/scan). `old_sourcefile/CTCPPacketCoder.cpp`
is the mirror implementation used by the other endpoint; `CUDPPacketCoder` carries fixed keys.
This tool reimplements both codecs byte-exactly, pins the recovered constants to the IDA source,
and publishes the maps. No sockets or client code execution.
"""

from __future__ import annotations

import argparse
import struct

from client import exports, publish, require, row, table

MASK32 = 0xFFFFFFFF
U8 = 0xFF
U16 = 0xFFFF

S1 = 1942215  # +152, GenKey 常數
S3N = 25      # +164
S4N = 7       # +176

# CTCPPacketCoder::InitializeInstance (sub_C73070) constant stores, in source order.
# Only fields with a confirmed role are named; the rest keep their offsets.
CONST_STORES = [
    (16, 4, 1726171, '常數', 'Encryption.h 其餘常數'),
    (20, 4, 947603, '常數', ''),
    (28, 4, 556267, '常數', ''),
    (40, 4, 17, '常數', ''),
    (44, 4, 0, '常數', ''),
    (48, 4, 887267, '常數', ''),
    (64, 4, 23297, '常數', ''),
    (68, 4, 331, '常數', ''),
    (88, 4, 740951, '常數', ''),
    (96, 4, 0, '常數', ''),
    (108, 4, 224947, '常數', ''),
    (124, 4, 51169, '常數', ''),
    (128, 4, 1999993, '常數', ''),
    (136, 4, 397, '常數', ''),
    (148, 4, 1229, '常數', ''),
    (152, 4, S1, 's1', 'GenKey：key = ROTR32(s1 ^ s_key, 7)'),
    (156, 4, -128 & MASK32, '常數', '0xFFFFFF80'),
    (164, 4, S3N, 's3n', 'GenKey 左旋位數'),
    (168, 4, 127, '常數', ''),
    (172, 4, -256 & MASK32, '常數', '0xFFFFFF00'),
    (176, 4, S4N, 's4n', 'GenKey 右旋位數（s3n+s4n=32）'),
    (180, 4, 40543, '常數', ''),
    (184, 4, 975991, '常數', ''),
    (192, 4, 153, '常數', ''),
    (196, 4, -2048 & MASK32, '常數', '0xFFFFF800'),
    (200, 4, 21, '常數', ''),
    (204, 4, 23, '常數', ''),
    (208, 4, 2047, '常數', ''),
    (216, 4, 11, '常數', ''),
    (224, 4, 31, '常數', ''),
    (232, 4, 9241, '常數', ''),
    (236, 4, 9011, '常數', ''),
    (240, 4, 123, '常數', ''),
    (244, 4, 198, '常數', ''),
    (248, 1, 5, 'c1_inc', 'c1_key 每包後 +=，BYTE 溢進'),
    (250, 2, 1, 'c2_inc', 'c2_key 每包後 +=，WORD 溢進'),
    (252, 1, 9, 'c3_inc', 'c3_key 每包後 +=，BYTE 溢進'),
    (256, 4, 8, '常數', ''),
    (260, 4, 24, '常數', ''),
    (264, 4, 1023, 'c4_inc', 'c4_key 每包後 +='),
    (268, 1, 31, 's1_inc', 's1_key 每包後 +=，BYTE 溢進'),
    (270, 2, 12, 's2_inc', 's2_key 每包後 +=，WORD 溢進'),
    (276, 1, 3, 's3_inc', 's3_key 每包後 +=，BYTE 溢進'),
    (280, 4, 11, 's4_inc', 's4_key 每包後 +='),
    (284, 4, 1, '常數', ''),
    (288, 4, 2, '常數', ''),
    (292, 4, 5, 'c_shift1', 'c1_key = (c_tag0 >> 5) & 0xff'),
    (296, 4, 9, 'c_shift2', 'c2_key = (c_tag0 >> 9) & 0xffff'),
    (300, 4, 17, 'c_shift3', 'c3_key = (c_tag0 >> 17) & 0xff'),
    (304, 4, 31, '常數', ''),
    (308, 4, 11, 'c_shift4', 'c4_key 左移位數'),
    (312, 4, 21, 'c_shift5', 'c4_key 併入 c_key 的右移位數（與 c_shift4 和為 32）'),
    (316, 4, 73, '常數', ''),
    (324, 4, 4, '常數', ''),
    (328, 4, 9, '常數', ''),
    (332, 4, -65536 & MASK32, '常數', '0xFFFF0000'),
    (340, 4, 255, '常數', '0xFF'),
    (344, 4, 3, 's_shift1', 's1_key = (s_tag0 >> 3) & 0xff'),
    (352, 4, 7, 's_shift2', 's2_key = (s_tag0 >> 7) & 0xffff'),
    (356, 4, 2, 's_shift3', 's3_key = (s_tag0 >> 2) & 0xff'),
    (360, 4, 527419, '常數', '0x80C3B'),
    (364, 4, 27, 's_shift4', 's4_key 左移位數'),
    (368, 4, 5, 's_shift5', 's4_key 併入 s_key 的右移位數（與 s_shift4 和為 32）'),
    (372, 4, 487, '常數', '0x1E7'),
    (376, 4, 5, '常數', ''),
    (384, 1, 0, '常數', ''),
]

DERIVED = [
    (4, 4, 'm_bEncrypt', '0', '送出啟用；握手第三步後設 1'),
    (8, 4, 'm_bDecrypt', '0', '接收啟用；握手第二步後設 1'),
    (24, 4, 'key', 'ROTR32(s1 ^ s_key, 7)', 'GenKey 產物，未見 codec 使用'),
    (36, 4, 'tag', 'cs_key ^ ++送出計數', 'GenTag 產物，8-byte 標頭的 4 個 tag 位元組來源'),
    (52, 4, 'c_key', 'ckey（握手 body +7）', 'InitializeInstance 第二參數'),
    (60, 4, 's_key', 'skey（握手 body +3）', 'InitializeInstance 第一參數'),
    (84, 4, 'cs_key', 'c_key ^ s_key', 'tag 掩碼與計數初值來源'),
    (92, 1, 'c1_key', '(c_tag0 >> 5) & 0xff', 'c_tag0 = cs_key ^ 0xAAAAAAAA；c 流 body 1-byte 尾'),
    (94, 2, 'c2_key', '(c_tag0 >> 9) & 0xffff', 'c 流 cmd/len 與 2-byte 尾'),
    (100, 1, 'c3_key', '(c_tag0 >> 17) & 0xff', 'c 流 3-byte 尾的第 3 位元組'),
    (104, 4, 'c4_key', '(c_tag0 << 11) | (c_key >> 21)', 'c 流 body 4/8-byte 塊'),
    (116, 1, 's1_key', '(s_tag0 >> 3) & 0xff', 's_tag0 = cs_key ^ 0x55555555；s 流 body 1-byte 尾'),
    (118, 2, 's2_key', '(s_tag0 >> 7) & 0xffff', 's 流 cmd/len 與 2-byte 尾'),
    (120, 1, 's3_key', '(s_tag0 >> 2) & 0xff', 's 流 3-byte 尾的第 3 位元組'),
    (132, 4, 's4_key', '(s_tag0 << 27) | (s_key >> 5)', 's 流 body 4/8-byte 塊'),
    (140, 4, 'c_tag', '(cs_key & 0xfff) ^ 0xccc', 'c 流兩端計數初值；送出前加一，tag = 計數 ^ cs_key'),
    (144, 4, 's_tag', 'cs_key & 0xfff', 's 流兩端計數初值；CheckTag 前加一，失敗登出'),
]

# Wire maps. c-stream = client → server (binary EncodePacket, source DecodePacket).
# s-stream = server → client (source EncodePacket, binary DecodePacket/scan).
WIRE_C = {
    0: ('tag[0]', ''),
    1: ('cmd.lo ^ c2_key', '編碼前框 [4]'),
    2: ('tag[2]', ''),
    3: ('tag[1]', ''),
    4: ('len.hi ^ c2_key', '編碼前框 [7]'),
    5: ('tag[3]', ''),
    6: ('cmd.hi ^ c2_key', '編碼前框 [5]'),
    7: ('len.lo ^ c2_key', '編碼前框 [6]'),
}
WIRE_S = {
    0: ('cmd.hi ^ s2_key', '編碼前框 [5]'),
    1: ('tag[2]', ''),
    2: ('len.lo ^ s2_key', '編碼前框 [6]'),
    3: ('tag[0]', ''),
    4: ('len.hi ^ s2_key', '編碼前框 [7]'),
    5: ('tag[3]', ''),
    6: ('cmd.lo ^ s2_key', '編碼前框 [4]'),
    7: ('tag[1]', ''),
}

UDP_HEADER = [
    (0, 4, 'CertCode', 'm_Key4', '建構時寫 PACKET_CERT_CODE'),
    (4, 2, 'Command', 'm_Key2', ''),
    (6, 2, 'PacketType', 'm_Key2', 'Normal / Reliable / Ack'),
    (8, 2, 'PacketID', 'm_Key2', 'reliable 的序號'),
    (10, 4, 'SendTime', 'm_Key4', ''),
    (14, 2, 'PeerID', 'm_Key2', ''),
    (16, 2, 'DelaySimulateTime', 'm_Key2', ''),
    (18, 2, 'DataLength', 'm_Key2', 'body 長度，不含 20-byte 頭'),
]

UDP_SRC0 = 28109  # s key
UDP_SRC1 = 17459  # c key
UDP_SHIFTS = (5, 9, 17, 11, 21)


class TCPWire:
    """One connection's codec state: shared key material, per-stream counters and stream keys.

    c-stream = client→server (c1..c4), s-stream = server→client (s1..s4). Each stream carries
    one tag counter at each end; encode_c/decode_c share the c-stream schedule in lockstep.
    """

    def __init__(self, skey: int, ckey: int):
        self.s_key = skey & MASK32
        self.c_key = ckey & MASK32
        self.cs_key = (self.c_key ^ self.s_key) & MASK32
        c_tag0 = (self.cs_key ^ 0xAAAAAAAA) & MASK32
        s_tag0 = (self.cs_key ^ 0x55555555) & MASK32
        self.c1 = (c_tag0 >> 5) & U8
        self.c2 = (c_tag0 >> 9) & U16
        self.c3 = (c_tag0 >> 17) & U8
        self.c4 = ((c_tag0 << 11) | (self.c_key >> 21)) & MASK32
        self.s1 = (s_tag0 >> 3) & U8
        self.s2 = (s_tag0 >> 7) & U16
        self.s3 = (s_tag0 >> 2) & U8
        self.s4 = ((s_tag0 << 27) | (self.s_key >> 5)) & MASK32
        mixed = (S1 ^ self.s_key) & MASK32
        self.key = ((mixed >> S4N) | (mixed << S3N)) & MASK32
        self.c_init = ((self.cs_key & 0xFFF) ^ 0xCCC) & MASK32
        self.s_init = self.cs_key & 0xFFF
        self.c_send = self.c_recv = self.c_init
        self.s_send = self.s_recv = self.s_init
        self.c_inc = [5, 1, 9, 1023]
        self.s_inc = [31, 12, 3, 11]

    # --- body XOR and per-packet evolution ------------------------------
    @staticmethod
    def _body(data: bytes, k: tuple[int, int, int, int]) -> bytes:
        k1, k2, k3, k4 = k
        body = bytearray(data)
        n = len(body)
        i = 0
        while n - i >= 8:
            struct.pack_into('<II', body, i, struct.unpack_from('<I', body, i)[0] ^ k4,
                             struct.unpack_from('<I', body, i + 4)[0] ^ k4)
            i += 8
        if n - i >= 4:
            struct.pack_into('<I', body, i, struct.unpack_from('<I', body, i)[0] ^ k4)
            i += 4
        left = n - i
        if left == 3:
            struct.pack_into('<H', body, i, struct.unpack_from('<H', body, i)[0] ^ k2)
            body[i + 2] ^= k3
        elif left == 2:
            struct.pack_into('<H', body, i, struct.unpack_from('<H', body, i)[0] ^ k2)
        elif left == 1:
            body[i] ^= k1
        return bytes(body)

    @staticmethod
    def _evolve(keys: list[int], inc: list[int]):
        masks = (U8, U16, U8, MASK32)
        for i in range(4):
            keys[i] = (keys[i] + inc[i]) & masks[i]
            inc[i] = (inc[i] + 1) & masks[i]

    # --- c-stream (client → server) ------------------------------------
    def encode_c(self, cmd: int, body: bytes = b'') -> bytes:
        self.c_send = (self.c_send + 1) & MASK32
        t = struct.pack('<I', (self.c_send ^ self.cs_key) & MASK32)
        frame = bytearray(8 + len(body))
        struct.pack_into('<HH', frame, 4, cmd & U16, len(body))
        frame[8:] = body
        struct.pack_into('<HH', frame, 4, struct.unpack_from('<H', frame, 4)[0] ^ self.c2,
                         struct.unpack_from('<H', frame, 6)[0] ^ self.c2)
        wire = bytearray(8 + len(body))
        wire[0], wire[1], wire[2], wire[3] = t[0], frame[4], t[2], t[1]
        wire[4], wire[5], wire[6], wire[7] = frame[7], t[3], frame[5], frame[6]
        wire[8:] = self._body(bytes(body), (self.c1, self.c2, self.c3, self.c4))
        self._evolve_keys_c()
        return bytes(wire)

    def _evolve_keys_c(self):
        masks = (U8, U16, U8, MASK32)
        keys = [self.c1, self.c2, self.c3, self.c4]
        for i in range(4):
            keys[i] = (keys[i] + self.c_inc[i]) & masks[i]
            self.c_inc[i] = (self.c_inc[i] + 1) & masks[i]
        self.c1, self.c2, self.c3, self.c4 = keys

    def _evolve_keys_s(self):
        masks = (U8, U16, U8, MASK32)
        keys = [self.s1, self.s2, self.s3, self.s4]
        for i in range(4):
            keys[i] = (keys[i] + self.s_inc[i]) & masks[i]
            self.s_inc[i] = (self.s_inc[i] + 1) & masks[i]
        self.s1, self.s2, self.s3, self.s4 = keys

    def decode_c(self, wire: bytes):
        """Mirror side's DecodePacket: ('ok', cmd, body) / ('short',) / ('badtag', seq)."""
        if len(wire) < 8:
            return ('short',)
        length = (wire[7] | (wire[4] << 8)) ^ self.c2
        if length > len(wire) - 8:
            return ('short',)
        seq = wire[0] | (wire[3] << 8) | (wire[2] << 16) | (wire[5] << 24)
        self.c_recv = (self.c_recv + 1) & MASK32
        if self.c_recv != (seq ^ self.cs_key) & MASK32:
            return ('badtag', seq)
        cmd = (wire[1] | (wire[6] << 8)) ^ self.c2
        plain = self._body(bytes(wire[8:8 + length]), (self.c1, self.c2, self.c3, self.c4))
        self._evolve_keys_c()
        return ('ok', cmd, plain)

    # --- s-stream (server → client) ------------------------------------
    def encode_s(self, cmd: int, body: bytes = b'') -> bytes:
        self.s_send = (self.s_send + 1) & MASK32
        t = struct.pack('<I', (self.s_send ^ self.cs_key) & MASK32)
        frame = bytearray(8 + len(body))
        struct.pack_into('<HH', frame, 4, cmd & U16, len(body))
        frame[8:] = body
        struct.pack_into('<HH', frame, 4, struct.unpack_from('<H', frame, 4)[0] ^ self.s2,
                         struct.unpack_from('<H', frame, 6)[0] ^ self.s2)
        wire = bytearray(8 + len(body))
        wire[0], wire[1], wire[2], wire[3] = frame[5], t[2], frame[6], t[0]
        wire[4], wire[5], wire[6], wire[7] = frame[7], t[3], frame[4], t[1]
        wire[8:] = self._body(bytes(body), (self.s1, self.s2, self.s3, self.s4))
        self._evolve_keys_s()
        return bytes(wire)

    def decode_s(self, wire: bytes):
        """Client-side DecodePacket + length scan: same statuses as decode_c."""
        if len(wire) < 8:
            return ('short',)
        length = (wire[2] | (wire[4] << 8)) ^ self.s2
        if length > len(wire) - 8:
            return ('short',)
        tag = wire[3] | (wire[7] << 8) | (wire[1] << 16) | (wire[5] << 24)
        self.s_recv = (self.s_recv + 1) & MASK32
        if self.s_recv != (tag ^ self.cs_key) & MASK32:
            return ('badtag', tag)
        cmd = (wire[6] | (wire[0] << 8)) ^ self.s2
        plain = self._body(bytes(wire[8:8 + length]), (self.s1, self.s2, self.s3, self.s4))
        self._evolve_keys_s()
        return ('ok', cmd, plain)


def udp_keys() -> tuple[int, int, int, int]:
    tag = ((UDP_SRC0 ^ UDP_SRC1) ^ 0xAAAAAAAA) & MASK32
    k1 = (tag >> UDP_SHIFTS[0]) & U8
    k2 = (tag >> UDP_SHIFTS[1]) & U16
    k3 = (tag >> UDP_SHIFTS[2]) & U8
    k4 = ((tag << UDP_SHIFTS[3]) | (UDP_SRC1 >> UDP_SHIFTS[4])) & MASK32
    return k1, k2, k3, k4


def selfcheck():
    """Round-trips across both implementations, all body lengths, plus schedule locks."""
    for skey, ckey in ((0x12345678, 0x9ABCDEF0), (1, 2), (0, 0), (MASK32, MASK32)):
        client = TCPWire(skey, ckey)
        server = TCPWire(skey, ckey)
        for n in range(21):
            body = bytes((i * 7 + 3) & U8 for i in range(n))
            require(server.decode_c(client.encode_c(1003, body)) == ('ok', 1003, body), f'c round-trip {n} B')
            require(client.decode_s(server.encode_s(2001, body)) == ('ok', 2001, body), f's round-trip {n} B')
        # interleaved streams keep independent schedules
        client, server = TCPWire(skey, ckey), TCPWire(skey, ckey)
        for i in range(4):
            require(server.decode_c(client.encode_c(i, b'x' * i))[0] == 'ok', 'interleave c')
            require(client.decode_s(server.encode_s(i + 100, b'y' * i))[0] == 'ok', 'interleave s')
    # tampered tag is rejected; CheckTag still advanced the counter (then the link dies)
    client, server = TCPWire(7, 9), TCPWire(7, 9)
    bad = bytearray(client.encode_c(5, b'ab'))
    bad[3] ^= 1
    require(server.decode_c(bytes(bad))[0] == 'badtag', 'bad tag rejected')
    require(server.c_recv == client.c_send == client.c_init + 1, 'CheckTag 遞增計數仍前進')
    # short frames
    client, server = TCPWire(7, 9), TCPWire(7, 9)
    pkt = client.encode_c(5, b'abcd')
    require(server.decode_c(pkt[:7])[0] == 'short', 'short header')
    require(server.decode_c(pkt[:10])[0] == 'short', 'short body')
    require(udp_keys() == (0x1A, 0x5541, 0x55, 0x541AA000), 'udp keys')


def evidence():
    """Pin the recovered constants to the audited build's IDA source."""
    from client import source

    text = '\n'.join(source())
    for needle in (
        '*(_DWORD *)(this + 140) = *(_DWORD *)(this + 84) ^ 0xAAAAAAAA',
        '*(_DWORD *)(this + 144) = *(_DWORD *)(this + 84) & 0xFFF',
        'result = *(_DWORD *)(this + 144) ^ 0xCCC',
        '*(_BYTE *)(this + 248) = 5;',
        '*(_DWORD *)(this + 264) = 1023;',
        '*(_DWORD *)(this + 280) = 11;',
        '*(_DWORD *)(this + 308) = 11;',
        '*(_DWORD *)(this + 364) = 27;',
        '*(_DWORD *)(this + 152) = 1942215;',
        '*a1 = 1161474809;',
        '*a2 = 394193426;',
        'CTCPPacketCoder::InitializeInstance(int this, int skey, int ckey)',
        '*(_DWORD *)(this + 104) += (*(_DWORD *)(this + 264))++',
        '*(_DWORD *)(this + 132) += (*(_DWORD *)(this + 280))++',
    ):
        require(needle in text, f'IDA evidence missing: {needle}')


TABLES = {
    'packet-tcp-fields': 'offset size name init role',
    'packet-tcp-wire': 'direction wireByte content plain',
    'packet-tcp-keys': 'name formula sample',
    'packet-udp-wire': 'offset size field mask note',
}

SAMPLE_SKEY = 0x12345678
SAMPLE_CKEY = 0x9ABCDEF0


def run(check: bool, export: bool):
    selfcheck()
    evidence()
    w = TCPWire(SAMPLE_SKEY, SAMPLE_CKEY)
    k1, k2, k3, k4 = udp_keys()

    def init_value(init):
        return init if isinstance(init, str) else (hex(init) if init > 9999 else init)

    with exports(export, TABLES) as record:
        for offset, size, name, init, role in DERIVED:
            record('packet-tcp-fields', offset, size, name, init, role)
        for offset, size, name, init, role in CONST_STORES:
            record('packet-tcp-fields', offset, size, name, init_value(init), role)
        for direction, mapping in (('送出（client→server）', WIRE_C), ('接收（server→client）', WIRE_S)):
            for pos in range(8):
                content, plain = mapping[pos]
                record('packet-tcp-wire', direction, pos, content, plain)
        keys_rows = [
            ('cs_key', 'c_key ^ s_key', w.cs_key),
            ('c_tag0', 'cs_key ^ 0xAAAAAAAA', (w.cs_key ^ 0xAAAAAAAA) & MASK32),
            ('s_tag0', 'cs_key ^ 0x55555555', (w.cs_key ^ 0x55555555) & MASK32),
            ('c1_key', '(c_tag0 >> 5) & 0xff', w.c1),
            ('c2_key', '(c_tag0 >> 9) & 0xffff', w.c2),
            ('c3_key', '(c_tag0 >> 17) & 0xff', w.c3),
            ('c4_key', '(c_tag0 << 11) | (c_key >> 21)', w.c4),
            ('s1_key', '(s_tag0 >> 3) & 0xff', w.s1),
            ('s2_key', '(s_tag0 >> 7) & 0xffff', w.s2),
            ('s3_key', '(s_tag0 >> 2) & 0xff', w.s3),
            ('s4_key', '(s_tag0 << 27) | (s_key >> 5)', w.s4),
            ('c 流計數初值', '(cs_key & 0xfff) ^ 0xccc', w.c_init),
            ('s 流計數初值', 'cs_key & 0xfff', w.s_init),
        ]
        for name, formula, sample in keys_rows:
            record('packet-tcp-keys', name, formula, sample)
        for offset, size, field, mask, note in UDP_HEADER:
            record('packet-udp-wire', offset, size, field, mask, note)
        record('packet-udp-wire', '-', 1, 'm_Key1', hex(k1), '固定；(m_Tag >> 5) & 0xff')
        record('packet-udp-wire', '-', 2, 'm_Key2', hex(k2), '固定；(m_Tag >> 9) & 0xffff')
        record('packet-udp-wire', '-', 1, 'm_Key3', hex(k3), '固定；(m_Tag >> 17) & 0xff')
        record('packet-udp-wire', '-', 4, 'm_Key4', hex(k4), '固定；(m_Tag << 11) | (17459 >> 21)')

    lines = [
        '# Packet 線上格式：編碼、金鑰與置換',
        '',
        '[TCP 讀法](../tcp.md) · [按 ID 查收發](opcodes.md) · [場上訊息](peer.md) · [工具](../../tools/audit/packet_wire.py)',
        '',
        '資料來自 `old_sourcefile/CTCPPacketCoder.cpp`、`CUDPPacketCoder.cpp` 與受審版 `FreeStyleU_DEVM.exe.c` 的 coder 函式。',
        '兩份實作互為**鏡像**：`old_sourcefile` 是連線另一端的寫法，函式與欄位命名對調，但線上的位元組序列一致。',
        '本頁的「送出」是客戶端送出（c-stream），「接收」是客戶端接收（s-stream）。沒有實際封包樣本；以下是靜態證據與逐位重算。',
        '',
        '## 8-byte 標頭的兩個置換',
        '',
        '編碼前的框是 [8-byte 加 body](../tcp.md)：`[0..3]` 零、`[4..5]` ID、`[6..7]` body 長度。',
        '`cmd`、`len` 先與本流的 2-byte 鑰 XOR，再依下表重排；4 個 tag 位元組來自 `tag = 計數 ^ cs_key`。',
        '兩流的置換**不同**，各自解讀對端的編碼；`tag[3]` 與 `len.hi` 兩流都在 wire[5]、wire[4]。',
    ]
    lines += table('流向', 'wire', '內容', '編碼前位置')
    for direction, mapping in (('送出 c-stream', WIRE_C), ('接收 s-stream', WIRE_S)):
        for pos in range(8):
            content, plain = mapping[pos]
            lines.append(row(direction, pos, content, plain or '–'))
    lines += [
        '',
        'body 從 wire[8] 起：每 8 bytes 兩個 32-bit XOR（4-byte 鑰），滿 4 bytes 一個 32-bit XOR，',
        '尾 3/2/1 bytes 依序用 2+1-byte 鑰、2-byte 鑰、1-byte 鑰。收端同一規則再 XOR 一次即還原。',
        '',
        '## 金鑰：InitializeInstance 兩參數',
        '',
        '握手 `11` 的 body `+3`、`+7` 兩段 4 bytes（little-endian DWORD）各 XOR 一個**寫死掩碼**後，才是 `skey`、`ckey`，',
        '交給 `CTCPPacketCoder::InitializeInstance`（`C73070`）；掩碼來自 `sub_5C8D60`（`.c` L319603，兩個常數，與時間/亂數無關）：',
        '`skey = body[3..6] ^ 0x453AB2F9`、`ckey = body[7..10] ^ 0x177EEA12`（證據：`ProcessCoderPacket` `.c` L1108666–1108686，',
        '並由 `packet_wire.check()` 斷言 `.c` 含 `*a1 = 1161474809;`/`*a2 = 394193426;`）。握手 10/11/12 走明碼通道；',
        '11 的 body 其餘欄位客戶端不讀。',
        f'下表示例取 skey=`{SAMPLE_SKEY:#x}`、ckey=`{SAMPLE_CKEY:#x}`；`cs_key = c_key ^ s_key` 是 tag 與計數初值的根。',
    ]
    lines += table('名稱', '公式', '示例值')
    for name, formula, sample in keys_rows:
        lines.append(row(name, f'`{formula}`', sample))
    lines += [
        '',
        '## 計數、tag 與每包演化',
        '',
        '* 送出計數每包**先加一**再取 `tag = 計數 ^ cs_key`，4 bytes 全進標頭。接收計數每包先加一，驗 `計數 == tag ^ cs_key`。',
        '* 兩流計數**不共用**：c-stream 起點 `(cs_key & 0xfff) ^ 0xccc`，s-stream 起點 `cs_key & 0xfff`。檢查失敗即斷線，寫 `LogOut_CheckTag_Failed.log`。',
        '* 每包（含收端還原後）四把流鑰各自 `+= inc++`：1/3-byte 鑰為 BYTE 溢進、2-byte 鑰為 WORD 溢進、4-byte 鑰 32-bit；',
        '  c 流 inc 初值 `5,1,9,1023`，s 流 `31,12,3,11`，inc 自身也每次加一並按寬度溢進。**漏收一包即永久失步。**',
        '',
        '## 物件欄位表',
        '',
        '`InitializeInstance` 的常數存入（依 .c 存入順序），加已確認用途的派生欄。`m_bEncrypt/m_bDecrypt` 建構時為 0；',
        '[握手](../tcp.md)第二步後收端啟用，送 `12` 後送端才啟用——`10`、`11`、`12` 三包**都在明碼**。',
    ]
    lines += table('位移', '大小', '名稱', '初值', '用途')
    for offset, size, name, init, role in DERIVED:
        lines.append(row(f'+{offset}', size, name, init, role or '–'))
    for offset, size, name, init, role in CONST_STORES:
        lines.append(row(f'+{offset}', size, name, init_value(init), role or '–'))
    lines += [
        '',
        '## UDP：20-byte 頭、固定金鑰',
        '',
        '`CUDPPacketCoder` 不亂序：20-byte 頭逐欄 XOR，欄位位置不變。金鑰寫死在 `GenKey`：',
        f'`m_KeySrc0 = {UDP_SRC0}`（s）、`m_KeySrc1 = {UDP_SRC1}`（c），`m_Tag = (28109 ^ 17459) ^ 0xAAAAAAAA`，',
        f'shifts `{UDP_SHIFTS}` 與 c 流相同；算出 m_Key1=`{k1:#x}`、m_Key2=`{k2:#x}`、m_Key3=`{k3:#x}`、m_Key4=`{k4:#x}`。',
        '原始碼的韓文註解留著「之後再改 key」——**沒有改**。body 的 XOR 規則與 TCP 相同，但用 m_Key1..4 且不演化。',
    ]
    lines += table('位移', '大小', '欄位', 'XOR 鑰', '註')
    for offset, size, field, mask, note in UDP_HEADER:
        lines.append(row(offset, size, field, mask, note or '–'))
    for name, size, val, note in (
        ('m_Key1', 1, hex(k1), '(m_Tag >> 5) & 0xff'),
        ('m_Key2', 2, hex(k2), '(m_Tag >> 9) & 0xffff'),
        ('m_Key3', 1, hex(k3), '(m_Tag >> 17) & 0xff'),
        ('m_Key4', 4, hex(k4), '(m_Tag << 11) | (17459 >> 21)'),
    ):
        lines.append(row('–', size, name, val, note))
    lines += [
        '',
        '## 對讀與限制',
        '',
        '* `old_sourcefile/CTCPPacketCoder.cpp` 的 `EncodePacket`/`DecodePacket` 與受審版互為鏡像：',
        '  以它們各自解讀**對端**編碼的框，位元組序完全吻合（本工具的 round-trip 就是這組合）。',
        '* `Encryption.h` 不在 `old_sourcefile`；shifts、incs 與 `s1/s3n/s4n` 由 `C73070` 的常數存入還原。',
        '* 靜態證據：沒有實機封包樣本，不證明伺服器實作版本、重連後的計數續用或 UDP 的 Reliable/Ack 重送策略。',
        '  這不是連線器，也不提供繞過認證的方法。',
    ]

    publish('packet-wire.md', lines, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    cli.add_argument('--export', action='store_true', help='Write local evidence TSVs to .cache/audit')
    args = cli.parse_args()
    run(args.check, args.export)
