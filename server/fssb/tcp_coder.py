# -*- coding: utf-8 -*-
# Faithful Python model of CTCPPacketCoder (sub_C78BA0 EncodePacket / sub_C78740 DecodePacket),
# reverse-engineered instruction by instruction from FreeStyleU_DEVM.exe.
import struct

class Coder:
    def __init__(self):
        self.m = {}   # byte-addressed model of the object's field area
    # --- raw field accessors ---
    def setd(self, off, v):
        v &= 0xffffffff
        for i in range(4): self.m[off+i] = (v >> (8*i)) & 0xff
    def getd(self, off):
        return sum(self.m.get(off+i, 0) << (8*i) for i in range(4))
    def setw(self, off, v):
        v &= 0xffff
        self.m[off] = v & 0xff; self.m[off+1] = (v >> 8) & 0xff
    def getw(self, off):
        return self.m.get(off, 0) | (self.m.get(off+1, 0) << 8)
    def setb(self, off, v): self.m[off] = v & 0xff
    def getb(self, off): return self.m.get(off, 0)

    # sub_C73070 InitializeInstance(skey, ckey)
    def init_instance(self, skey, ckey, queue_mode=None):
        C = [(0x10,0x1a56db),(0x14,0xe7593),(0x1c,0x87ceb),(0x28,0x11),(0x2c,0),
             (0x30,0xd89e3),(0x40,0x5b01),(0x44,0x14b),(0x58,0xb4e57),(0x60,0),
             (0x6c,0x36eb3),(0x7c,0xc7e1),(0x80,0x1e8479),(0x88,0x18d),(0x94,0x4cd),
             (0x98,0x1da2c7),(0x9c,0xffffff80),(0xa4,0x19),(0xa8,0x7f),(0xac,0xffffff00),
             (0xb0,7),(0xb4,0x9e5f),(0xb8,0xee477),(0xc0,0x99),(0xc4,0xfffff800),
             (0xc8,0x15),(0xcc,0x17),(0xd0,0x7ff),(0xd8,0xb),(0xe0,0x1f),
             (0xe8,0x2419),(0xec,0x2333),(0xf0,0x7b),(0xf4,0xc6),
             (0x100,8),(0x104,0x18),(0x108,0x3ff),(0x118,0xb),(0x11c,1),(0x120,2),
             (0x124,5),(0x128,9),(0x12c,0x11),(0x130,0x1f),(0x134,0xb),(0x138,0x15),
             (0x13c,0x49),(0x144,4),(0x148,9),(0x14c,0xffff0000),(0x154,0xff),
             (0x158,3),(0x160,7),(0x164,2),(0x168,0x80c3b),(0x16c,0x1b),(0x170,5),
             (0x174,0x1e7),(0x178,5)]
        for o,v in C: self.setd(o,v)
        self.setb(0xf8,5); self.setw(0xfa,1); self.setb(0xfc,9)
        self.setb(0x10c,0x1f); self.setw(0x10e,12); self.setb(0x114,3)
        self.setb(0x180,0)
        self.setd(0x180,0); self.setb(0x180,0)
        self.setd(4,0)            # sub_C733E0 SetOwningNode(this,0)
        self.setd(8,0)            # sub_C73400(this,0)   -> queue mode
        if queue_mode is not None: self.setd(8, queue_mode)
        # sub_C73420(skey)
        self.setd(0x3c, skey)
        x = (self.getd(0x98) ^ self.getd(0x3c)) & 0xffffffff
        sh, sl = self.getd(0xa4), self.getd(0xb0)
        self.setd(0x18, ((x << sh) | (x >> sl)) & 0xffffffff)
        # sub_C73480(ckey)
        self.setd(0x34, ckey)
        self.setd(0x54, self.getd(0x3c) ^ self.getd(0x34))
        self.setd(0x8c, self.getd(0x54) ^ 0xAAAAAAAA)
        self.setd(0x90, self.getd(0x54) ^ 0x55555555)
        self.setb(0x5c, (self.getd(0x8c) >> self.getd(0x124)) & 0xff)
        self.setw(0x5e, (self.getd(0x8c) >> self.getd(0x128)) & 0xffff)
        self.setb(0x64, (self.getd(0x8c) >> self.getd(0x12c)) & 0xff)
        self.setd(0x68, ((self.getd(0x8c) << self.getd(0x134)) & 0xffffffff)
                        | (self.getd(0x34) >> self.getd(0x138)))
        self.setb(0x74, (self.getd(0x90) >> self.getd(0x158)) & 0xff)
        self.setw(0x76, (self.getd(0x90) >> self.getd(0x160)) & 0xffff)
        self.setb(0x78, (self.getd(0x90) >> self.getd(0x164)) & 0xff)
        self.setd(0x84, ((self.getd(0x90) << self.getd(0x16c)) & 0xffffffff)
                        | (self.getd(0x3c) >> self.getd(0x170)))
        self.setd(0x90, self.getd(0x54) & 0xfff)
        self.setd(0x8c, self.getd(0x90) ^ 0xccc)
        # per-packet counters reset to 0
        self.setd(0x88, 0)    # tx seq (sub_C78E90 ++[+8C])
        self.setd(0x94, 0)    # rx tag counter (sub_C78E50 ++[+90])
        return self

    def keys(self):
        return dict(K1=self.getb(0x5c), K2=self.getw(0x5e), K3=self.getb(0x64),
                    K4=self.getd(0x68), X=self.getd(0x54), seedB=self.getd(0x8c))

    # ---- tx path ----
    def encode(self, num, body: bytes) -> bytes:
        L = len(body)
        pkt = bytearray(8 + L)
        pkt[4:6] = struct.pack('<H', num)
        pkt[6:8] = struct.pack('<H', L)
        pkt[8:] = body
        # sub_C78E90: ++[+8C] ; [+24] = seq ^ [+54]
        seqA = (self.getd(0x8c) + 1) & 0xffffffff
        self.setd(0x8c, seqA)
        self.setd(0x24, seqA ^ self.getd(0x54))
        K2 = self.getw(0x5e)
        pkt[4:6] = struct.pack('<H', struct.unpack('<H', pkt[4:6])[0] ^ K2)
        pkt[6:8] = struct.pack('<H', struct.unpack('<H', pkt[6:8])[0] ^ K2)
        # scramble header into B[0..7]:  B0=B[0x24] B1=lenlo B2=B[0x26] B3=B[0x25] B4=lenhi B5=B[0x27] B6=numlo B7=numhi
        pkt[0:8] = bytes([self.getb(0x24), pkt[4], self.getb(0x26), self.getb(0x25),
                          pkt[7],    self.getb(0x27), pkt[5],         pkt[6]])
        # body XOR with K4, block-wise
        K4 = self.getd(0x68); kb = self.getb(0x5c); kw = self.getw(0x5e); kb4 = self.getb(0x64)
        i, rem = 8, L
        while rem >= 8:
            for k in range(4):
                pkt[i+k]   ^= (K4 >> (8*k)) & 0xff
                pkt[i+4+k] ^= (K4 >> (8*k)) & 0xff
            i += 8; rem -= 8
        while rem >= 4:
            for k in range(4): pkt[i+k] ^= (K4 >> (8*k)) & 0xff
            i += 4; rem -= 4
        # tail: real code XORs the WHOLE u16 key2 for rem 2/3 (not a byte pair trick)
        if rem == 1: pkt[i] ^= kb
        elif rem == 2: pkt[i] ^= kw & 0xff; pkt[i+1] ^= (kw >> 8) & 0xff
        elif rem == 3: pkt[i] ^= kw & 0xff; pkt[i+1] ^= (kw >> 8) & 0xff; pkt[i+2] ^= kb4
        # key rolling
        self.setb(0x5c, (self.getb(0x5c) + self.getb(0xf8)) & 0xff); self.setb(0xf8, (self.getb(0xf8)+1) & 0xff)
        self.setw(0x5e, (self.getw(0x5e) + self.getw(0xfa)) & 0xffff); self.setw(0xfa, (self.getw(0xfa)+1) & 0xffff)
        self.setb(0x64, (self.getb(0x64) + self.getb(0xfc)) & 0xff); self.setb(0xfc, (self.getb(0xfc)+1) & 0xff)
        self.setd(0x68, (self.getd(0x68) + self.getd(0x108)) & 0xffffffff); self.setd(0x108, (self.getd(0x108)+1) & 0xffffffff)
        return bytes(pkt)

    # ---- rx path ----
    def get_packet_len(self, ring, tail, avail):
        """sub_C78660: returns total frame length (len+8) or -1"""
        if self.getd(8) == 0:
            lo, hi = ring[(tail+6) & 0x7fff], ring[(tail+7) & 0x7fff]
            return ((lo | hi << 8) + 8) & 0xffff
        ln = self.getw(0x76) ^ (ring[(tail+2) & 0x7fff] | (ring[(tail+4) & 0x7fff] << 8))
        if ln > avail - 8: return -1
        return (ln + 8) & 0xffff

    def decode(self, ring, tail, body_len):
        """sub_C78740(ring, tail, body_len, &num, body_out) -> (num, body).

        `num` is None when the tag check fails; `body` is None in bare mode
        (where nothing is encrypted and the caller keeps its own copy).
        """
        if self.getd(8) == 0:
            return (ring[(tail+4) & 0x7fff] | (ring[(tail+5) & 0x7fff] << 8)), None
        hdr = bytes(ring[(tail+i) & 0x7fff] for i in range(8))
        tag = hdr[3] | hdr[7] << 8 | hdr[1] << 16 | hdr[5] << 24
        seq = (self.getd(0x90) + 1) & 0xffffffff          # sub_C78E50
        self.setd(0x90, seq)
        if seq != (self.getd(0x54) ^ tag):
            return None, -1
        num = (hdr[6] | (hdr[0] << 8)) ^ self.getw(0x76)
        out = bytearray(ring[(tail+8+i) & 0x7fff] for i in range(body_len))
        K4 = self.getd(0x84); kb = self.getb(0x74); kw = self.getw(0x76); kb4 = self.getb(0x78)
        i, rem = 0, body_len
        while rem >= 8:
            for k in range(4):
                out[i+k]   ^= (K4 >> (8*k)) & 0xff
                out[i+4+k] ^= (K4 >> (8*k)) & 0xff
            i += 8; rem -= 8
        while rem >= 4:
            for k in range(4): out[i+k] ^= (K4 >> (8*k)) & 0xff
            i += 4; rem -= 4
        if rem == 1: out[i] ^= kb
        elif rem == 2: out[i] ^= kw & 0xff; out[i+1] ^= (kw >> 8) & 0xff
        elif rem == 3: out[i] ^= kw & 0xff; out[i+1] ^= (kw >> 8) & 0xff; out[i+2] ^= kb4
        self.setb(0x74, (self.getb(0x74) + self.getb(0x10c)) & 0xff); self.setb(0x10c, (self.getb(0x10c)+1) & 0xff)
        self.setw(0x76, (self.getw(0x76) + self.getw(0x10e)) & 0xffff); self.setw(0x10e, (self.getw(0x10e)+1) & 0xffff)
        self.setb(0x78, (self.getb(0x78) + self.getb(0x114)) & 0xff); self.setb(0x114, (self.getb(0x114)+1) & 0xff)
        self.setd(0x84, (self.getd(0x84) + self.getd(0x118)) & 0xffffffff); self.setd(0x118, (self.getd(0x118)+1) & 0xffffffff)
        return num, bytes(out)

# ============================================================================
# Server-side coder.
#   * decodes what the client's EncodePacket (sub_C78BA0) produced  (C -> S)
#   * encodes what the client's DecodePacket (sub_C78740) expects   (S -> C)
# The two directions use DIFFERENT header layouts and DIFFERENT key sets,
# which is why Encode/Decode are not inverses of each other.
# ============================================================================
class ServerCoder(object):
    """Server-side twin of CTCPPacketCoder, validated against the real client code
    (analysis/emu.py runs the actual exe bytes under unicorn)."""
    def __init__(self, skey, ckey):
        c = Coder().init_instance(skey, ckey)
        self.x      = c.getd(0x54)      # [+0x54] = skey ^ ckey  (tag mask)
        self.k_enc  = dict(b1=c.getb(0x74), w2=c.getw(0x76), b3=c.getb(0x78), d4=c.getd(0x84),
                           s1=c.getb(0x10c), s2=c.getw(0x10e), s3=c.getb(0x114), s4=c.getd(0x118))
        self.k_dec  = dict(b1=c.getb(0x5c), w2=c.getw(0x5e), b3=c.getb(0x64), d4=c.getd(0x68),
                           s1=c.getb(0xf8), s2=c.getw(0xfa), s3=c.getb(0xfc), s4=c.getd(0x108))
        self.ctr_enc = self.x & 0xfff             # client decode counter  = x
        self.ctr_dec = (self.x & 0xfff) ^ 0xccc   # client encode counter  = x^0xCCC
    # ---------------- S -> C ----------------
    def srv_encode(self, num, body: bytes) -> bytes:
        L = len(body); k = self.k_enc
        self.ctr_enc = (self.ctr_enc + 1) & 0xffffffff
        T = self.x ^ self.ctr_enc
        nv = (num ^ k['w2']) & 0xffff
        lv = (L   ^ k['w2']) & 0xffff
        h = bytearray(8)
        h[3] = T & 0xff; h[7] = (T >> 8) & 0xff; h[1] = (T >> 16) & 0xff; h[5] = (T >> 24) & 0xff
        h[0] = (nv >> 8) & 0xff; h[6] = nv & 0xff          # num: hi at B0, lo at B6
        h[2] = lv & 0xff;        h[4] = (lv >> 8) & 0xff   # len: lo at B2, hi at B4
        out = bytearray(8 + L); out[0:8] = h; out[8:] = body
        self._xor(out, 8, L, k)
        self._roll(k)
        return bytes(out)
    def _xor(self, out, off, L, k):
        d4 = k['d4']; i, rem = off, L
        while rem >= 4:
            for j in range(4): out[i+j] ^= (d4 >> (8*j)) & 0xff
            i += 4; rem -= 4
        if rem == 1: out[i] ^= k['b1']
        elif rem == 2: out[i] ^= k['w2'] & 0xff; out[i+1] ^= (k['w2'] >> 8) & 0xff
        elif rem == 3: out[i] ^= k['w2'] & 0xff; out[i+1] ^= (k['w2'] >> 8) & 0xff; out[i+2] ^= k['b3']
    def _roll(self, k):
        k['b1'] = (k['b1'] + k['s1']) & 0xff; k['s1'] = (k['s1'] + 1) & 0xff
        k['w2'] = (k['w2'] + k['s2']) & 0xffff; k['s2'] = (k['s2'] + 1) & 0xffff
        k['b3'] = (k['b3'] + k['s3']) & 0xff; k['s3'] = (k['s3'] + 1) & 0xff
        k['d4'] = (k['d4'] + k['s4']) & 0xffffffff; k['s4'] = (k['s4'] + 1) & 0xffffffff
    # ---------------- C -> S ----------------
    def srv_decode(self, frame: bytes):
        if len(frame) < 8: return None
        k = self.k_dec
        # client's EncodePacket layout: tag = B0 | B3<<8 | B2<<16 | B5<<24
        T = frame[0] | (frame[3] << 8) | (frame[2] << 16) | (frame[5] << 24)
        self.ctr_dec = (self.ctr_dec + 1) & 0xffffffff
        if self.ctr_dec != (self.x ^ T):
            return None          # client would log _LogOut_CheckTag_Failed.log and drop the link
        num = ((frame[1] | (frame[6] << 8)) ^ k['w2']) & 0xffff   # lo@B1 hi@B6
        L   = ((frame[7] | (frame[4] << 8)) ^ k['w2']) & 0xffff   # lo@B7 hi@B4
        if len(frame) < 8 + L: return None
        out = bytearray(frame[8:8+L])
        self._xor(out, 0, L, k)
        self._roll(k)
        return (num, bytes(out))
