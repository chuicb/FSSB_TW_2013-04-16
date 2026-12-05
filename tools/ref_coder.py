#!/usr/bin/env python3
"""FreeStyleU 封包密碼器（規格參考實作）。

客戶端（`FreeStyleU_DEVM.exe`）對每個方向各用一份金鑰狀態：

    送出 C2S  → sub_C78BA0（encoder，佈局 A）
    接收 S2C  → sub_C78740（decoder，佈局 B）

**重要**：這兩個函式不是互逆的。原版把 opcode/len 的組裝方式寫成兩套，
因此伺服器端必須：

    解 C2S   → `decode_c2s()`    （= 佈局 A 的逆）
    送 S2C   → `encode_s2c()`    （= 佈局 B 的逆，讓 sub_C78740 讀得懂）

兩者已用 Unicorn 對原版逐位元驗證（見 tools/coder_difftest.py）。

狀態偏移（byte offset，物件大小 0x184）
--------------------------------------
    +0x24  u32  本包 tag            +0x54  u32  tagkey
    +0x5C  u8   送出金鑰 B          +0x5E  u16  送出金鑰 W
    +0x64  u8   送出金鑰 B2         +0x68  u32  送出金鑰 D
    +0x74  u8   接收金鑰 B          +0x76  u16  接收金鑰 W
    +0x78  u8   接收金鑰 B2         +0x84  u32  接收金鑰 D
    +0x8C  u32  送出序號            +0x90  u32  接收序號
    增量：送出 +0xF8(1) +0xFA(2) +0xFC(1) +0x108(4)
          接收 +0x10C(1) +0x10E(2) +0x114(1) +0x118(4)
          （+0x100 / +0x104 為其他用途，coder 不讀）
"""
import struct

TAGV, TAG = 0x24, 0x54
S_B, S_W, S_B2, S_D = 0x5C, 0x5E, 0x64, 0x68
R_B, R_W, R_B2, R_D = 0x74, 0x76, 0x78, 0x84
SEQ_S, SEQ_R = 0x8C, 0x90
SI_B, SI_W, SI_B2, SI_D = 0xF8, 0xFA, 0xFC, 0x108
RI_B, RI_W, RI_B2, RI_D = 0x10C, 0x10E, 0x114, 0x118

# InitializeInstance 寫入的初始增量（送出與接收刻意不同）
SI_DEFAULT = (5, 1, 9, 1023)
RI_DEFAULT = (31, 12, 3, 11)

SIZE = 0x184


class Coder:
    """一份方向成對的金鑰狀態。"""

    def __init__(self, state: bytes = None):
        self.s = bytearray(state if state is not None else SIZE)

    # ---------------- 等價於原版 InitializeInstance ----------------
    def init(self, skey: int = 0, ckey: int = 0) -> 'Coder':
        """重建 CTCPPacketCoder::InitializeInstance 的完整狀態（含增量）。"""
        self.s = bytearray(SIZE)
        self.p32(TAG, (skey ^ ckey) & 0xFFFFFFFF)
        t = (self.u32(TAG) ^ 0xAAAAAAAA) & 0xFFFFFFFF     # 送出側
        u = (self.u32(TAG) ^ 0x55555555) & 0xFFFFFFFF     # 接收側
        self.p8(S_B, t >> 5)
        self.p16(S_W, t >> 9)
        self.p8(S_B2, t >> 17)
        self.p32(S_D, ((t << 11) | (ckey >> 21)) & 0xFFFFFFFF)
        self.p8(R_B, u >> 3)
        self.p16(R_W, u >> 7)
        self.p8(R_B2, u >> 2)
        self.p32(R_D, ((u << 27) | (skey >> 5)) & 0xFFFFFFFF)
        self.p32(SEQ_R, self.u32(TAG) & 0xFFF)
        self.p32(SEQ_S, (self.u32(SEQ_R) ^ 0xCCC) & 0xFFFFFFFF)
        for o, v in zip((SI_B, SI_W, SI_B2, SI_D), SI_DEFAULT):
            self.p8(o, v)
        self.p8(SI_D, SI_DEFAULT[3])          # D 增量是 dword
        for o, v in zip((RI_B, RI_W, RI_B2, RI_D), RI_DEFAULT):
            self.p8(o, v)
        self.p32(RI_D, RI_DEFAULT[3])
        # 上面 p8 對 2/4 byte 欄位只寫低位，重新以正確寬度覆寫
        self.p8(SI_B, 5); self.p16(SI_W, 1); self.p8(SI_B2, 9); self.p32(SI_D, 1023)
        self.p8(RI_B, 31); self.p16(RI_W, 12); self.p8(RI_B2, 3); self.p32(RI_D, 11)
        return self

    # ---------------- raw accessors ----------------
    def u8(self, o):
        return self.s[o]

    def u16(self, o):
        return self.s[o] | (self.s[o + 1] << 8)

    def u32(self, o):
        return int.from_bytes(self.s[o:o + 4], 'little')

    def p8(self, o, v):
        self.s[o] = v & 0xFF

    def p16(self, o, v):
        self.s[o:o + 2] = struct.pack('<H', v & 0xFFFF)

    def p32(self, o, v):
        self.s[o:o + 4] = struct.pack('<I', v & 0xFFFFFFFF)

    # ---------------- key stream ----------------
    def _adv(self, ks, incs):
        b, w, b2, d = ks
        ib, iw, ib2, id_ = incs
        self.p8(b, self.u8(b) + self.u8(ib))
        self.p8(ib, self.u8(ib) + 1)
        self.p16(w, self.u16(w) + self.u16(iw))
        self.p16(iw, self.u16(iw) + 1)
        self.p8(b2, self.u8(b2) + self.u8(ib2))
        self.p8(ib2, self.u8(ib2) + 1)
        self.p32(d, self.u32(d) + self.u32(id_))
        self.p32(id_, self.u32(id_) + 1)

    def _xor(self, buf, off, n, kb, kw, kb2, kd):
        i, end = off, off + n
        while n >= 8:
            k = self.u32(kd)
            for j in range(4):
                buf[i + j] ^= (k >> (8 * j)) & 0xFF
                buf[i + 4 + j] ^= (k >> (8 * j)) & 0xFF
            i += 8
            n -= 8
        if n >= 4:
            k = self.u32(kd)
            for j in range(4):
                buf[i + j] ^= (k >> (8 * j)) & 0xFF
            i += 4
            n -= 4
        if n == 3:
            buf[i] ^= self.u8(kw)
            buf[i + 1] ^= self.u8(kw + 1)
            buf[i + 2] ^= self.u8(kb2)
        elif n == 2:
            buf[i] ^= self.u8(kw)
            buf[i + 1] ^= self.u8(kw + 1)
        elif n == 1:
            buf[i] ^= self.u8(kb)

    # =====================================================================
    # 客戶端視角
    # =====================================================================
    def encode_c2s(self, pkt: bytearray) -> bytearray:
        """原版 sub_C78BA0。pkt = 客戶端內層封包（[+4] 種類,[+6] 長度,[+8:] 本體）。"""
        total = len(pkt)
        seq = (self.u32(SEQ_S) + 1) & 0xFFFFFFFF
        self.p32(SEQ_S, seq)
        self.p32(TAGV, seq ^ self.u32(TAG))

        kw = self.u16(S_W)
        a4 = pkt[4] ^ (kw & 0xFF)
        a5 = pkt[5] ^ (kw >> 8)
        a6 = pkt[6] ^ (kw & 0xFF)
        a7 = pkt[7] ^ (kw >> 8)
        t = bytes(self.s[TAGV:TAGV + 4])

        pkt[0], pkt[1], pkt[2], pkt[3] = t[0], a4, t[2], t[1]
        pkt[4], pkt[5], pkt[6], pkt[7] = a7, t[3], a5, a6

        self._xor(pkt, 8, total - 8, S_B, S_W, S_B2, S_D)
        self._adv((S_B, S_W, S_B2, S_D), (SI_B, SI_W, SI_B2, SI_D))
        return pkt

    def decode_s2c(self, wire: bytes, bodylen: int):
        """原版 sub_C78740。回傳 (opcode, payload) 或丟 ValueError。

        bodylen = 呼叫端已從 sub_C78660 取得的「本體長度」（= 外層總長 - 8）。
        """
        w = bytearray(wire)
        tag = w[3] | (w[7] << 8) | (w[1] << 16) | (w[5] << 24)
        seq = (self.u32(SEQ_R) + 1) & 0xFFFFFFFF
        self.p32(SEQ_R, seq)
        if seq != (self.u32(TAG) ^ tag):
            raise ValueError('tag mismatch (seq %d, tag %08X)' % (seq, tag))

        kw = self.u16(R_W)
        op = (w[6] ^ (kw & 0xFF)) | ((w[0] ^ (kw >> 8)) << 8)

        body = bytearray(w[8:8 + bodylen])
        self._xor(body, 0, len(body), R_B, R_W, R_B2, R_D)
        self._adv((R_B, R_W, R_B2, R_D), (RI_B, RI_W, RI_B2, RI_D))
        return op, bytes(body[1:])          # body[0] = len 高位

    # =====================================================================
    # 伺服器視角
    # =====================================================================
    @staticmethod
    def decode_c2s(wire: bytes, kw: int, kb: int, kb2: int, kd: int,
                   bodylen: int):
        """佈局 A 的逆：把客戶端 sub_C78BA0 的輸出還原。

        回傳 (kind, bodylen_field, payload)。金鑰要用「收到這一包之前」的值。
        """
        w = bytearray(wire)
        kind = (w[1] ^ (kw & 0xFF)) | ((w[6] ^ (kw >> 8)) << 8)
        ln = (w[7] ^ (kw & 0xFF)) | ((w[4] ^ (kw >> 8)) << 8)
        body = bytearray(w[8:8 + bodylen])
        _xor_static(body, kb, kw, kb2, kd)
        return kind, ln, bytes(body[1:])

    def encode_s2c(self, op: int, payload: bytes) -> bytearray:
        """產生客戶端 sub_C78740 讀得懂的封包（佈局 B）。

        序列：++SEQ_R → tag = SEQ_R ^ TAGKEY；本體第 0 byte = len 高位。
        """
        seq = (self.u32(SEQ_R) + 1) & 0xFFFFFFFF
        self.p32(SEQ_R, seq)
        tag = seq ^ self.u32(TAG)

        bodylen = len(payload) + 1
        kw = self.u16(R_W)
        out = bytearray(8 + bodylen)
        out[0] = ((op >> 8) ^ (kw >> 8)) & 0xFF
        out[3] = tag & 0xFF
        out[7] = (tag >> 8) & 0xFF
        out[1] = (tag >> 16) & 0xFF
        out[5] = (tag >> 24) & 0xFF
        out[6] = ((op & 0xFF) ^ (kw & 0xFF)) & 0xFF
        out[2] = ((bodylen & 0xFF) ^ (kw & 0xFF)) & 0xFF
        out[4] = (((bodylen >> 8) & 0xFF) ^ (kw >> 8)) & 0xFF
        body = bytearray(bodylen)
        body[0] = 0
        body[1:] = payload
        _xor_static(body, self.u8(R_B), kw, self.u8(R_B2), self.u32(R_D))
        out[8:] = body
        self._adv((R_B, R_W, R_B2, R_D), (RI_B, RI_W, RI_B2, RI_D))
        return out


def _xor_static(buf, kb, kw, kb2, kd):
    kw_lo, kw_hi = kw & 0xFF, (kw >> 8) & 0xFF
    n, i = len(buf), 0
    while n >= 8:
        k = [kd & 0xFF, (kd >> 8) & 0xFF, (kd >> 16) & 0xFF, (kd >> 24) & 0xFF]
        for j in range(4):
            buf[i + j] ^= k[j]
            buf[i + 4 + j] ^= k[j]
        i += 8
        n -= 8
    if n >= 4:
        k = [kd & 0xFF, (kd >> 8) & 0xFF, (kd >> 16) & 0xFF, (kd >> 24) & 0xFF]
        for j in range(4):
            buf[i + j] ^= k[j]
        i += 4
        n -= 4
    if n == 3:
        buf[i] ^= kw_lo
        buf[i + 1] ^= kw_hi
        buf[i + 2] ^= kb2
    elif n == 2:
        buf[i] ^= kw_lo
        buf[i + 1] ^= kw_hi
    elif n == 1:
        buf[i] ^= kb
    return buf
