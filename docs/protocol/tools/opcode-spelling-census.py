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
    # ---------------------------------------------------------------- assertions
    # Until Pass 81 this tool ended with an unconditional `return 0`: it counted
    # everything and asserted nothing, so it could not fail and therefore could not
    # detect a broken parse. A census still has invariants worth enforcing.
    problems = []
    if len(ops) != len(both) + len(hexonly) + len(deconly) + len(neither):
        problems.append('bucket total %d != %d documented opcodes'
                        % (len(both) + len(hexonly) + len(deconly) + len(neither), len(ops)))
    if not ops:
        problems.append('zero documented opcodes parsed -- the scan is broken')
    # every opcode must appear in AT LEAST one spelling; the residual set is the
    # known non-literal group and is expected to stay small and explicit
    if len(neither) > 10:
        problems.append('%d opcodes in neither spelling -- expected a handful, '
                        'the literal scan is probably broken' % len(neither))
    if problems:
        print()
        for p in problems:
            print('*** ' + p)
        return 1
    print()
    print('Opcodes needing a NON-LITERAL path (neither hex nor decimal):')
    for d,v,f in neither: print(f'  {d} {v:>6} (0x{v:<4X}) vol {f}')
    print()
    # Sixth spelling: arithmetic dispatch base.  A switch on X after
    # `X -= BASE;` encodes opcode BASE + case_value; the case labels are
    # 0,1,2,... and never contain the opcode itself.
    bases=sorted({int(m.group(2)) for m in
        re.finditer(r'(\w+)\s*-\=\s*(\d+)\s*;\s*\n\s*switch\s*\(\s*\1\s*\)',src)})
    print(f'Arithmetic dispatch bases (`X -= BASE; switch (X)`): {len(bases)}')
    print('  ',bases)
    print('  NOTE: opcode = BASE + case label. The label alone is NOT the opcode.')
    return 0

if __name__=='__main__': sys.exit(main())
