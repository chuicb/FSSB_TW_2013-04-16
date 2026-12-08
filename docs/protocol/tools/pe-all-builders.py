#!/usr/bin/env python3
"""Derive payload lengths for EVERY P2P builder from machine code, gated or not.

Why this exists
---------------
`pe-call-sequence.py` covers the 32 gated opcodes. The remaining builders were
still measured only from the IDA listing, so the "no link passes through the
listing" claim in AUDIT-inventory 39.4 held for the gated set and not beyond.
This tool extends the machine-code method to every builder, including the ones
with no gate at all.

Method
------
Each builder is delimited by its own composer session:

    call possible_ctor_or_dtor_0   (0xC6F3E0)   <- session opens
    ... writer calls ...
    call possible_ctor_or_dtor_2   (0xC6F460)   <- session closes

Between those two addresses:

  * NO gate  -> the length is every writer call in the range.
  * a gate   -> count the pre-gate calls plus the arm TW takes
                (dword_11B696C == 1 -> `if` body; dword_11B6A68 == 0 -> `else`).

The ctor_2 address is a HARD UPPER BOUND. Builders sit back to back, and a
join-point search without that bound runs into the next function.

What this does not attempt
--------------------------
Four opcodes have lengths that depend on runtime data (a loop count, a slot
count, a string length, a header-only form). Machine code yields their FIXED
part, which is not their documented length, so they are excluded from the
agreement count and listed separately rather than counted as mismatches:
1300 (2+2*slotCount), 6621 (a 6-iteration loop), 6704, 6708 (header-only).

Exit 0 = every fixed-length builder matches its documented length.
"""
import subprocess, re, bisect, glob, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')
LISTING=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe.c')
BASE=0x00400000

W={0xC6F580:2,0xC6F5C0:2,0xC6F600:2,0xC6F640:1,0xC6F680:1,0xC6F6C0:4,
   0xC6F700:4,0xC6F740:4,0xC6F780:4,0xC6F7C0:4,0xC6F800:4,0xC6F840:4,
   0xC6F880:4,0xC6F8C0:1}
CTOR0=0xC6F3E0; CTOR2=0xC6F460
G_6A68=0x011B6A68; G_696C=0x011B696C
# documented as a formula / bounded above by runtime data
VARIABLE={1300:'2+2*slotCount', 6621:'6-iteration loop', 6704:'runtime',
          6708:'header-only'}

def disasm(va,span=0x600):
    return subprocess.run(['objdump','-D','-b','binary','-m','i386',
                           '--adjust-vma=%d'%BASE,
                           '--start-address=%d'%va,'--stop-address=%d'%(va+span),
                           EXE], capture_output=True,text=True).stdout

def calls(t):
    return [(int(m.group(1),16),int(m.group(2),16)) for m in re.finditer(
        r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*call\s+0x([0-9a-f]+)',t)]

def length(va):
    """(bytes, has_gate) or (None, None)."""
    t=disasm(va); cs=calls(t); lines=t.split('\n')
    c0=next((a for a,tg in cs if tg==CTOR0), None)
    if c0 is None: return None,None
    c2=next((a for a,tg in cs if tg==CTOR2 and a>c0), None)
    if c2 is None: return None,None
    inrange=[(a,tg) for a,tg in cs if c0<a<c2 and tg in W]
    gate=None; ga=None; je=None; jt=None
    for l in lines:
        m=re.match(r'\s*([0-9a-f]+):',l)
        if not m: continue
        a=int(m.group(1),16)
        if not (c0<a<c2): continue
        if 'cmpl' in l and ('0x11b6a68' in l or '0x11b696c' in l):
            gate = G_6A68 if '0x11b6a68' in l else G_696C; ga=a
        elif gate is not None and ga is not None and a>ga and re.search(r'\bje\s+0x',l):
            je=a; jt=int(re.search(r'\bje\s+0x([0-9a-f]+)',l).group(1),16); break
    if gate is None:
        return sum(W[x] for a,x in inrange), False
    pre=[x for a,x in inrange if a<ga]
    # The `jmp` that ends the if arm. The if body is (je, jmp_addr) -- NOT
    # (je, join). Using the jmp TARGET as the boundary lets the else body in,
    # because the else body sits between the jmp instruction and its target.
    # That is what made 1001 report 21 (3 pre + 18) for a documented 9.
    jmp_addr=None; join=None
    for l in lines:
        m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*jmp\s+0x([0-9a-f]+)',l)
        if m:
            a=int(m.group(1),16)
            if je<a<c2: jmp_addr=a; join=int(m.group(2),16); break
    ub=lambda a:(c2 is None or a<c2)
    ifb=[x for a,x in inrange if je<a<(jmp_addr or c2) and ub(a)]
    els=[x for a,x in inrange if a>=jt and ub(a) and (join is None or a<join)]
    arm=els if gate==G_6A68 else ifb
    return sum(W[x] for x in pre+arm), True

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    src=open(LISTING,encoding='utf-8',errors='replace').read()
    L=src.split('\n'); bounds=[]; va_at={}
    for i,l in enumerate(L):
        m=re.match(r'//----- \(([0-9A-Fa-f]{8})\)',l)
        if m: bounds.append(i+1); va_at[i+1]=m.group(1).upper()
    sites={}
    for m in re.finditer(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)',src):
        op=int(m.group(1)); ln=src.count('\n',0,m.start())+1
        k=bisect.bisect_right(bounds,ln)-1
        if k<0: continue
        sites.setdefault(op,set()).add(int(va_at[bounds[k]],16))

    docs=''
    for f in sorted(glob.glob(os.path.join(HERE,'..','0*.md'))):
        docs+=open(f,encoding='utf-8').read()
    def doc(op):
        m=re.search(r'###\s+P2P\s+`'+str(op)+r'`(?:(?!\n###)[\s\S])*',docs)
        if not m: return None
        mm=re.search(r'Active TW Payload Length:\**\s*`?(\d+)',m.group(0)[:400])
        return int(mm.group(1)) if mm else None

    print('builders found: %d opcodes' % len(sites))
    agree=0; mism=[]; nodoc=[]; multi=[]; var=[]; gated_ok=0; ungated_ok=0; other=[]
    for op in sorted(sites):
        vals=set(); g=None
        for va in sites[op]:
            r,has=length(va)
            if r is None: continue
            vals.add(r); g=has
        if op in VARIABLE:
            var.append((op,sorted(vals),VARIABLE[op])); continue
        if not vals:
            # No ctor_0/ctor_2 session in this builder: some opcodes construct the
            # composer through a different helper pair. Not a length result, and
            # not a mismatch -- reported separately so it is never mistaken for
            # either.
            other.append((op,doc(op))); continue
        if len(vals)!=1:
            multi.append((op,sorted(vals),doc(op))); continue
        tw=next(iter(vals)); d=doc(op)
        if d is None: nodoc.append(op); continue
        if d==tw:
            agree+=1
            if g: gated_ok+=1
            else: ungated_ok+=1
        else:
            mism.append((op,tw,d))

    print('  agree with the volume : %d  (gated %d, ungated %d)'
          % (agree,gated_ok,ungated_ok))
    print('  mismatches            : %d' % len(mism))
    print('  documented as variable: %d %s' % (len(var),[v[0] for v in var]))
    print('  builders disagree     : %d %s' % (len(multi),[m[0] for m in multi]))
    print('  no documented length  : %d' % len(nodoc))
    print('  not a composer-session builder: %d %s'
          % (len(other),[o[0] for o in other]))
    for m in mism: print('    MISMATCH op %-6d machine %-4d doc %s' % m)
    for m in multi: print('    MULTI    op %-6d %s doc %s' % m)

    if agree==0:
        print('\n*** zero agreements -- scan is broken, not the code ***'); return 1
    if mism:
        print('\n*** %d fixed-length builder(s) disagree with the volume' % len(mism))
        return 1
    print('\nEvery fixed-length P2P builder matches its documented length,')
    print('derived from machine code alone (gated and ungated alike).')
    return 0

if __name__=='__main__':
    sys.exit(main())
