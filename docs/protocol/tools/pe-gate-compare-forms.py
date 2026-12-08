#!/usr/bin/env python3
"""Confirm, from machine code, that `!= 0` is the ONLY comparison form for the gates.

Why this exists
---------------
Section 36.4 left one caveat explicitly unresolved: the gate VALUES were verified
in machine code, but the ARM MAPPING still rested on a listing-level claim --
that every gate test is written `dword_11B696C != 0` / `dword_11B6A68 != 0`, so
the live arm follows from the constructor value alone. If some site compared the
gate to something else (e.g. `== 1`), the arm rule would need per-site reasoning.

This tool answers that from the binary. It linearly decodes `.text` from the
function markers of the listing, finds every absolute reference to the two gate
globals, and verifies:

  * every gate reference is either a `cmp`/`test` against `0` followed by `je`
    (i.e. `if (gate != 0) <if-body> else <else-body>` compiled), or a lone
    non-compare reference;
  * gate `dword_11B6A68` (slot `158`): exactly `125` references, ALL of them
    `cmp $0x0` + `je` -- no store of any form anywhere in `.text`;
  * gate `dword_11B696C` (slot `95`): exactly `15` references -- `13`
    `cmp $0x0` + `je`, plus the loader's `mov` load (`0x005C9A87`) and `mov`
    store (`0x005C9A9E`), both inside `sub_5C8FB0` (`0x005C8FB0`, the
    `.\\clientoption.opt` `[CLIENTOPTION]` loader).

Exit 0 = every site compares the gate against 0 and the jump sense is `je`.
Wrong counts, a compare against non-zero, a non-`je` jump, or any absolute
STORE to `dword_11B6A68` (which would void `opt_idx_158 == 0`) fail the tool.
"""
import os, re, sys, struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, '..', '..', '..', 'FreeStyleU_DEVM.exe')
LIST = os.path.join(HERE, '..', '..', '..', 'FreeStyleU_DEVM.exe.c')
BASE = 0x00400000
RAWOFF = 0x1000
TSIZE = 0x00C6C000
LOADER = 0x005C8FB0               # sub_5C8FB0, the clientoption.opt loader
GATES = {'dword_11B696C': 0x011B696C, 'dword_11B6A68': 0x011B6A68}
EXPECT = {
    0x011B696C: {'cmp': 13, 'mov': 2},
    0x011B6A68: {'cmp': 125, 'mov': 0},
}

def main():
    if not os.path.exists(EXE):
        print('missing binary:', EXE)
        return 2
    d = open(EXE, 'rb').read()
    code = d[RAWOFF:RAWOFF + TSIZE]
    lines = open(LIST, encoding='utf-8', errors='replace').read().splitlines()
    MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)')
    marks = sorted(int(m.group(1), 16)
                   for l in lines if (m := MARK.match(l)))

    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.skipdata = True
    hits = {g: [] for g in GATES.values()}   # va -> [(ins, fn, next_ins)]
    for k, fva in enumerate(marks):
        s = fva - 0x401000
        e = (marks[k + 1] - 0x401000) if k + 1 < len(marks) else TSIZE
        e = min(e, TSIZE)
        if s < 0 or s >= e:
            continue
        ins_list = [i for i in md.disasm(code[s:e], fva)]
        for j, ins in enumerate(ins_list):
            if ins.id == 0:
                continue
            ops = ins.op_str.lower()
            for g in GATES.values():
                if ('0x%x' % g) in ops:
                    nxt = None
                    for q in ins_list[j + 1:]:
                        if q.id != 0:
                            nxt = q
                            break
                    hits[g].append((ins, fva, nxt))

    ok = True
    def bad(msg):
        nonlocal ok
        ok = False
        print('FAIL:', msg)

    for name, g in GATES.items():
        print('%-14s absolute references in .text: %d' % (name, len(hits[g])))
        cmps = [(ins, fva, nxt) for ins, fva, nxt in hits[g]
                if ins.mnemonic in ('cmp', 'test')]
        other = [(ins, fva, nxt) for ins, fva, nxt in hits[g]
                 if ins.mnemonic not in ('cmp', 'test')]
        print('  cmp/test: %d   other: %d' % (len(cmps), len(other)))
        for ins, fva, nxt in other:
            print('    0x%08X fn 0x%08X  %s %s' % (ins.address, fva,
                                                   ins.mnemonic, ins.op_str))
        exp = EXPECT[g]
        if len(cmps) != exp['cmp']:
            bad('%s: expected %d cmp sites, found %d'
                % (name, exp['cmp'], len(cmps)))
        if len(other) != exp['mov']:
            bad('%s: expected %d non-compare references (loader), found %d'
                % (name, exp['mov'], len(other)))
        forms = {}
        for ins, fva, nxt in cmps:
            imm_val = None
            ops = ins.op_str.lower()
            if ']' in ops:
                tok = ops.split(']')[-1].split(',')[-1].strip()
                try:
                    imm_val = int(tok, 0)
                except ValueError:
                    imm_val = None
            j = nxt.mnemonic if nxt is not None else '?'
            forms[(imm_val, j)] = forms.get((imm_val, j), 0) + 1
            if imm_val != 0:
                bad('%s: compare against non-zero at 0x%08X (%s)'
                    % (name, ins.address, ins.op_str))
            if j != 'je':
                bad('%s: gate compare not followed by `je` at 0x%08X (next: %s)'
                    % (name, ins.address, j))
        for (imm_val, j), v in sorted(forms.items()):
            print('  imm=0x%s next=%s x%d' % (imm_val, j, v))
        # any absolute store to a gate voids the constructor-value premise
        for ins, fva, _ in hits[g]:
            dst0 = ins.op_str.lower().split(',')[0]
            if '[' in dst0 and ins.mnemonic in (
                    'mov', 'or', 'and', 'xor', 'add', 'sub', 'sbb', 'adc',
                    'inc', 'dec', 'xchg', 'fst', 'fstp') and \
               ('0x%x' % g) in dst0:
                if fva == LOADER and g == 0x011B696C:
                    continue          # the loader rewrites slot 95 from clientoption.opt
                bad('%s: absolute STORE to the gate at 0x%08X (fn 0x%08X)'
                    % (name, ins.address, fva))

    if not ok:
        return 1
    print('\nEvery gate site compares against 0 and branches `je`, and no')
    print('site stores a gate outside the documented loader. The arm rule')
    print('needs nothing but the constructor value: 11B696C==1 -> if body,')
    print('11B6A68==0 -> else body.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
