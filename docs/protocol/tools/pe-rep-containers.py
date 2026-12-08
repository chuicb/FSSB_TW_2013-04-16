#!/usr/bin/env python3
"""Derive the .rep header and both container element sizes from machine code.

Companion to pe-rep-element.py, which derives only the 138 B element-A body.
This tool covers the rest of the on-disk format (Vol 09 section 12):

    header        4 x uint32                       = 16 B
    container A   countA  x 138                    (+4 for the count?)
    container B   countB  x (12 + L)

Each figure is read from the writer that produces it, bounded by that writer's
own `ret`.

Why the function body must be bounded by `ret`, not by a byte window
--------------------------------------------------------------------
Disassembling with a fixed window and counting pushes produced garbage:
the window ran past the function's `ret` into the next function, and pushes
belonging to the following routine were counted. Values like `push $0xffffffff`
and four-digit sums appeared. Three separate passes in this audit lost time to a
truncated or over-long window:

    truncating  -> an arm silently reads as empty            (Pass 69, 70)
    over-running -> the next function's instructions count    (this pass)

Both directions are wrong in ways that still produce plausible integers. Stop at
the first `ret`; that is the only boundary that is a property of the function
rather than of the tool's patience.

Note on the vtable indirection: these writers all call through one virtual slot
(`call *0x4(%edx)`), so the write width is the last pushed immediate, not a
direct-call target. That is why this tool reads `push` rather than `call`.

Exit 0 = all three structural figures match the documented format.
"""
import subprocess, re, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')
BASE=0x00400000
CAP=0x400

def body(va):
    """Instructions of the function at va, up to and including its first `ret`."""
    t=subprocess.run(['objdump','-D','-b','binary','-m','i386',
                      '--adjust-vma=%d'%BASE,
                      '--start-address=%d'%va,'--stop-address=%d'%(va+CAP),
                      EXE], capture_output=True,text=True).stdout
    out=[]
    for l in t.split('\n'):
        m=re.match(r'\s*([0-9a-f]+):',l)
        if m: out.append((int(m.group(1),16),l))
        if re.search(r'\sret\b',l) and m: break
    return out

def pushes(b):
    return [int(m.group(1),16) for a,l in b
            for m in [re.search(r'push\s+\$0x([0-9a-f]+)',l)] if m]

def loops(b):
    """`cmpl $N,-k(%ebp)` followed by jge/jle within 3 instructions."""
    out=[]
    for i,(a,l) in enumerate(b):
        m=re.search(r'cmpl\s+\$0x([0-9a-f]+),-0x[0-9a-f]+\(%ebp\)',l)
        if m:
            nxt=' '.join(x[1] for x in b[i:i+3])
            if re.search(r'\b(jge|jle)\b',nxt): out.append(int(m.group(1),16))
    return out

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    problems=[]

    # ---------------- header: sub_A012D0 writes four 4-byte words then recurses
    b=body(0x00A012D0); p=pushes(b)
    print('header writer 0x00A012D0  (ends 0x%X)' % b[-1][0])
    print('  pushed widths: %s' % p)
    hdr=sum(p)
    print('  header size   : %d B   documented: 16 B   %s'
          % (hdr,'OK' if hdr==16 else '*** MISMATCH ***'))
    if hdr!=16: problems.append('header')

    # ---------------- element A: sub_A037F0, two loops
    b=body(0x00A037F0); p=pushes(b); lp=loops(b)
    print('\nelement-A writer 0x00A037F0  (ends 0x%X)' % b[-1][0])
    print('  pushed widths: %s   static sum %d' % (p,sum(p)))
    print('  loop bounds  : %s' % lp)
    if len(lp)!=2 or p[0]!=1:
        print('  *** expected two loops and a leading 1-byte write ***')
        problems.append('A-shape')
    else:
        n1,n2=lp
        w2=next(x for x in p[1:] if x==4)
        singles=sum(p[1:])-w2
        a_total=n1*p[0]+n2*w2+singles
        print('  %2d x %d + %2d x %d + %d (singles) = %d B   documented: 138 B   %s'
              % (n1,p[0],n2,w2,singles,a_total,
                 'OK' if a_total==138 else '*** MISMATCH ***'))
        if a_total!=138: problems.append('A-size')

    # ---------------- element B: sub_A03B80 = 4+4+4 then L x 1
    b=body(0x00A03B80); p=pushes(b)
    print('\nelement-B writer 0x00A03B80  (ends 0x%X)' % b[-1][0])
    print('  pushed widths: %s' % p)
    if p[:3]!=[4,4,4]:
        print('  *** expected three 4-byte writes (the fixed part) ***')
        problems.append('B-shape')
    else:
        fixed=sum(p[:3])
        print('  fixed part    : %d B  + L x %d (the payload loop)' % (fixed,p[3] if len(p)>3 else 0))
        print('  element size  : %d + L   documented: 12 + L   %s'
              % (fixed,'OK' if fixed==12 else '*** MISMATCH ***'))
        if fixed!=12: problems.append('B-size')

    if problems:
        print('\n*** unresolved: %s' % problems); return 1
    print('\nHeader 16 B, element A 138 B and element B 12+L B all reproduced from')
    print('instructions, each bounded by its own writer\'s `ret`.')
    return 0

if __name__=='__main__':
    sys.exit(main())
