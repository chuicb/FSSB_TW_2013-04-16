def u8(x): return x & 0xFF
def u16(x): return x & 0xFFFF
def u32(x): return x & 0xFFFFFFFF
def gcd(a,b):
    while b: a,b=b,a%b
    return a

class Coder:
    """Reconstruction of CTCPPacketCoder (client side)."""
    # enable byte: 1 = encrypted (session established and not 'plain' mode)
    def __init__(self, skey, ckey):
        self.enable = 0          # c+8  (unbuffered / "use crypto")
        self.enc_key = 0         # c+4
        self.seq = 0             # c+40 (dword)
        self.key = 0x1A5A9B        # c+16
        self.g = 0xE7623           # c+20
        self.m = 0x87CEB           # c+28
        self.inv = 17             # c+40?? (size 40 = 17)
        self.skey = skey&0xFFFFFFFF
        self.ckey = ckey&0xFFFFFFFF
        # session/client keys derived (see sub_C73420/480)
        self.k_c = u32(0x1A5A9B ^ self.skey)      # c+60?? placeholder
        self.recv_off = 0
        self.send_off = 0
        self.p = self.init_mp()

    def init_mp(self):
        # Hill cipher params from InitializeInstance
        p = {}
        p['rlen']   = 87;  p['clen']  = 17
        p['rcount'] = 5;   p['ccount']= 0
        p['m1']     = (0x1A5A9B, 0xE7623)
        p['inv']    = 17
        p['delta']  = 0xD8A63       # 887267
        p['magic1'] = 0x5B01        # 23297
        p['magic2'] = 0x14B         # 331
        p['rc']     = 0xB4E5F       # 740951
        p['a7']     = 0x36EB3       # 224947
        p['c1']     = 0xC7E1        # 51169
        p['c2']     = 0x1E83F9      # 1999993
        p['r1']     = 0x18D         # 397
        p['r2']     = 0x4CD         # 1229
        p['zeta']   = 0x1DA2C7      # 1942215
        p['d1']     = 0x19          # 25
        p['m127']   = 0x7F
        p['d2']     = 7
        p['r3']     = 0x9E5F        # 40543
        p['r4']     = 0xEE4B7       # 975991
        p['v153']   = 153
        p['a21']    = 21
        p['a23']    = 23
        p['a11']    = 11
        p['a31']    = 31
        p['s1']     = 0x2419        # 9241
        p['s2']     = 0x2333        # 9011
        p['x123']   = 123
        p['x198']   = 198
        p['in1']    = 5
        p['in2']    = 1
        p['in3']    = 9
        p['i8']     = 8
        p['i24']    = 24
        p['i1023']  = 1023
        p['b31']    = 31
        p['b12']    = 12
        p['b3']     = 3
        return p

print("keys used by InitializeInstance (offsets relative to coder base, 4-byte slots):")
vals=[1726171,947603,556267,17,0,887267,23297,331,740951,0,224947,51169,1999993,397,1229,1942215,-128,25,127,-256,7,40543,975991,153,-2048,21,23,2047,11,31,9241,9011,123,198]
for v in vals: print(v, gcd(v, 31) if v>0 else "-")
