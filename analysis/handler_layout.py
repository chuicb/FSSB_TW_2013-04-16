# -*- coding: utf-8 -*-
"""Recover a packet's wire layout from its handler's machine code.

Every lobby handler receives the payload in a local cursor:

    mov  eax, dword ptr [ebp + 8]
    mov  dword ptr [ebp - 0x10], eax        ; cursor := payload
    push 4
    mov  ecx, dword ptr [ebp - 0x10]
    push ecx                                ; src = cursor
    lea  edx, [ebp - 0x14]
    push edx                                ; dst
    call memcpy
    add  esp, 0xc
    mov  eax, dword ptr [ebp - 0x10]
    add  eax, 4                             ; cursor += 4
    mov  dword ptr [ebp - 0x10], eax

So the layout is recoverable by (a) finding the slot that gets seeded from
[ebp+8], (b) watching `add <cursor>, N` after each memcpy, and (c) summing.
Sizes that are not immediates (6011 scales by a count) come out as dynamic and
are reported as such instead of guessed.

    python3 analysis/handler_layout.py 3002 3006 6011
    python3 analysis/handler_layout.py --all
    python3 analysis/handler_layout.py --json      # write the ledger draft

See analysis/14_packet_ledger.md
"""
import json
import sys

import pefile
from capstone import CS_ARCH_X86, CS_MODE_32, Cs

EXE = 'FreeStyleU_DEVM.exe'
MEMCPY = 0xFE0CC4


class Image(object):
    def __init__(self):
        self.pe = pefile.PE(EXE)
        self.base = self.pe.OPTIONAL_HEADER.ImageBase
        self.data = self.pe.get_memory_mapped_image()
        self.md = Cs(CS_ARCH_X86, CS_MODE_32)

    def insn(self, addr):
        try:
            return next(self.md.disasm(
                self.data[addr - self.base:addr - self.base + 16], addr))
        except StopIteration:
            return None

    def backwards(self, addr, limit=0x30):
        """Decode backwards from addr, keeping instructions that end at or before it.

        Linear-backwards decoding is unreliable, so instead decode from a fixed
        window start and keep the chain that lands exactly on addr.
        """
        start = addr - limit
        chain, cur = [], start
        while cur < addr:
            ins = self.insn(cur)
            if ins is None:
                cur += 1
                chain = []
                continue
            if cur + ins.size == addr:
                chain.append(ins)
                addr = cur
                cur = start
                continue
            if cur + ins.size > addr:
                cur += 1
                chain = []
                continue
            cur += ins.size
        chain.reverse()
        return chain

    def stream(self, lo, hi):
        """Recursive descent; returns the instruction list sorted by address."""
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
                if ins.mnemonic in ('jmp', 'je', 'jne', 'jg', 'jl', 'jge',
                                    'jle', 'ja', 'jb', 'jae', 'jbe', 'js',
                                    'jns', 'jp') and ins.op_str.startswith('0x'):
                    try:
                        work.append(int(ins.op_str, 16))
                    except ValueError:
                        pass
                a += ins.size
        out.sort(key=lambda i: i.address)
        return out


def find_cursor(insns):
    """The [ebp-X] slot seeded from [ebp+8] is the payload cursor."""
    for ins in insns:
        if (ins.mnemonic == 'mov' and ins.op_str.endswith('dword ptr [ebp + 8]')):
            dst = ins.op_str.split(',')[0].strip()
            # the next `mov dword ptr [ebp - X], <reg>` stores it
            for nxt in insns:
                if nxt.address <= ins.address:
                    continue
                if (nxt.mnemonic == 'mov' and nxt.op_str.startswith('dword ptr [ebp -')
                        and nxt.op_str.endswith(dst)):
                    return nxt.op_str.split(']')[0] + ']'.replace(']', '') + ']'
    return None


def cursor_slot(insns):
    """Locate the [ebp-X] that receives [ebp+8]."""
    reg = None
    for ins in insns:
        if (ins.mnemonic == 'mov'
                and ins.op_str.endswith('dword ptr [ebp + 8]')):
            reg = ins.op_str.split(',')[0].strip()
            continue
        if reg and ins.mnemonic == 'mov' and ins.op_str.startswith(
                'dword ptr [ebp -') and ins.op_str.endswith(reg):
            return ins.op_str.split(',')[0].strip()
    return None


def layout(image, fn_addr, limit=0x4000):
    """Ordered (offset, size, destination) reads for one handler."""
    insns = [i for i in image.stream(fn_addr, fn_addr + limit)]
    slot = cursor_slot(insns)
    reads = []
    if slot is None:
        # no cursor: report any memcpy that reads straight from [ebp+8]
        for idx, ins in enumerate(insns):
            if ins.mnemonic == 'call' and ins.op_str == hex(MEMCPY):
                win = image.backwards(ins.address, 0x40)
                reads.append(_describe(win, None))
        return reads, None

    # offsets are a running sum of the sizes we could resolve; once a size is
    # dynamic everything after it is relative to an unknown base, so it is
    # reported with off=None rather than a made-up number
    for idx, ins in enumerate(insns):
        if ins.mnemonic == 'call' and ins.op_str == hex(MEMCPY):
            win = image.backwards(ins.address, 0x40)
            reads.append(_describe(win, None))
    return reads, slot


def _value_of(window, reg):
    """Trace a pushed register back to a `mov reg, imm` in the same window."""
    for w in reversed(window):
        if w.mnemonic == 'mov' and w.op_str.split(',')[0].strip() == reg:
            src = w.op_str.split(',')[1].strip()
            if src.startswith('0x'):
                try:
                    return int(src, 16), None
                except ValueError:
                    return None, src
            return None, src
    return None, reg


#: A payload field is never larger than this.  Anything above it is a
#: misread - most often the SEH cookie 0x1015171 that sits in every prologue.
MAX_FIELD = 0x4000


def _plausible(n):
    return n is not None and 0 < n <= MAX_FIELD


def _describe(window, offset):
    # the size is the LAST `push <imm>` in the window: memcpy(dst, src, n)
    # pushes n first, then src, then dst
    size, size_raw = None, None
    for w in reversed(window):
        if w.mnemonic == 'push' and w.op_str.startswith('0x'):
            try:
                cand = int(w.op_str, 16)
            except ValueError:
                cand = None
            if _plausible(cand):
                size = cand
            break
    if size is None:
        # no immediate: walk back for the `mov <reg>, imm` that set the pushed
        # register, skipping the intermediate `mov ecx, [cursor]`
        for w in reversed(window):
            if w.mnemonic == 'push' and not w.op_str.startswith('0x'):
                reg = w.op_str.strip()
                if reg == 'esp':
                    continue
                cand, cand_raw = _value_of(window, reg)
                if _plausible(cand):
                    size, size_raw = cand, cand_raw
                    break
    dst = None
    for back in reversed(window):
        if back.mnemonic == 'lea' and 'ebp -' in back.op_str:
            dst = back.op_str.split(',')[-1].strip()
            break
    return {'off': offset, 'size': size,
            'size_expr': None if size is not None else size_raw,
            'dst': dst}


def summarise(reads):
    """Cumulative offset; a dynamic size breaks the chain for what follows.

    `exact` stays True while every preceding size was known, so a reader can
    tell "offset 12" from "12 bytes in, if nothing before it was variable".
    """
    out, cursor, exact = [], 0, True
    for r in reads:
        row = dict(r)
        row['off'] = cursor
        row['exact'] = exact
        if r['size'] is None:
            exact = False
            cursor = None
        elif cursor is not None:
            cursor += r['size']
        out.append(row)
    return out


def load_table():
    table = {}
    for name in ('6F4690', '5ECE70'):
        d = json.load(open('analysis/dispatch_%s.json' % name))
        for k, v in d['cases'].items():
            if v:
                table.setdefault(int(k), {})['arm'] = int(v, 16)
        for k, v in d.get('inline_cases', {}).items():
            if v:
                table.setdefault(int(k), {})['handler'] = v
    try:
        import inline_cases
        for name in ('sub_6F4690', 'sub_5ECE70'):
            try:
                arms = inline_cases.inline_arms(name)
            except Exception:
                continue
            for pid, a in arms.items():
                table.setdefault(pid, {})['handler'] = 'sub_%X' % a['call']
    except Exception:
        pass
    return table


def handler_of(image, info):
    if 'handler' in info:
        return int(info['handler'].replace('sub_', ''), 16)
    for ins in image.stream(info['arm'], info['arm'] + 0x40):
        if ins.mnemonic == 'call' and ins.op_str.startswith('0x'):
            return int(ins.op_str, 16)
        if ins.mnemonic == 'jmp':
            break
    return None


def main():
    image = Image()
    table = load_table()
    if '--all' in sys.argv:
        targets = sorted(table)
    else:
        targets = [int(a) for a in sys.argv[1:] if not a.startswith('--')]
    report = {}
    for pid in targets:
        info = table.get(pid, {})
        print('=== %d ===' % pid)
        fn = handler_of(image, info) if info else None
        if fn is None:
            print('  no handler')
            continue
        print('  handler sub_%X' % fn)
        reads, slot = layout(image, fn)
        print('  cursor slot: %s' % (slot or '-'))
        for row in summarise(reads):
            print('    off=%-5s size=%-6s %s%s'
                  % (row['off'] if row['off'] is not None else '?',
                     row['size'] if row['size'] is not None
                     else row['size_expr'],
                     row['dst'],
                     '' if row['exact'] else '   (past a variable field)'))
        print()
        report[pid] = {'handler': 'sub_%X' % fn, 'cursor': slot,
                       'reads': summarise(reads)}
    if '--json' in sys.argv:
        json.dump(report, open('analysis/handler_layouts.json', 'w'),
                  indent=1, sort_keys=True)
        print('wrote analysis/handler_layouts.json (%d ids)' % len(report))


if __name__ == '__main__':
    main()
