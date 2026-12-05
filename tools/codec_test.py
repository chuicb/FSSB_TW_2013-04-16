u32=lambda x: x&0xFFFFFFFF
def rotr32(v,n): return u32((v>>n)|(v<<(32-n)))

class Coder:
    def __init__(self, skey, ckey):
        self.skey=u32(skey); self.ckey=u32(ckey)
        # constants from CTCPPacketCoder::InitializeInstance
        self.hdr_src = 0x1DA2C7            # c+0x98
        self.sh_hdr = (7, 25)              # rotr by 7 (shr7, shl25)
        X = u32(self.skey ^ self.ckey)
        self.kA = u32(X ^ 0xAAAAAAAA)      # dword used for steps
        self.kB = u32(X ^ 0x55555555)
        # header key bytes (c+0x18..0x1B) = rotr(hdr_src ^ skey, 7)
        v = rotr32(u32(self.hdr_src ^ self.skey),7)
        self.hk = [(v>>(8*i))&0xFF for i in range(4)]
        # payload keys (c+92/94/100/104)
        self.k8a  = (self.kA >> 5) & 0xFF
        self.k16  = (self.kA >> 9) & 0xFFFF
        self.k8b  = (self.kA >> 17) & 0xFF
        self.k32  = u32((self.ckey >> 21) | (self.kA << 11))
        self.k8c  = (self.kB >> 3) & 0xFF
        self.k16b = (self.kB >> 7) & 0xFFFF
        self.k8d  = (self.kB >> 2) & 0xFF
        self.k32b = u32((self.skey >> 5) | (self.kB << 27))
        self.seqconst = u32(self.skey ^ self.ckey)   # c+0x54
        self.enc_seq = u32(self.seqconst & 0xFFF) ^ 0xCCC  # c+0x8C
        self.dec_cnt = u32(self.seqconst & 0xFFF)          # c+0x90
        self.last_op_enc = u32(self.seqconst & 0xFFFF)     # c+0x76 used by decode only
        # evolving steps
        self.st8a, self.st16, self.st8b, self.st32 = 5, 1, 9, 1023   # c+F8,c+FA,c+FC,c+108
        self.st8c, self.st16b, self.st8d = 31, 12, 3                 # c+10C,c+10E,c+114
        self.st32b = 11                                              # c+118

    # ---- encoder (client side) ----
    def encode(self, op, payload):
        # c+0x8C seq accumulator: increments, then seq = acc ^ (skey^ckey)
        self.enc_seq = u32(self.enc_seq + 1)
        seq = u32(self.enc_seq ^ self.seqconst)
        # (skip check-tag duplication; straight build)
        hdr = [0]*8
        hdr[0] = self.hk[0]; hdr[1] = self.hk[1]; hdr[2] = self.hk[2]; hdr[3] = self.hk[3]
        hdr[4] = (op ^ self.k16) & 0xFF
        hdr[5] = (op ^ self.k16) >> 8
        hdr[6] = (len(payload)+8) & 0xFF
        hdr[7] = ((len(payload)+8) >> 8) & 0xFF
        # stack: k0,B0,k2,k1,B3,k3,B1,B2
        st = [self.hk[0], hdr[4], self.hk[2], self.hk[1], hdr[7], self.hk[3], hdr[5], hdr[6]]
        # seq bytes into st[3]=k3 -> the seq value placed at st[0],st[4],st[1],st[5]
        sq = [seq & 0xFF, (seq>>8)&0xFF, (seq>>16)&0xFF, (seq>>24)&0xFF]
        st[0]=sq[3]; st[4]=sq[2]; st[1]=sq[1]; st[5]=sq[3]
        hdr = st[:]
        # xor dwords 4..7 with k16
        for i in (4,):
            v = (hdr[4] | (hdr[5]<<8)) ^ self.k16; hdr[4]=v&0xFF; hdr[5]=(v>>8)&0xFF
            v = (hdr[6] | (hdr[7]<<8)) ^ self.k16; hdr[6]=v&0xFF; hdr[7]=(v>>8)&0xFF
        body = bytearray(payload)
        n=len(body); i=0
        while n-i>=8:
            for k in range(8):
                body[i+k] ^= (self.k32 >> (8*k)) & 0xFF
            i+=8
        if n-i>=4:
            for k in range(4):
                body[i+k] ^= (self.k32 >> (8*k)) & 0xFF
            i+=4
        rem = n-i
        if rem==1: body[i]^=self.k8a
        elif rem==2:
            for k in range(2): body[i+k]^= (self.k16>>(8*k))&0xFF
        elif rem==3:
            for k in range(2): body[i+k]^= (self.k16>>(8*k))&0xFF
            body[i+2]^=self.k8b
        # state updates
        self.k8a=(self.k8a+self.st8a)&0xFF; self.st8a=(self.st8a+1)&0xFF
        self.k16=(self.k16+self.st16)&0xFFFF; self.st16=(self.st16+1)&0xFFFF
        self.k8b=(self.k8b+self.st8b)&0xFF; self.st8b=(self.st8b+1)&0xFF
        self.k32=u32(self.k32+self.st32); self.st32=u32(self.st32+1)
        return bytes(hdr)+bytes(body)

    # ---- decoder (server side mirror) ----
    def decode(self, pkt):
        st = list(pkt[:8])
        # reconstruct: B0=st[1],B1=st[6],B2=st[7],B3=st[4]
        op_v = st[6] | (st[0]<<8)          # k0^B1 low? see notes
        op_v ^= self.last_op_enc
        self.last_op_enc = op_v
        length = ((st[7] ^ 0) ) | 0
        ln = (pkt[6] | (pkt[7]<<8)) ^ self.k16
        body = bytearray(pkt[8:])
        n=len(body); i=0
        while n-i>=8:
            for k in range(8): body[i+k]^= (self.k32>>(8*k))&0xFF
            i+=8
        if n-i>=4:
            for k in range(4): body[i+k]^= (self.k32>>(8*k))&0xFF
            i+=4
        rem=n-i
        if rem==1: body[i]^=self.k8a
        elif rem==2:
            for k in range(2): body[i+k]^=(self.k16>>(8*k))&0xFF
        elif rem==3:
            for k in range(2): body[i+k]^=(self.k16>>(8*k))&0xFF
            body[i+2]^=self.k8b
        self.k8a=(self.k8a+self.st8a)&0xFF; self.st8a=(self.st8a+1)&0xFF
        self.k16=(self.k16+self.st16)&0xFFFF; self.st16=(self.st16+1)&0xFFFF
        self.k8b=(self.k8b+self.st8b)&0xFF; self.st8b=(self.st8b+1)&0xFF
        self.k32=u32(self.k32+self.st32); self.st32=u32(self.st32+1)
        return op_v, ln, bytes(body)

c=Coder(0x12345678, 0x9ABCDEF0)
p=bytes(range(1,38))
e=c.encode(6704,p)
print("encoded:", e.hex())
d=Coder(0x12345678,0x9ABCDEF0)
op,ln,body=d.decode(e)
print("decoded op",op,"len",ln,"payload",body.hex())
print("roundtrip ok:", body==p)
