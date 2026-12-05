"""DEPRECATED — DO NOT USE.

This model was written from the Hex-Rays pseudocode.  The C2S header
permutation and the `len` field semantics are both WRONG (the decompiler
re-ordered 8 individual byte moves into a fake qword build).

Use tools/wire.py instead: it is derived line-by-line from objdump and
passes a bidirectional round-trip for payload lengths 0..39.
Kept only for reference / diffing.
"""
u32=lambda x:x&0xFFFFFFFF
def rotl(v,n): return u32((v<<n)|(v>>(32-n)))

class Sched:
    """Key schedule for one FS TCP connection, derived from:
       sub_C73070 CTCPPacketCoder::InitializeInstance  (constants)
       sub_C73420 (= "+0x3C setter"): client->server (C2S) keys
       sub_C73480 (= "+0x34 setter"): server->client (S2C) keys
       sub_C78BA0 EncodePacket / sub_C78660+sub_C78740 DecodePacket
    """
    def __init__(self, skey, ckey):
        self.skey=u32(skey); self.ckey=u32(ckey)
        self.hdr_seed = rotl(u32(self.skey ^ 0x1DA2C7), 25)
        K = u32(self.skey ^ self.ckey); self.K=K
        E = u32(K ^ 0xAAAAAAAA); D = u32(K ^ 0x55555555)
        self.c2s = dict(k8=E>>5&0xFF, k16=E>>9&0xFFFF, k8b=E>>17&0xFF,
                        k32=u32((E<<11)|(self.ckey>>21)))
        self.s2c = dict(k8=D>>3&0xFF, k16=D>>7&0xFFFF, k8b=D>>2&0xFF,
                        k32=u32((D<<27)|(self.skey>>5)))
        self.c2s_step=[5,1,9,1023]
        self.s2c_step=[31,12,3,11]
        self.c2s_seq = u32((K & 0xFFF) ^ 0xCCC)
        self.s2c_tag = u32(K & 0xFFF)
        self.c2s_cnt = 0
        self.s2c_cnt = 0

    def _xor(self, body, kd):
        n=len(body); i=0; b=bytearray(body)
        k32=kd['k32']
        while n-i>=8:
            for k in range(8): b[i+k]^=(k32>>(8*k))&0xFF
            i+=8
        if n-i>=4:
            for k in range(4): b[i+k]^=(k32>>(8*k))&0xFF
            i+=4
        r=n-i
        if r==1: b[i]^=kd['k8']
        elif r==2:
            b[i]^=kd['k16']&0xFF; b[i+1]^=(kd['k16']>>8)&0xFF
        elif r==3:
            b[i]^=kd['k16']&0xFF; b[i+1]^=(kd['k16']>>8)&0xFF; b[i+2]^=kd['k8b']
        return b

    def _bump(self, kd, st):
        kd['k8']=(kd['k8']+st[0])&0xFF; st[0]=(st[0]+1)&0xFF
        kd['k16']=(kd['k16']+st[1])&0xFFFF; st[1]=(st[1]+1)&0xFFFF
        kd['k8b']=(kd['k8b']+st[2])&0xFF; st[2]=(st[2]+1)&0xFF
        kd['k32']=u32(kd['k32']+st[3]); st[3]=u32(st[3]+1)

    # C2S : produced by client EncodePacket, consumed by server
    def build_c2s(self, op, payload):
        self.c2s_cnt=u32(self.c2s_cnt+1)
        seq=u32(self.c2s_cnt ^ self.K)
        k16=self.c2s['k16']
        v=(op^k16)&0xFFFF; w=((len(payload)+8)^k16)&0xFFFF
        hdr=bytes([(seq>>24)&0xFF, v&0xFF, (seq>>16)&0xFF, (seq>>8)&0xFF,
                   (v>>8)&0xFF, seq&0xFF, w&0xFF, (w>>8)&0xFF])
        body=self._xor(payload,self.c2s); self._bump(self.c2s,self.c2s_step)
        return hdr+bytes(body)

    def parse_c2s(self, pkt):
        h=pkt[:8]; k16=self.c2s['k16']
        op=((h[1]|h[4]<<8)^k16)&0xFFFF
        ln=((h[6]|h[7]<<8)^k16)&0xFFFF
        seq=h[0]<<24|h[3]<<16|h[2]<<8|h[5]
        pl=self._xor(pkt[8:],self.c2s); self._bump(self.c2s,self.c2s_step)
        return op,ln,seq,bytes(pl)

    # S2C : produced by server, consumed by client DecodePacket
    def build_s2c(self, op, payload):
        self.s2c_tag=u32(self.s2c_tag+1)
        tag=u32(self.K ^ self.s2c_tag)
        k16=self.s2c['k16']
        v=(op^k16)&0xFFFF; w=((len(payload)+8)^k16)&0xFFFF
        hdr=bytearray(8)
        hdr[6]=v&0xFF; hdr[0]=(v>>8)&0xFF
        hdr[2]=w&0xFF; hdr[4]=(w>>8)&0xFF
        hdr[3]=tag&0xFF; hdr[7]=(tag>>8)&0xFF; hdr[1]=(tag>>16)&0xFF; hdr[5]=(tag>>24)&0xFF
        body=self._xor(payload,self.s2c); self._bump(self.s2c,self.s2c_step)
        return bytes(hdr)+bytes(body)

    def parse_s2c(self, pkt):   # as the client would
        h=pkt[:8]; k16=self.s2c['k16']
        op=((h[6]|h[0]<<8)^k16)&0xFFFF
        ln=((h[2]|h[4]<<8)^k16)&0xFFFF
        tag=h[3]|h[7]<<8|h[1]<<16|h[5]<<24
        pl=self._xor(pkt[8:],self.s2c); self._bump(self.s2c,self.s2c_step)
        return op,ln,tag,bytes(pl)

if __name__=="__main__":
    s=Sched(0x11223344,0x55667788)
    p=bytes(range(1,42))
    pk=s.build_c2s(6704,p)
    print("c2s :",pk.hex())
    print("c2s :",s.parse_c2s(pk)[:2], "payload", s.parse_c2s(pk)[3]==p)
    q=s.build_s2c(6030,p)
    op,ln,tag,pl=s.parse_s2c(q)
    print("s2c :",q.hex())
    print("s2c :",op,ln,hex(tag),"payload",pl==p)
    # integrity: tag must equal K ^ (K&0xFFF + 1)
    s2=Sched(0x11223344,0x55667788)
    print("tag formula:", hex(tag), "expect", hex(u32(s2.K ^ ((s2.K & 0xFFF)+1))))
