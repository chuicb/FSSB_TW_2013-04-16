# -*- coding: utf-8 -*-
"""Extract exact wire layouts for the tournament handlers.

The reverse-compiled C is misleading: a2 is typed _DWORD * but every read is a
byte-offset memcpy against a running pointer.  Rather than guess from the C, walk
the disassembly and read the actual lengths.

    push <len>        <- length, pushed FIRST (cdecl pushes right to left,
    push <src>        <-   so the leftmost argument goes on the stack first)
    push <dst>
    call 0xFE0CC4     <- memcpy
    add esp, 0xc
    add <src>, <len>  <- advance by the same amount

A None in the result means the length came from a register holding something we
do not resolve statically - in practice a string width (33/17/15) or the body
of an item loop.

    .venv/bin/python analysis/tournament_layout.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dispatch_precise as d

MEMCPY = '0xfe0cc4'


def _imm_of(ins, k, reg, maxback=20):
    """Walk back looking for `mov reg, imm`."""
    for b in range(k - 1, max(0, k - maxback), -1):
        i = ins[b]
        if i.mnemonic in ('mov', 'movzx') and i.op_str.startswith(reg + ','):
            try:
                return int(i.op_str.split(',', 1)[1].strip(), 0)
            except ValueError:
                return None
    return None


def extract(im, func, size=0x800):
    """Read lengths of every memcpy in the function, in wire order."""
    ins = list(im.stream(func, func + size))
    rows = []
    for k, i in enumerate(ins):
        if i.mnemonic != 'call' or i.op_str != MEMCPY:
            continue
        # memcpy takes three arguments, so exactly three pushes sit immediately
        # before the call.  cdecl pushes right to left, making the leftmost
        # (the length) the FIRST of those three.  Only collect pushes, and stop
        # once three are in hand - anything further back belongs to the SEH
        # prologue or an unrelated call.
        pushes = []
        for b in range(k - 1, max(0, k - 24), -1):
            j = ins[b]
            if j.mnemonic == 'push':
                pushes.append(b)
                if len(pushes) == 3:
                    break
            elif j.mnemonic == 'call':
                break          # some other call - not our argument setup
        ln = None
        if len(pushes) == 3:
            first = pushes[-1]
            o = ins[first].op_str
            ln = int(o) if o.isdigit() else _imm_of(ins, first, o)
        rows.append(ln)
    return rows


def sequences(path='analysis/tournament_dispatch.json'):
    """{id: [read lengths]} for every plain-function tournament handler."""
    im = d.Image()
    out = {}
    for pid, fn in json.load(open(path)).items():
        if fn.startswith('sub_'):
            out[int(pid)] = extract(im, int(fn[4:], 16))
    return out


if __name__ == '__main__':
    for pid, r in sorted(sequences().items()):
        fixed = sum(x for x in r if isinstance(x, int))
        var = sum(1 for x in r if x is None)
        print('%-6d %3dB fixed, %d variable  %s' % (pid, fixed, var, r))
