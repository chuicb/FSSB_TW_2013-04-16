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
  ... add `--expect N` to assert the total writer count for requested offsets
"""
import re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', 'FreeStyleU_DEVM.exe.c')
OPTION_BASE = 0x011B67F0
ZERO = {'0', '0.0', '0.0f', '0u', 'false', 'null', 'nullptr'}

def load():
    src = open(SRC, encoding='cp936', errors='replace').read()
    starts = []; vas = {}
    for i, l in enumerate(src.split('\n')):
        m = re.match(r'//----- \(([0-9A-Fa-f]{8})\)', l)
        if m:
            starts.append(i + 1); vas[i + 1] = m.group(1).upper()
    return src, starts, vas

def fn_of(line,starts,vas):
    import bisect
    k=bisect.bisect_right(starts,line)-1
    return vas[starts[k]] if k>=0 else '?'

def assign_patterns(off):
    base = r'([A-Za-z_][A-Za-z_0-9]*)'
    integer = re.escape(str(off))
    indexed = re.escape(str(off // 4))
    cast = r'(?:[A-Za-z_][A-Za-z_0-9]*(?:\s*\*)+\s*)?'
    rhs = r'([^;\n]+)'
    return [
        r'\*\(\s*%s\)\s*\(\s*%s\s*\+\s*%s\s*\)\s*=(?![=>])\s*%s' % (cast, base, integer, rhs),
        r'\*\s*\(\s*%s\s*\+\s*%s\s*\)\s*=(?![=>])\s*%s' % (base, integer, rhs),
        r'\b%s\s*\+\s*%s\s*=(?![=>])\s*%s' % (base, integer, rhs),
        r'\b%s\s*\[\s*%s\s*\]\s*=(?![=>])\s*%s' % (base, indexed, rhs),
    ]

def clean_rhs(rhs):
    return re.sub(r'\s+', ' ', rhs).strip()

def census(src, starts, vas, offsets, expect=None):
    print('=== non-zero writes to the requested offsets ===')
    total = 0
    for off in offsets:
        hits = []
        for p in assign_patterns(off):
            for m in re.finditer(p, src):
                rhs = clean_rhs(m.group(2))
                if rhs.lower() in ZERO:
                    continue
                ln = src.count('\n', 0, m.start()) + 1
                hits.append((ln, fn_of(ln, starts, vas), m.group(1), rhs))
        print(' +%-4d : %d non-zero write(s)' % (off, len(hits)))
        for ln, fn, base, rhs in hits[:40]:
            print('     fn %-9s line %-8d %s -> %s' % (fn, ln, base, rhs[:58]))
        total += len(hits)
    if expect is not None and total != expect:
        print('*** expected %d non-zero writer(s), found %d ***' % (expect, total))
        return 1
    return 0

def main(argv):
    if not argv:
        print(__doc__)
        return 2
    expect = None
    if '--expect' in argv:
        k = argv.index('--expect')
        try:
            expect = int(argv[k + 1])
        except (IndexError, ValueError):
            print('--expect needs an integer')
            return 2
        del argv[k:k + 2]
    src, starts, vas = load()
    if argv[0] == '--slot':
        n = int(argv[1]); off = 4 * n
        print('CClientOption slot %d -> byte %d (0x%X)  global 0x%08X'
              % (n, off, off, OPTION_BASE + off))
        return census(src, starts, vas, [off], expect)
    if argv[0]=='--function':
        fn=argv[1].zfill(8)
        L=src.split('\n')
        i=next((k for k,l in enumerate(L) if l.startswith('//----- (%s)'%fn)),None)
        if i is None: print('no such function'); return 1
        j=next(k for k in range(i+1,len(L)) if L[k].startswith('//----- ('))
        print('== %s : %d lines'%(fn,j-i))
        assign_any = r'\*?\s*(?:[^=;()]*\+\s*|[^;()\s]*\s*\[\s*)\d+\s*\)?\s*=(?![=>])'
        for k in range(i,j):
            if re.search(assign_any, L[k]) and '==' not in L[k]:
                print('   %d: %s'%(k+1,L[k].strip()[:100]))
        return 0
    return census(src, starts, vas, [int(a) for a in argv], expect)

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
