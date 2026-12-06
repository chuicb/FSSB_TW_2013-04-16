#!/usr/bin/env python3
"""Confirm, from machine code, that `!= 0` is the ONLY comparison form for the gates.

Why this exists
---------------
Section 36.4 left one caveat explicitly unresolved: the gate VALUES were verified
in machine code, but the ARM MAPPING still rested on a listing-level claim --
that every gate test is written `dword_11B696C != 0` / `dword_11B6A68 != 0`, so
the live arm follows from the constructor value alone. If some site compared the
gate to something else (e.g. `== 1`), the arm rule would need per-site reasoning.

This tool answers that from the binary. It finds every occurrence of the two
gates' absolute addresses as a 32-bit immediate in .text, disassembles the
surrounding instructions, and reports the compare immediate and the conditional
jump that follows.

Method notes that cost time before:
  * .text has SizeOfRawData == VirtualSize and RVA 0x1000 == RawOffset 0x1000, so
    file_offset + ImageBase is the VA. For a section where they differ this would
    be wrong; the mapping is derived, not assumed.
  * The 32-bit immediate is little-endian, so search for struct.pack('<I', va).
    Searching the text form finds nothing -- objdump prints `0x11b696c`.
  * `import`-style references show up as `mov` rather than `cmpl`; count them
    separately so they do not look like malformed comparisons.

Exit 0 = every site compares the gate against 0, and the only jump sense used is
`je` (i.e. `if (gate != 0)` compiled as `cmp $0, gate; je else`).
"""
import struct, subprocess, re, collections, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')
BASE=0x00400000
TEXT=(0x1000,0x00C6C000,0x1000)     # (RVA, raw size, raw offset) of .text

GATES={'dword_11B696C':0x011B696C, 'dword_11B6A68':0x011B6A68}

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    d=open(EXE,'rb').read()
    rva,rawsz,rawoff=TEXT
    lo,hi=rawoff,rawoff+rawsz
    o2v=lambda o: o-rawoff+rva+BASE

    total=collections.Counter(); forms=collections.Counter(); odd=[]
    for name,va in GATES.items():
        pat=struct.pack('<I',va)
        hits=[]; i=d.find(pat,lo)
        while i!=-1 and i<hi:
            hits.append(i); i=d.find(pat,i+1)
        print('%-14s imm32 occurrences in .text: %d' % (name,len(hits)))
        for h in hits:
            a=o2v(max(lo,h-20)); b=o2v(min(hi,h+24))
            t=subprocess.run(['objdump','-D','-b','binary','-m','i386',
                              '--adjust-vma=%d'%BASE,
                              '--start-address=%d'%a,'--stop-address=%d'%b,EXE],
                             capture_output=True,text=True).stdout
            lines=t.split('\n')
            for idx,line in enumerate(lines):
                if '0x%x'%va not in line: continue
                m=re.search(r'cmpl\s+\$0x([0-9a-f]+),',line)
                if not m:
                    im=re.search(r'\bmov\b',line)
                    if im: total[(name,'mov (address load)')]+=1
                    continue
                imm=m.group(1)
                nxt=''
                for l2 in lines[idx:idx+4]:
                    mm=re.search(r'\s(j\w+)\s',l2)
                    if mm: nxt=mm.group(1); break
                total[(name,'cmp')]+=1
                forms[(name,imm,nxt)]+=1
                if imm!='0':
                    odd.append((name,hex(h),imm,line.strip()[:70]))

    print('\nreferences classified:')
    for k,v in sorted(total.items()): print('  %-14s %-20s %d'%(k[0],k[1],v))

    print('\ncompare immediate / following jump:')
    for (name,imm,nxt),v in sorted(forms.items()):
        print('  %-14s imm=$0x%-4s next=%-8s x%d'%(name,imm,nxt,v))

    zero=sum(v for (n,i,j),v in forms.items() if i=='0')
    nonzero=[(n,i,j,v) for (n,i,j),v in forms.items() if i!='0']
    print('\ncompared against 0 : %d' % zero)
    print('compared against not-0: %d' % (sum(x[3] for x in nonzero)))

    if nonzero:
        print('\n*** comparisons to values other than 0 exist:')
        for n,i,j,v in nonzero: print('   %s imm=0x%s next=%s x%d'%(n,i,j,v))
        for o in odd[:10]: print('   at',o)
        return 1
    if zero==0:
        print('\n*** ZERO comparisons found -- scan is broken, not the code ***')
        return 1

    senses=sorted({j for (n,i,j) in forms})
    print('\njump senses observed: %s' % senses)
    if senses!=['je']:
        print('*** expected only `je` (the compiled form of `if (gate != 0)`); got %s'
              % senses)
        return 1
    print('\nEvery site compares the gate against 0 and branches `je`, which is')
    print('`if (gate != 0) <if-body> else <else-body>` compiled. The arm rule needs')
    print('nothing but the constructor value: 11B696C==1 -> if body,')
    print('11B6A68==0 -> else body.')
    return 0

if __name__=='__main__':
    sys.exit(main())
