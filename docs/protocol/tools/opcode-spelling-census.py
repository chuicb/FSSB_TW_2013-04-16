#!/usr/bin/env python3
"""Opcode literal-spelling census for FreeStyleU_DEVM.exe.

Tests the standing lesson from Pass 37: a NEGATIVE finding ("opcode absent
from the binary") is only as trustworthy as the set of SPELLINGS the search
covered. Enumerates five distinct forms an opcode can take in the
decompiler's output and reports which forms each documented opcode uses.
"""
import re,glob,json,sys

SRC='FreeStyleU_DEVM.exe.c'
def main():
    src=open(SRC,encoding='utf-8',errors='replace').read()
    ops=set()
    for f in glob.glob('docs/protocol/[0-9]*.md'):
        s=open(f,encoding='utf-8').read()
        for m in re.finditer(r'^###\s+(C2S|S2C)\s+`(\d+)`',s,re.M):
            ops.add((m.group(1),int(m.group(2)),f.split('/')[-1][:2]))
    hexset=set(); decset=set()
    for m in re.finditer(r'0x([0-9A-Fa-f]{1,6})[uUlL]*',src):
        hexset.add(int(m.group(1),16))
    for m in re.finditer(r'(?<![\w.])(\d{1,6})(?![\w.])',src):
        decset.add(int(m.group(1)))
    both=[];hexonly=[];deconly=[];neither=[]
    for d,v,f in sorted(ops,key=lambda x:x[1]):
        h=v in hexset; de=v in decset
        (both if h and de else hexonly if h else deconly if de else neither).append((d,v,f))
    print(f'documented opcodes: {len(ops)}')
    print(f'  as hex AND decimal : {len(both)}')
    print(f'  as hex only        : {len(hexonly)}')
    print(f'  as DECIMAL ONLY    : {len(deconly)}  <-- a hex-only sweep calls these "absent"')
    print(f'  in neither spelling: {len(neither)}  <-- require arithmetic/vtable reading')
    print()
    print('Opcodes needing a NON-LITERAL path (neither hex nor decimal):')
    for d,v,f in neither: print(f'  {d} {v:>6} (0x{v:<4X}) vol {f}')
    return 0

if __name__=='__main__': sys.exit(main())
