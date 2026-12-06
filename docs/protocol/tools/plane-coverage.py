#!/usr/bin/env python3
"""Measure which parts of the specification can be re-derived from code.

Why this exists
---------------
By Pass 70 the P2P plane was verified against machine code (93 builders, 0
mismatches). Pass 71 asked whether the same could be done for C2S and S2C and
found it could not -- but for reasons that live in the DOCUMENTS, not in the
binary: those sections name no builder function, so there is nothing to
disassemble, and most S2C sections declare no length, so there is nothing to
check.

That is easy to forget and easy to overstate. This tool reports the coverage so a
future pass cannot quietly imply C2S lengths were verified when they were not.

What it measures
----------------
For every `### C2S|S2C|P2P \\`N\\`` section:
  * does it name a builder or dispatcher VA?  (only those can be disassembled)
  * does it declare a payload length?          (only those can be compared)

A plane with builders named AND lengths declared is verifiable. A plane with
neither is not, and this tool says so rather than reporting a vacuous zero.

Exit 0 always (this is a census, not an assertion), but it prints a warning if a
verifiable plane has zero sections -- that would mean the detector broke.
"""
import re, glob, os, sys, collections

HERE=os.path.dirname(os.path.abspath(__file__))
DOCS=os.path.join(HERE,'..')

BUILDER=re.compile(r'(?:TX Builder|RX Dispatcher|Host TX Builder|Decomposer)'
                   r'\s*\(?\s*`?(?:sub_)?\w*\s*@?\s*0x([0-9A-Fa-f]{6,8})')
# Two different questions, deliberately kept apart:
#   LEN_DECL -- does the section state a payload length AT ALL (any form)?
#   LEN_NUM  -- does it state a FIXED NUMBER that a check could compare?
# S2C 11 is `>= 16` and S2C 6386 is `Variable`; both declare a length and
# neither gives a number, so counting only LEN_NUM under-reports the coverage.
LEN_DECL=re.compile(r'Payload Length')
LEN_NUM=re.compile(r'Payload Length:?\**\s*`(\d+)`')

def main():
    files=sorted(glob.glob(os.path.join(DOCS,'0*.md')))
    if not files:
        print('no volumes found under',DOCS); return 1
    per=collections.defaultdict(lambda: {'sec':0,'builder':0,'len':0,'num':0,'lens':[]})
    for f in files:
        s=open(f,encoding='utf-8').read()
        for m in re.finditer(r'###\s+(C2S|S2C|P2P)\s+`(\d+)`(?:(?!\n###)[\s\S])*',s):
            plane=m.group(1); op=m.group(2); seg=m.group(0)
            d=per[plane]; d['sec']+=1
            if BUILDER.search(seg): d['builder']+=1
            if LEN_DECL.search(seg): d['len']+=1; d['lens'].append(op)
            if LEN_NUM.search(seg): d['num']+=1

    print('%-6s %8s %10s %12s %10s  %s'
          % ('plane','sections','w/builder','declares','fixed num','re-derivable'))
    order=['C2S','S2C','P2P']
    total=0
    for p in order:
        if p not in per: continue
        d=per[p]; total+=d['sec']
        able = d['builder']>0 and d['num']>0
        print('%-6s %8d %10d %12d %10d  %s'
              % (p,d['sec'],d['builder'],d['len'],d['num'],
                 'YES' if able else 'no'))
    print('%-6s %8d' % ('total',total))

    print()
    for p in order:
        if p not in per: continue
        d=per[p]
        if d['builder']==0:
            print('%s: no section names a builder or dispatcher, so no length in this'
                  % p)
            print('   plane can be re-derived from code. %d/%d declare a length.'
                  % (d['len'],d['sec']))
        elif d['len']<d['sec']:
            print('%s: %d/%d sections declare a length; the other %d cannot be'
                  % (p,d['len'],d['sec'],d['sec']-d['len']))
            print('   compared even though a builder exists.')

    # guard: if a plane that SHOULD be verifiable reports none, the detector broke
    if per.get('P2P',{}).get('builder',0)==0:
        print('\n*** P2P reported zero builders -- the detector is broken, not the docs ***')
        return 1
    print('\nOnly the P2P plane is both builder-addressed and length-bearing.')
    return 0

if __name__=='__main__':
    sys.exit(main())
