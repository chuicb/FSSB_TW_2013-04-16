#!/usr/bin/env python3
"""Cross-check the court constants in the spec against the shipped Lua.

system_const.lua is CP949-encoded and ships with the client, so it is an
independent witness for the C++ constants. This checks three things:
  1. every constant the spec quotes matches the Lua byte for byte in value
  2. every STATE_* the Lua defines is present in Vol 02 with the same value
  3. the float16 round-trip of every quoted constant, using [1s|4e|11m]

Pitfalls encoded (see AUDIT-inventory.md §19):
 - the Lua is CP949, not UTF-8; decode it or every Korean comment is mojibake
 - there are TWO namespaces sharing the STATE_ prefix: uppercase
   (character/animation state, on the wire) and camelCase (AI behaviour
   state, Lua-only). They overlap in value; do not merge them.
 - the float16 mantissa is ELEVEN bits, not ten. Using the binary16 layout
   ((u>>13)&0x3FF) makes 12.0 decode as 10.0 and -9.8 as -8.898438.
 - INPUT_SIGNAL = 41 sits inside the STATE_ block and is not a state.
"""
import re,struct,sys

LUA='work_dreamAI/Script/system_const.lua'
VOL08='docs/protocol/08-observer-and-p2p-udp-protocol.md'
VOL02='docs/protocol/02-anticheat-options-and-core-structs.md'

def enc16(f):
    """Encode a float to [1s|4e(bias 7)|11m]. Below 0.0078125 flushes to signed zero."""
    if f==0: return 0
    u=struct.unpack('<I',struct.pack('<f',f))[0]
    s=(u>>31)&1; e=((u>>23)&0xFF)-127
    m=(u>>12)&0x7FF                 # 11 bits - NOT 0x3FF
    e16=e+7
    if e16<=0: return s<<15
    return (s<<15)|((e16&0xF)<<11)|(m&0x7FF)

def dec16(h):
    s=-1 if h>>15 else 1; e=(h>>11)&0xF; m=h&0x7FF
    if e==0: return 0.0
    return s*(1.0+m/2048.0)*(2.0**(e-7))

def main():
    try:
        lua=open(LUA,encoding='cp949').read()
    except LookupError:
        lua=open(LUA,encoding='latin-1').read()
    v8=open(VOL08,encoding='utf-8').read()
    v2=open(VOL02,encoding='utf-8').read()
    rc=0

    # 1. spec's quoted lua block vs the real file
    m=re.search(r'```lua\n(.*?)```',v8,re.S)
    def pairs(t):
        return {a:b for a,b in re.findall(r'^\s*([A-Za-z_][A-Za-z_0-9]*)\s*=\s*(-?\d+(?:\.\d*)?)',t,re.M)}
    quoted, real = pairs(m.group(1)), pairs(lua)
    ok=bad=miss=0; probs=[]
    for k,v in quoted.items():
        if k not in real: miss+=1; probs.append((k,v,'absent')); continue
        if abs(float(v)-float(real[k]))<1e-9: ok+=1
        else: bad+=1; probs.append((k,v,real[k]))
    print('1. quoted constants vs %s'%LUA)
    print('   match %d   MISMATCH %d   absent %d'%(ok,bad,miss))
    for p in probs: print('     ',p)
    if bad or miss: rc=1

    # 2. STATE_* coverage in Vol 02 (uppercase namespace only)
    # trailing '-- comment' is allowed: the doc annotates STATE_MAX and INPUT_SIGNAL
    pat=r'^STATE_([A-Z0-9_]+) = (\d+)(?:\s|--|$)'
    lu={a:int(b) for a,b in re.findall(pat,lua,re.M)}
    dl={a:int(b) for a,b in re.findall(pat,v2,re.M)}
    missing=sorted(set(lu)-set(dl)); extra=sorted(set(dl)-set(lu))
    mism=[(k,lu[k],dl[k]) for k in lu if k in dl and lu[k]!=dl[k]]
    print('2. uppercase STATE_* coverage in Vol 02: lua %d / doc %d'%(len(lu),len(dl)))
    print('   missing %s   extra %s   value-mismatch %s'%(missing or 'none',extra or 'none',mism or 'none'))
    if missing or extra or mism: rc=1
    camel=re.findall(r'^STATE_([A-Z][a-z][A-Za-z]*) = (\d+)$',lua,re.M)
    print('   camelCase namespace (Lua-only, must NOT be merged): %d entries'%len(camel))

    # 3. float16 round-trip of the quoted constants
    print('3. float16 round-trip ([1s|4e|11m])')
    for k in ('X_Rim','X_ForeBound','X_BackBound','Z_LeftBound','Z_RightBound','Z_MiddleBorder',
              'Y_ShootBall','DIST_3Point','DIST_LayUp','DIST_Block','Y_DivingMax','GZMinX','MZMinX','TZMinX'):
        if k not in real: continue
        v=float(real[k]); h=enc16(v); d=dec16(h)
        tag='exact' if abs(d-v)<1e-9 else 'err %.6f'%abs(d-v)
        print('   %-16s %-9g %#06x -> %-12.6f %s'%(k,v,h,d,tag))
    g=enc16(-9.8)
    print('   gravity -9.8 -> %#06x = %.6f  (must be 0xd1cc / -9.796875)'%(g,dec16(g)))
    if g!=0xD1CC: print('   *** float16 encoder disagrees with Vol 01 §4.1 ***'); rc=1
    return rc

if __name__=='__main__': sys.exit(main())
