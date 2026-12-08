#!/usr/bin/env python3
"""Register-indirect scan for slot-158-sized displacements into the singleton.

singleton-store-scan.py censuses ABSOLUTE (`mov [imm32], ...`) stores only.
This scan decodes `.text` and lists every instruction whose memory operand has
displacement 0x278 (632 = slot 158 x 4), and separately 0x17C/0x180/0x1C0
(slots 95/96/112) for cross-check, printed as func -> mnemonic operands.

A `mov [reg+0x278], reg` whose `reg` holds the singleton base would be an
ABSOLUTE-EQUIVALENT store invisible to the absolute scan. Whether `reg` holds
the singleton base is decided by inspection of each candidate, not by this
tool; the tool only surfaces the candidates.

Exit code: `0` only if each displacement still yields the count measured in
Pass 124 (`58` / `48` / `53` / `32`). The tool's *finding* remains an
inspection task — it cannot decide whether a register holds the singleton — but
its *census* is a number, and a number can be pinned. Sitting outside the
mutation suite (as the register recorded through Pass 123) meant a scanner that
silently stopped decoding would have gone unnoticed.
"""
import re, sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from capstone.x86 import X86_OP_MEM

EXE = 'FreeStyleU_DEVM.exe'
LIST = 'FreeStyleU_DEVM.exe.c'
BASE = 0x00400000
RAWOFF = 0x1000
TSIZE = 0x00C6C000
DISPS = {0x278: 'slot 158', 0x17C: 'slot 95', 0x180: 'slot 96', 0x1C0: 'slot 112'}
# measured Pass 124; every one of these four displacements has a writer at every
# reported site (refs == stores for all four), so the count is the signal.
EXPECT = {0x17C: 58, 0x180: 48, 0x1C0: 53, 0x278: 32}

# Mnemonics whose first (Intel operand order) memory operand is WRITTEN.
# capstone does not flag implicit operand writability, so a handwhitelist is
# required; `cmp`/`test`/`fld`/`fsub`/`fild`/`idiv` all read memory only.
WRITERS = {
    'mov', 'movabs', 'or', 'and', 'xor', 'add', 'sub', 'sbb', 'adc',
    'inc', 'dec', 'neg', 'not', 'shl', 'shr', 'sar', 'rol', 'ror',
    'xchg', 'xadd', 'cmpxchg', 'fst', 'fstp', 'fist', 'fistp',
}

def main():
    d = open(EXE, 'rb').read()
    code = d[RAWOFF:RAWOFF + TSIZE]
    lines = open(LIST, encoding='utf-8', errors='replace').read().splitlines()
    MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)')
    marks = sorted(int(m.group(1), 16)
                   for l in lines if (m := MARK.match(l)))
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.skipdata = True
    md.detail = True
    hits = {d_: [] for d_ in DISPS}
    for k, fva in enumerate(marks):
        s = fva - BASE - RAWOFF
        e = (marks[k + 1] - BASE - RAWOFF) if k + 1 < len(marks) else TSIZE
        e = min(e, TSIZE)
        if s < 0 or s >= e:
            continue
        for ins in md.disasm(code[s:e], fva):
            if ins.id == 0:            # CS_ERR_SKIPDATA pseudo-instruction
                continue
            if ins.mnemonic not in WRITERS:
                continue
            ops = ins.operands
            if not ops or ops[0].type != X86_OP_MEM:
                continue                 # memory operand is not the destination
            if ops[0].mem.disp in DISPS:
                hits[ops[0].mem.disp].append(
                    (ins.address, fva, ins.mnemonic, ins.op_str, True))
    bad = []
    for disp in sorted(hits):
        rows = hits[disp]
        stores = [r for r in rows if r[4]]
        want = EXPECT[disp]
        tag = 'OK  ' if len(rows) == want else 'FAIL'
        if tag == 'FAIL':
            bad.append('disp 0x%X: %d refs, pinned %d' % (disp, len(rows), want))
        print('=== disp 0x%X (%s): %d memory refs, %d potential stores === %s'
              % (disp, DISPS[disp], len(rows), len(stores), tag))
        for a, f, mn, ops, st in rows:
            if st:
                print('  STORE  0x%08X fn 0x%08X  %s %s' % (a, f, mn, ops))
    if bad:
        print('%d FAILURE(S)' % len(bad))
        for b in bad:
            print('  -', b)
        return 1
    print('slot-disp-scan: all four displacement censuses at their pinned counts')
    return 0

if __name__ == '__main__':
    sys.exit(main())
