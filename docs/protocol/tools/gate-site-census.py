#!/usr/bin/env python3
"""Per-function enumeration of the gate comparison sites (binary vs listing).

For every absolute reference to the two gate globals that capstone decodes in
.text, classifies the instruction (cmp/test vs other) and attributes it to the
listing function that contains the VA. Prints a per-function table for both
gates. Used to reconcile the listing's `121` recovered `!= 0` tests against the
binary's `125` cmp+je sites for `dword_11B6A68`.

Exit code: `0` only if the four measured constants still hold — `125` cmp/test
and `0` non-comparison references for `0x011B6A68` across `117` functions, and
`13` cmp/test and `2` non-comparison (loader `mov`) references for
`0x011B696C` across `12` functions. Until Pass 124 the tool printed these and
always exited `0`, which is why the register barred it from the mutation suite;
a report that cannot be wrong is not a check.
"""
import re, sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

EXE = 'FreeStyleU_DEVM.exe'
LIST = 'FreeStyleU_DEVM.exe.c'
BASE = 0x00400000
RAWOFF = 0x1000
TSIZE = 0x00C6C000
GATES = {0x011B6A68: 'gate2 opt_idx_158', 0x011B696C: 'gate1 m_Udpsizepacking'}
# measured Pass 124 (unchanged since the Pass 111 linear decode):
#   gate  -> (cmp/test, non-compare refs, functions containing a reference)
EXPECT = {0x011B6A68: (125, 0, 117), 0x011B696C: (13, 2, 12)}
HEX = {g: ('0x%x' % g) for g in GATES}

def main():
    d = open(EXE, 'rb').read()
    code = d[RAWOFF:RAWOFF + TSIZE]
    lines = open(LIST, encoding='utf-8', errors='replace').read().splitlines()
    MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)')
    marks = sorted(int(m.group(1), 16)
                   for l in lines if (m := MARK.match(l)))

    def find_fn(va):
        lo, hi = 0, len(marks) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if va < marks[mid]:
                hi = mid - 1
            else:
                if mid + 1 >= len(marks) or va < marks[mid + 1]:
                    return marks[mid]
                lo = mid + 1
        return marks[-1]

    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.skipdata = True
    per_fn = {g: {} for g in GATES}
    # .text byte i = file 0x1000+i = VA 0x401000+i  =>  i = VA - 0x401000
    for k, fva in enumerate(marks):
        s = fva - 0x401000
        e = (marks[k + 1] - 0x401000) if k + 1 < len(marks) else TSIZE
        e = min(e, TSIZE)
        if s < 0 or s >= e:
            continue
        for ins in md.disasm(code[s:e], fva):
            if ins.id == 0:
                continue
            ops = ins.op_str.lower()
            for g, name in GATES.items():
                if HEX[g] in ops:
                    kind = 'cmp' if ins.mnemonic in ('cmp', 'test') else ins.mnemonic
                    per_fn[g].setdefault(fva, []).append(
                        (ins.address, kind, ins.mnemonic, ins.op_str))
    bad = []
    for g, name in GATES.items():
        cmps = sum(1 for rows in per_fn[g].values()
                   for r in rows if r[1] == 'cmp')
        others = sum(1 for rows in per_fn[g].values()
                     for r in rows if r[1] != 'cmp')
        nfn = len(per_fn[g])
        want = EXPECT[g]
        tag = 'OK  ' if (cmps, others, nfn) == want else 'FAIL'
        if tag == 'FAIL':
            bad.append('%s: measured %d/%d/%d, pinned %d/%d/%d'
                       % (name, cmps, others, nfn, want[0], want[1], want[2]))
        print('=== %s (0x%08X): %d cmp/test, %d other, across %d functions === %s'
              % (name, g, cmps, others, nfn, tag))
        for f, rows in sorted(per_fn[g].items()):
            n = sum(1 for r in rows if r[1] == 'cmp')
            other = ', '.join('0x%08X %s' % (a, mn)
                              for a, k, mn, _ in rows if k != 'cmp')
            print('  fn 0x%08X  cmp=%d  %s' % (f, n, other or ''))
    if bad:
        print('%d FAILURE(S)' % len(bad))
        for b in bad:
            print('  -', b)
        return 1
    print('gate-site-census: both gate constants re-derived at the pinned values')
    return 0

if __name__ == '__main__':
    sys.exit(main())
