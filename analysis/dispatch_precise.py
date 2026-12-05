# -*- coding: utf-8 -*-
"""Decode sub_6F4690's dispatch properly - the byte-remap tables.

The earlier decoders got this wrong.  The function does not compare one id at a
time; it has four *switch blocks*, and each block works like this:

    mov  dword ptr [ebp - 0x20], edx     ; id
    cmp  dword ptr [ebp - 0x20], 0xCB    ; range gate
    ja   0x6F5469                        ; out of range -> default
    mov  eax, dword ptr [ebp - 0x20]
    movzx ecx, byte ptr [eax + 0x6F54AC] ; <- BYTE REMAP TABLE
    jmp  dword ptr [ecx*4 + 0x6F5470]    ; <- pointer table

The byte table is what makes this subtle: `ecx` is not the id, it is a byte
loaded from `base + id`.  A byte of 10 in the 0x6F563C block means 0x6F5469,
which is the function's tail - i.e. *this id is not handled at all*.  Reading
the pointer table by raw index therefore invents cases that do not exist.

For example 6077: sub_6F4690 has an inline `cmp [ebp-0x20], 0x1BA5 / je`
that fires first, so it never reaches the 0x6F563C block.  The old decoder
recorded 6077 -> sub_71A0B0 because it walked the pointer table by position;
6077 actually goes to sub_6F7270 via the je.  The pointer-table slot at
0x6F4C91 belongs to whatever id the byte table maps to it.

Usage:  python3 analysis/dispatch_precise.py
See analysis/15_dispatch_correction.md
"""
import struct
import sys

import pefile
from capstone import CS_ARCH_X86, CS_MODE_32, Cs

EXE = 'FreeStyleU_DEVM.exe'
DEFAULT = 0x6F5469


class Image(object):
    def __init__(self):
        self.pe = pefile.PE(EXE)
        self.base = self.pe.OPTIONAL_HEADER.ImageBase
        self.data = self.pe.get_memory_mapped_image()
        self.md = Cs(CS_ARCH_X86, CS_MODE_32)

    def u32(self, addr):
        return struct.unpack_from('<I', self.data, addr - self.base)[0]

    def u8(self, addr):
        return self.data[addr - self.base]

    def insn(self, addr):
        try:
            return next(self.md.disasm(
                self.data[addr - self.base:addr - self.base + 16], addr))
        except StopIteration:
            return None

    def stream(self, lo, hi):
        seen, work, out = set(), [lo], []
        while work:
            a = work.pop()
            if a in seen or not (lo <= a < hi):
                continue
            while lo <= a < hi:
                if a in seen:
                    break
                ins = self.insn(a)
                if ins is None:
                    break
                seen.add(a)
                out.append(ins)
                if ins.mnemonic == 'ret':
                    break
                if ins.mnemonic.startswith('j') and ins.op_str.startswith('0x'):
                    try:
                        work.append(int(ins.op_str, 16))
                    except ValueError:
                        pass
                a += ins.size
        out.sort(key=lambda i: i.address)
        return out


def linear(image, lo, hi):
    """Linear sweep of a whole function region.

    The switch blocks end in an *indirect* jmp, which a recursive descent that
    only follows immediate targets never reaches.  A linear sweep from the
    entry is safe here because the entry is confirmed 0x6F4690 and the region
    decodes cleanly (checked: no `std`/bad-operand garbage).
    """
    out, a = [], lo
    while a < hi:
        ins = image.insn(a)
        if ins is None:
            break
        out.append(ins)
        a += ins.size
    return out


def blocks(image, lo, hi):
    """Find every `movzx ecx, byte [eax + BYTETAB] / jmp [ecx*4 + PTRTAB]` block.

    Returns a list of dicts with the exact range gate and both table addresses.
    """
    insns = linear(image, lo, hi)
    found = []
    for idx, ins in enumerate(insns):
        if (ins.mnemonic == 'jmp' and ins.op_str.startswith('dword ptr [')
                and '*4' in ins.op_str):
            try:
                ptrtab = int(ins.op_str.rsplit('+', 1)[1].strip().rstrip(']'),
                             16)
            except ValueError:
                continue
            # the byte table load is a few instructions back
            bytetab = None
            for back in insns[max(0, idx - 6):idx]:
                if (back.mnemonic == 'movzx' and 'byte ptr [eax +' in back.op_str):
                    bytetab = int(back.op_str.rsplit('+', 1)[1].rstrip(']'), 16)
                    break
            # the range gate is the `cmp [ebp-0x20], IMM / ja` further back
            gate, base_off = None, None
            for back in insns[max(0, idx - 24):idx]:
                if back.mnemonic == 'cmp' and '[ebp - 0x20],' in back.op_str:
                    arg = back.op_str.rsplit(',', 1)[1].strip()
                    if arg.startswith('0x'):
                        gate = int(arg, 16)
                # `mov edx, [ebp-0x20] / sub edx, BASE / mov [ebp-0x20], edx`
                if back.mnemonic == 'sub' and back.op_str.startswith(('edx,', 'eax,')):
                    arg = back.op_str.rsplit(',', 1)[1].strip()
                    if arg.startswith('0x'):
                        base_off = int(arg, 16)
            found.append({'jmp': ins.address, 'ptrtab': ptrtab,
                          'bytetab': bytetab, 'gate': gate,
                          'base': base_off})
    return found


def decode_block(image, blk, base_id):
    """id -> arm, honouring the byte remap and the default slot."""
    out = {}
    if blk['bytetab'] is None or blk['gate'] is None:
        return out
    for k in range(blk['gate'] + 1):
        idx = image.u8(blk['bytetab'] + k)
        arm = image.u32(blk['ptrtab'] + 4 * idx)
        if arm == DEFAULT:
            continue          # the byte table means "not handled"
        out[base_id + k] = arm
    return out


def inline_arms(image, lo, hi):
    """`cmp [ebp-0x20], IMM / je ARM` -> id, arm."""
    insns = linear(image, lo, hi)
    out = {}
    for idx, ins in enumerate(insns):
        if ins.mnemonic != 'cmp' or '[ebp - 0x20],' not in ins.op_str:
            continue
        arg = ins.op_str.rsplit(',', 1)[1].strip()
        if not arg.startswith('0x'):
            continue
        pid = int(arg, 16)
        # the compare appears twice (once for `jg`, once for `je`), so the
        # je can be up to a few instructions later
        for nxt in insns[idx + 1:idx + 6]:
            if nxt.mnemonic == 'je' and nxt.op_str.startswith('0x'):
                out[pid] = int(nxt.op_str, 16)
                break
            # `jg` here is the range branch of the compare, not a terminator
            if nxt.mnemonic in ('jmp', 'ret'):
                break
            if nxt.mnemonic == 'je' and nxt.op_str.startswith('0x'):
                out[pid] = int(nxt.op_str, 16)
                break
    return out


#: Functions that only hand back a global singleton.  Five lobby arms call one
#: of these first, then call the real handler on the returned object:
#:
#:     call 0x68E9F0            ; observer system singleton
#:     mov  ecx, eax
#:     call 0xB0BE80            ; <- the actual handler
#:
#: Taking the first call target labels those five arms `sub_68E9F0`, which is a
#: getter shared by all of them - clearly wrong, and it is what `lobby_ids.py`
#: shipped with before this was noticed.
SINGLETON_GETTERS = frozenset([0x68E9F0])


def handler_at(image, arm, limit=0x40):
    """Direct call target, or None when the arm dispatches through a vtable.

    Singleton getters are skipped: the handler is the call that follows one.
    """
    seen_getter = False
    for ins in linear(image, arm, arm + limit):
        if ins.mnemonic == 'call' and ins.op_str.startswith('0x'):
            target = int(ins.op_str, 16)
            if target in SINGLETON_GETTERS:
                seen_getter = True
                continue
            return target
        if ins.mnemonic in ('jmp', 'ret'):
            return None
        if seen_getter and ins.mnemonic == 'push':
            continue
    return None


def vtable_slot(image, arm, limit=0x40):
    """`mov edx, [eax + OFF] / call edx` - the virtual slot the arm calls.

    Eight arms in sub_6F4690 do not call a fixed function: they pull a method
    pointer out of the layer object (this+0x0, or this+0x90 for two of them)
    and call that.  The offset is the meaningful part, so record it.
    """
    insns = linear(image, arm, arm + limit)
    for idx, ins in enumerate(insns):
        if ins.mnemonic == 'call' and not ins.op_str.startswith('0x'):
            reg = ins.op_str.strip()
            for back in reversed(insns[:idx]):
                if back.mnemonic == 'mov' and back.op_str.startswith(reg + ','):
                    src = back.op_str.split(',')[1].strip()
                    if ' + 0x' in src:
                        return src.rsplit('+', 1)[1].strip().rstrip(']')
                    return None
        if ins.mnemonic in ('jmp', 'ret'):
            break
    return None


def analyse(func_name, lo, hi):
    image = Image()
    blks = blocks(image, lo, hi)
    inline = inline_arms(image, lo, hi)
    table_ids, gaps = {}, []
    for blk in blks:
        base = blk['base']
        if base is None:
            continue
        ids = decode_block(image, blk, base)
        table_ids.update(ids)
        # ids inside the gate that the byte table sends to the default arm
        for k in range(blk['gate'] + 1):
            if (base + k) not in ids:
                gaps.append(base + k)

    print('=' * 62)
    print(func_name)
    print('=' * 62)
    print('switch blocks: %d' % len(blks))
    for blk in blks:
        print('  ptr table 0x%06x  byte table %s  gate 0x%04X  base %s'
              % (blk['ptrtab'],
                 '0x%06X' % blk['bytetab'] if blk['bytetab'] else '-',
                 blk['gate'] if blk['gate'] else 0,
                 '0x%04X' % blk['base'] if blk['base'] else '-'))
    # The inline `cmp/je` ladder runs BEFORE the switch blocks (it sits higher
    # in the function and every miss falls through to the block below), so when
    # both mention an id the inline arm wins and the table slot belongs to a
    # different id.  6077 is the known case.
    overlap = sorted(set(table_ids) & set(inline))
    for pid in overlap:
        table_ids.pop(pid, None)
    print('table-dispatched ids: %d' % len(table_ids))
    print('inline je ids:        %d' % len(inline))
    print('ids claimed by BOTH:  %d %s (inline wins)'
          % (len(overlap), overlap))
    print('gaps (byte table -> default): %d' % len(gaps))
    hi_gap = [g for g in gaps if g < 0x10000]
    print('   %s%s'
          % (hi_gap[:18], ' ...' if len(hi_gap) > 18 else ''))
    return table_ids, inline, blks, gaps


if __name__ == '__main__':
    image = Image()
    saved = {}
    for name, lo, hi in (('sub_6F4690', 0x6F4690, 0x6F58BA),
                         ('sub_5ECE70', 0x5ECE70, 0x5EE3C0)):
        t, i, b, g = analyse(name, lo, hi)
        saved[name] = (t, i)
        print()
        print('  table + inline union: %d' % len(set(t) | set(i)))
        print()
    t, i = saved['sub_6F4690']
    print('spot checks (sub_6F4690):')
    for pid in (3002, 3004, 3006, 3008, 3012, 6011, 6077, 3451, 3461):
        if pid in i:
            h = handler_at(image, i[pid])
            print('  %-6d inline arm 0x%06X -> sub_%s'
                  % (pid, i[pid], '%X' % h if h else '?'))
        else:
            print('  %-6d not an inline je' % pid)
