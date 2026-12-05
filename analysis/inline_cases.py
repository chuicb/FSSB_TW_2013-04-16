# -*- coding: utf-8 -*-
"""Pull the packet-id -> handler mapping out of a dispatcher's machine code.

`dispatch_table.py` decodes the jump tables, and `case_arms` reads the literal
`case 0xNNNN:` lines the decompiler emitted.  Neither sees the arms whose body
sits *inline* - the ones shaped

    cmp  dword ptr [ebp - 0x20], 0xBB8
    je   0x6F4B29                   ; -> the arm
    ...
    0x6F4B29  movzx eax, word ptr [ebp + 0x10]
              push  eax
              mov   ecx, dword ptr [ebp + 0x0C]      ; payload
              push  ecx
              mov   ecx, dword ptr [ebp - 0x1C]      ; this
              call  sub_709E00

Those are exactly the ids `cases[id] is None` marks, and chapter 7 lost them
because a linear sweep through the comparison block starts mid-instruction.

This walks the function properly: a recursive descent that follows every
branch, so the decoded stream never desynchronises.

    python3 analysis/inline_cases.py            # report
    python3 analysis/inline_cases.py --json     # merge into the dumps

See analysis/12_inline_dispatch.md
"""
import json
import struct
import sys

import pefile
from capstone import CS_ARCH_X86, CS_MODE_32, Cs

EXE = 'FreeStyleU_DEVM.exe'
#: The slot holding the packet id in both dispatchers.
ID_SLOT = '[ebp - 0x20]'

FUNCS = {
    'sub_6F4690': (0x6F4690, 0x6F58BA),
    'sub_5ECE70': (0x5ECE70, 0x5EE3C0),
}


def _decoder():
    pe = pefile.PE(EXE)
    return pe, pe.get_memory_mapped_image(), Cs(CS_ARCH_X86, CS_MODE_32)


def walk(md, data, lo, hi):
    """Recursive descent over [lo, hi); returns {addr: insn}."""
    base = pefile.PE(EXE).OPTIONAL_HEADER.ImageBase
    seen, work = {}, [lo]
    while work:
        a = work.pop()
        if a in seen or not (lo <= a < hi):
            continue
        while lo <= a < hi:
            if a in seen:
                break
            try:
                insn = next(md.disasm(data[a - base:a - base + 16], a))
            except StopIteration:
                break
            seen[a] = insn
            if insn.mnemonic == 'ret':
                break
            if insn.mnemonic.startswith('j') and insn.op_str.startswith('0x'):
                try:
                    work.append(int(insn.op_str, 16))
                except ValueError:
                    pass
            a += insn.size
    return seen


_IMAGE = None


def self_insn(addr):
    """Decode one instruction anywhere in the image (used for arm windows)."""
    global _IMAGE
    if _IMAGE is None:
        pe, data, md = _decoder()
        _IMAGE = (pe.OPTIONAL_HEADER.ImageBase, data, md)
    base, data, md = _IMAGE
    try:
        return next(md.disasm(data[addr - base:addr - base + 16], addr))
    except StopIteration:
        return None


def inline_arms(func_name):
    """{packet_id: {'cmp': addr, 'arm': addr, 'call': addr}} for one dispatcher."""
    lo, hi = FUNCS[func_name]
    pe, data, md = _decoder()
    seen = walk(md, data, lo, hi)
    order = sorted(seen)

    # adjacent (cmp slot, imm) pairs: the compiler emits the compare twice, once
    # to decide je and once more inside the block it jumps into
    cmps = []
    for a in order:
        insn = seen[a]
        if (insn.mnemonic == 'cmp' and ID_SLOT in insn.op_str
                and insn.op_str.rsplit(',', 1)[-1].strip().startswith('0x')):
            imm = int(insn.op_str.rsplit(',', 1)[-1].strip(), 16)
            cmps.append((a, imm))

    out = {}
    for idx, (addr, imm) in enumerate(cmps):
        pos = order.index(addr)
        # the je should be within the next three instructions
        for k in range(1, 4):
            if pos + k >= len(order):
                break
            insn = seen[order[pos + k]]
            if insn.mnemonic == 'je' and insn.op_str.startswith('0x'):
                arm = int(insn.op_str, 16)
                # the arm is a separate basic block, so walk from `arm` rather
                # than continuing past the je (which falls into the next cmp)
                call = None
                a2 = arm
                # the je target can land a few bytes into the arm (the compiler
                # reuses one block), so scan a window for the call
                for _ in range(40):
                    cand = self_insn(a2)
                    if cand is None:
                        break
                    if cand.mnemonic == 'call' and cand.op_str.startswith('0x'):
                        call = int(cand.op_str, 16)
                        break
                    if cand.mnemonic in ('jmp', 'ret'):
                        break
                    a2 += cand.size
                if call is not None:
                    out.setdefault(imm, {'cmp': addr, 'arm': arm, 'call': call})
                break
    return out


def report():
    for name in FUNCS:
        arms = inline_arms(name)
        lo, hi = FUNCS[name]
        pe, _, md = _decoder()
        base = pe.OPTIONAL_HEADER.ImageBase
        data = pe.get_memory_mapped_image()
        print('%s: %d inline arms' % (name, len(arms)))
        for pid in sorted(arms):
            a = arms[pid]
            # symbolise the call target via the decompiler's own naming
            print('  %-6d cmp 0x%-5x je 0x%-6x call sub_%X'
                  % (pid, a['cmp'], a['arm'], a['call']))
        print()


def merge(json_path, func_name):
    """Fold the machine-code arms into an existing dispatch dump."""
    data = json.load(open(json_path))
    arms = inline_arms(func_name)
    inline = data.setdefault('inline_cases', {})
    added = 0
    for pid, a in arms.items():
        key = str(pid)
        if key not in data['cases'] and key not in inline:
            inline[key] = 'sub_%X' % a['call']
            added += 1
        elif key in inline and inline[key].startswith(('sub_0x', 'sub_')):
            inline[key] = 'sub_%X' % a['call']
    json.dump(data, open(json_path, 'w'), indent=1, sort_keys=True)
    print('%s: %d machine-code arms, %d new' % (json_path, len(arms), added))


if __name__ == '__main__':
    if '--json' in sys.argv:
        merge('analysis/dispatch_6F4690.json', 'sub_6F4690')
        merge('analysis/dispatch_5ECE70.json', 'sub_5ECE70')
    else:
        report()
