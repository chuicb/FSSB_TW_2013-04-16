#!/usr/bin/env python3
"""Census the WRITERS of a struct field, not the readers.

Four separate tooling errors in Passes 42-48 had one root cause: assuming
where a value must be written instead of enumerating the writes.

  - +632 unit bug           : searched byte 632 for a global indexed by slot*4
  - *(? + 67) sweep         : 23 unrelated objects share byte 268
  - +536 object scoping      : 64 hits, nearly all button handles
  - consumer/setter split    : literals exist in setup fns, not consumers

The rule this tool enforces: to verify a field, find its writers. Never
infer absence from a failed search of the readers.

Usage:
  field-writer-census.py 536 540 544            # byte offsets on any object
  field-writer-census.py --slot 158             # CClientOption slot -> byte
  field-writer-census.py --function 00AEE230    # what one fn writes
"""
import re,sys

SRC='FreeStyleU_DEVM.exe.c'
OPTION_BASE=0x011B67F0

def load():
    src=open(SRC,encoding='utf-8',errors='replace').read()
    starts=[];vas={}
    for i,l in enumerate(src.split('\n')):
        m=re.match(r'//----- \(([0-9A-F]{8})\)',l)
        if m: starts.append(i+1); vas[i+1]=m.group(1)
    return src,starts,vas

def fn_of(line,starts,vas):
    import bisect
    k=bisect.bisect_right(starts,line)-1
    return vas[starts[k]] if k>=0 else '?'

def census(src,starts,vas,offsets):
    print('=== non-zero writes to the requested offsets ===')
    total=0
    for off in offsets:
        pats=[r'\*\(_DWORD \*\)\(\s*([A-Za-z_][A-Za-z_0-9]*)\s*\+ %d\)\s*=\s*([^;]+);'%off,
              r'\b([A-Za-z_][A-Za-z_0-9]*)\s*\+\s*%d\s*=\s*([^;]+);'%off,
              r'\b([A-Za-z_][A-Za-z_0-9]*)\[%d\]\s*=\s*([^;]+);'%(off//4)]
        hits=[]
        for p in pats:
            for m in re.finditer(p,src):
                rhs=m.group(2).strip()
                if rhs in ('0','0.0'): continue
                ln=src.count('\n',0,m.start())+1
                hits.append((ln,fn_of(ln,starts,vas),m.group(1),rhs))
        print(' +%-4d : %d non-zero write(s)'%(off,len(hits)))
        for ln,fn,base,rhs in hits[:40]:
            print('     fn %-9s line %-8d %s -> %s'%(fn,ln,base,rhs[:58]))
        total+=len(hits)
    return total

def main(argv):
    if not argv: print(__doc__); return 2
    src,starts,vas=load()
    if argv[0]=='--slot':
        n=int(argv[1]); off=4*n
        print('CClientOption slot %d -> byte %d (0x%X)  global 0x%08X'%(n,off,off,OPTION_BASE+off))
        return census(src,starts,vas,[off])
    if argv[0]=='--function':
        fn=argv[1].zfill(8)
        L=src.split('\n')
        i=next((k for k,l in enumerate(L) if l.startswith('//----- (%s)'%fn)),None)
        if i is None: print('no such function'); return 1
        j=next(k for k in range(i+1,len(L)) if L[k].startswith('//----- ('))
        print('== %s : %d lines'%(fn,j-i))
        for k in range(i,j):
            if re.search(r'\*\(_DWORD \*\)\([A-Za-z_0-9]+ \+ \d+\)\s*=',L[k]):
                print('   %d: %s'%(k+1,L[k].strip()[:100]))
        return 0
    return census(src,starts,vas,[int(a) for a in argv])

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
