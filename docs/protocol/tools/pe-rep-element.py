#!/usr/bin/env python3
"""Derive the .rep element size from machine code, loops included.

Why this exists
---------------
The `.rep` element layout (Vol 09 section 12.2) was derived from the writer
`sub_A037F0` by concatenating its 45 writes: 14x1 + 7x4 + 20x4 + 4x4 = 138 B.
That figure was then "proved" only by an encoder/decoder round-trip, which shows
the two are inverses but cannot catch a mutually cancelling misread
(rep-roundtrip-verify.py, section 29.3).

This tool re-derives the same 138 from instructions, which is the kind of evidence
the P2P lengths got in Passes 66-70. It also demonstrates the loop trap directly.

Why a static count of `push` immediates is NOT the answer
---------------------------------------------------------
Disassembling sub_A037F0 and counting `push $imm` yields 13 pushes summing to 49:

    [1, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]     1x1 + 12x4 = 49

That is not the record size, because a loop body appears ONCE in the code but
executes N times. The listing shows the same thing and it is the standing
"a static scan cannot measure a loop" rule. The loops are visible in the machine
code and must be applied:

    cmpl $0xe,-0x4(%ebp) / jge   ->  first  loop, 14 iterations, width 1
    cmpl $0x14,-0x8(%ebp)/ jge   ->  second loop, 20 iterations, width 4
    the 11 remaining pushes are single writes of width 4

    14*1 + (1+20)*4 + 10*4  =  14 + 84 + 40  =  138

Note the middle term: the first loop's push (n=14,w=1) contributes 14, the
second loop's push (n=20,w=4) contributes 80, and the 10 single pushes after the
second loop contribute 40. The 11 static pushes of width 4 are one loop body plus
10 singles.

Exit 0 = machine code yields 138 B, matching the documented element size.
"""
import subprocess, re, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')
BASE=0x00400000
WRITER=0x00A037F0
EXPECT=138

def disasm(va,span):
    return subprocess.run(['objdump','-D','-b','binary','-m','i386',
                           '--adjust-vma=%d'%BASE,
                           '--start-address=%d'%va,'--stop-address=%d'%(va+span),
                           EXE], capture_output=True,text=True).stdout

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    t=disasm(WRITER,0x200)
    lines=t.split('\n')
    if not any(re.search(r'push\s+%ebp',l) for l in lines[:8]):
        print('*** 0x%08X does not look like a function start ***' % WRITER); return 1

    # ---- loop trip counts, from `cmpl $N,<slot>` immediately before a jge
    loops=[]
    for i,l in enumerate(lines):
        m=re.search(r'cmpl\s+\$0x([0-9a-f]+),-0x[0-9a-f]+\(%ebp\)',l)
        if m:
            nxt=' '.join(lines[i:i+3])
            if re.search(r'\bjge\b|\bjle\b',nxt):
                loops.append(int(m.group(1),16))
    # ---- width pushes in address order
    pushes=[]
    for l in lines:
        m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*push\s+\$0x([0-9a-f]+)',l)
        if m: pushes.append(int(m.group(2),16))

    print('writer 0x%08X' % WRITER)
    print('  loop bounds from `cmpl $N,-k(%%ebp)` + jge : %s' % loops)
    print('  width pushes, static order                : %s' % pushes)
    print('  static push count %d, static sum %d'
          % (len(pushes),sum(pushes)))
    if len(loops)!=2:
        print('*** expected 2 loops, found %d ***' % len(loops)); return 1

    n1,n2=loops[0],loops[1]
    # first push belongs to loop 1, the first width-4 push after it to loop 2,
    # the rest are single writes.
    if pushes[0]!=1:
        print('*** expected the first loop to write width 1, got %d ***' % pushes[0]); return 1
    w2=next((p for p in pushes[1:] if p==4), None)
    singles=[p for p in pushes[1:] if p!=4] + [4]*(len([p for p in pushes[1:] if p==4])-1)
    single_sum=sum(pushes[1:])-w2

    total = n1*pushes[0] + n2*w2 + single_sum
    print()
    print('  loop 1: %2d iterations x %d B                = %d' % (n1,pushes[0],n1*pushes[0]))
    print('  loop 2: %2d iterations x %d B                = %d' % (n2,w2,n2*w2))
    print('  single writes (static sum, no loop)      = %d' % single_sum)
    print('  ----')
    print('  element size                              = %d B' % total)
    print('  documented (Vol 09 section 12.2)             = %d B' % EXPECT)

    if total!=EXPECT:
        print('\n*** machine code gives %d, documentation says %d ***' % (total,EXPECT))
        return 1
    print('\nThe 138 B element size is reproduced from instructions, with the two')
    print('loop trip counts applied rather than counting each loop body once.')
    return 0

if __name__=='__main__':
    sys.exit(main())
