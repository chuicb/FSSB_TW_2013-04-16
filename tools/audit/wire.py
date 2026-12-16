"""Recover wire widths, not C++ struct layouts, from this VC++ build's copy idioms."""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import groupby

from client import Client, require

SEND = 0xC6E600
SECOND = 0xC6E8E0
ERROR = 0xC6E650
COPY = '0xfe0cc4'


def integer(arg):
    return int(arg, 0) if re.fullmatch(r'(?:0x[\da-f]+|-?\d+)', arg) else None


def compress(items):
    parts = []
    for val, run in groupby(items):
        n = len(list(run))
        parts.append(str(val) + (f'×{n}' if n >= 3 else f',{val}' if n == 2 else ''))
    return ','.join(parts)


def push_args(code, pos, count):
    args = []
    for i in range(pos - 1, max(-1, pos - 40), -1):
        _, ins, arg = code[i]
        if ins in ('call', 'ret') and arg != '0xc59880':
            break
        if ins == 'push':
            args.append(arg)
            if len(args) == count:
                break
    return args


def cursor_add(code, i):
    """Identify a cursor advance, including dynamic-length increments."""
    _, ins, op = code[i - 1]
    rhs = op.split(', ')[-1]
    if ins == 'add':
        return integer(rhs) or 'n'
    if ins == 'lea':
        if rhs.endswith(' + 1]'):
            return 'n+1'
        if rhs.endswith(' - 2]'):
            return 'n−2'
        if '*' in rhs:
            return 'n·' + rhs[-2]
    return 'n'


def paths(code, start, stop, writes, fields, forced=None):
    """Possible ordered events on an acyclic slice, from start up to (not including) stop.

    Forward branch outcomes not in `forced` are independent. A back edge, or an indirect jump
    on the slice, makes this test inconclusive. Don't inline other subroutines.
    """
    marks = dict(zip(writes, fields, strict=True))
    targets = {code[j][0]: j for j in range(start, stop + 1)}
    states = defaultdict(set)
    states[start].add(())
    for j in range(start, stop):
        pcs = states.pop(j, None)
        if not pcs:
            continue
        if j in marks:
            pcs = {p + (marks[j],) for p in pcs}
        pc, ins, arg = code[j]
        if ins in ('ret', 'int3'):
            continue
        if ins.startswith('j'):
            target = integer(arg)
            if target is None or target <= pc:
                return set()
            taken = forced.get(j) if forced else None
            if taken is not False and target in targets:
                states[targets[target]].update(pcs)
            if ins == 'jmp' or taken is True:
                continue
        states[j + 1].update(pcs)
    return states[stop]


def correlated_paths(c, fn, op, code, start, stop, writes, fields):
    """Two repeated idioms compare the *same* mode several times before the send.

    Do not take, for example, both the 'mode != 1' prefix and the 'case 1'
    send. Only constrain jumps whose source we can identify in this build.
    """
    cases = {6330: 1, 6343: 2, 6345: 4}
    if op not in cases and op != 6038:
        return paths(code, start, stop, writes, fields)
    comparisons = [j for j in range(start, stop) if code[j][1] == 'cmp']
    if op == 6038 and not comparisons:
        return paths(code, start, stop, writes, fields)
    body = '\n'.join(c.body(fn))
    if op == 6038:
        # The source is an unsigned 16-bit argument; any other value than
        # those explicitly compared must follow the same default edges.
        values = [int(v) for v in re.findall(r'Src == (\d+)', body)]
        require(values == [integer(code[j][2].split(', ')[1]) for j in comparisons], '6038 selector')
        for j in comparisons:
            reg = code[j][2].split(', ')[0]
            require(code[j - 1][1:] == ('movzx', reg + ', word ptr [ebp + 0xc]'), f'{fn:X}: 6038 source')
        modes = {0, *values}
    else:
        # The switch copies v13 via a register into a second local. v5 is
        # independent (the optional last bool). Exclude later error checks.
        first, other, switch, second, last = comparisons[:5]
        src, dst = [code[j][2].split(', ')[0] for j in (first, switch)]
        reg = code[switch - 2][2].split(', ')[0]
        require(
            code[switch - 2][1:] == ('mov', reg + ', ' + src)
            and code[switch - 1][1:] == ('mov', dst + ', ' + reg)
            and code[other][2] != code[first][2],
            f'{fn:X}: command alias',
        )
        comparisons = [first, switch, second, last]
        values = [1, 1, 2, 4]
        require(
            [code[j][2] for j in comparisons] == [src + ', 1', dst + ', 1', dst + ', 2', dst + ', 4'],
            'command modes',
        )
        mode = cases[op]
        require(
            'if ( v13 == 1 )' in body
            and 'switch ( v13 )' in body
            and re.search(rf'case {mode}:\s+v14 = sub_C6E600\({op},', body),
            'command C switch',
        )
        modes = {mode}
    valid = set()
    for mode in modes:
        edges = {}
        for j, expected in zip(comparisons, values, strict=True):
            ins = code[j + 1][1]
            require(ins in ('je', 'jne'), 'unknown mode branch')
            edges[j + 1] = (ins == 'je') == (mode == expected)
        valid.update(paths(code, start, stop, writes, fields, edges))
    require(valid, f'no mode path for {fn:X}')
    return valid


def cursor_length(c, fn, i, expr):
    # The 1003 and 1023 arms share a prefix with an explicit byte array and
    # cursor local. Sum advances only in the selected C arm, not across the else.
    match = re.fullmatch(r'\(_BYTE \*\)(v\d+)(?: \+ (\d+))? - (v\d+)', expr)
    if match and ('(1003,' in c.lines[i] or '(1023,' in c.lines[i]):
        cursor, final, buf = match.groups()
        body = '\n'.join(c.lines[c.line[fn] : i])
        array = re.search(r'_BYTE ' + buf + r'\[(\d+)\];', body)
        init = re.search(r'\n  ' + cursor + r' = &?v\d+;', body)
        if array and init:
            arm = body[init.end() :].split('\n  else')[-1]
            adds = re.findall(cursor + r' = \(char \*\)' + cursor + r' \+ (\d+);', arm)
            return int(array[1]) + sum(map(int, adds)) + int(final or 0)
    if fn == 0xA2A940 and expr == '(_BYTE *)v13 - v21':
        before = '\n'.join(c.lines[c.line[fn] : i])
        require(
            'for ( i = 0; i < 14; ++i )' in before and before.count('v13 = (char *)v13 + 4;') == 7,
            '7072 C loop',
        )
        return 14 * 4 + 6 * 4
    if expr == '(char *)&v2[1] - (char *)v2' and any('_DWORD v2[2];' in s for s in c.body(fn)):
        return 4
    if expr == 'v140 - v142' and 'v140 = v142;' in c.lines[i - 6]:
        return 0
    if expr == '(char *)&v6 - (char *)&v5[1]' and any('_DWORD v5[3];' in s for s in c.body(fn)):
        return 8
    return None


def ida_length(c: Client, fn, i):
    """Only use byte-addressable, static differences with two documented stack offsets."""
    expr = re.search(r'sub_C6E(?:600|8E0)\(\w+, (.*?), ', c.lines[i])[1]
    if expr == '0' or expr == '4u':
        return int(expr.rstrip('u'))
    if not re.fullmatch(
        r'(?:\((?:char|_BYTE) \*\))?&?v\d+ - (?:\((?:char|_BYTE) \*\))?&?(?:v\d+|NumBorrowedCores)', expr
    ):
        return cursor_length(c, fn, i, expr)
    a, b = re.findall(r'v\d+|NumBorrowedCores', expr)
    offsets = {}
    for s in c.lines[c.line[fn] : i]:
        match = re.search(r'\b(v\d+|NumBorrowedCores)(?:\[\d+\])?; // .*\[ebp-([0-9A-F]+)h\].*BYREF', s)
        if match:
            offsets[match[1]] = int(match[2], 16)
    if a in offsets and b in offsets and offsets[b] > offsets[a]:
        return offsets[b] - offsets[a]
    return cursor_length(c, fn, i, expr)


@dataclass
class Send:
    fn: int  # nearest preceding IDA function boundary
    va: int  # exact rel32 call instruction
    dest: int
    op: int | str
    fields: str
    length: int | None = None
    line: int | None = None
    checked: bool = False
    alternatives: str = ''


def describe_write(c: Client, va: int, dest: int) -> Send:
    fn = c.fn_at(va)
    code = c.asm(fn)
    ix = next(j for j, (pc, _, _) in enumerate(code) if pc == va)
    require(code[ix][1:] == ('call', hex(dest)), hex(va))
    # One optimized function uses a different calling pattern: ax - cx + 4, both
    # pointing at the same local; the second connection has two non-cursor sends.
    if va == 0xC63501:
        require(code[ix - 2][2] == hex(15003), 'optimized send')
        return Send(fn, va, dest, 15003, '4', 4)
    op = integer(code[ix - 1][2])
    if op is None:
        if va == 0x696AF1:
            require(any(args == 'dword ptr [ebp - 0x1a244], 2' for _, _, args in code[ix - 24 : ix]), 'op 2')
            op = 2
        elif fn in (0x647D60, 0x836BF0):
            op = 'arg'
        else:
            require(va in (0x989A80, 0xA281BA), 'new dynamic send')
            op = 'queue'
    if op == 9004:
        return Send(fn, va, dest, op, '1,4,P2P')
    if op == 9009:
        return Send(fn, va, dest, op, '∅', 0)
    # Push of size = local cursor - address of start. No stack padding goes on wire.
    at = ix - (6 if code[ix - 2][1] == 'movzx' else 5)
    require([r[1] for r in code[at : at + 4]] == ['mov', 'lea', 'sub', 'push'], hex(va))
    slot = code[at][2].split(', ')[1]
    base = code[at + 1][2].split(', ')[1]
    writes = [j for j, (_, ins, args) in enumerate(code[:at]) if ins == 'mov' and args.startswith(slot + ', ')]
    start = writes.pop(0)
    require(code[start - 1][1] == 'lea' and code[start - 1][2].endswith(base), 'cursor init ' + hex(va))
    fields = []
    for j in writes:
        size = cursor_add(code, j)
        if isinstance(size, int):
            args = push_args(code, j - 4, 3)
            require(
                code[j - 4][1:] == ('call', COPY) and len(args) == 3 and integer(args[2]) == size,
                'copy/advance mismatch: ' + hex(code[j][0]),
            )
        fields.append(size)
    # Show branch-sensitive copies as a trace. Do not sum both arms, or assume a loop runs once.
    conditional, loop = set(), set()
    for j in range(start, ix):
        va_j, ins, target = code[j]
        if not ins.startswith('j') or integer(target) is None:
            continue
        t = integer(target)
        for k, w in enumerate(writes):
            if va_j < code[w][0] < t <= va:
                conditional.add(k)
            if t <= code[w][0] < va_j:
                loop.add(k)
    length = None
    if not conditional and not loop and all(isinstance(s, int) for s in fields):
        length = sum(fields)
    trace = compress(
        ('↻' if k in loop else '?' if k in conditional else '') + str(s) for k, s in enumerate(fields)
    )
    options = correlated_paths(c, fn, op, code, start, ix, writes, fields)
    if fn == 0xA2A940 and op == 7072:
        # A2A9E6..A2AA3B is a constant-count copy loop with a single exit.
        block = [(ins, args) for pc, ins, args in code if 0xA2A9E6 <= pc <= 0xA2AA3B]
        counter = 'dword ptr [ebp - 0x2038]'
        require(
            block[:7]
            == [
                ('mov', counter + ', 0'),
                ('jmp', '0xa2aa01'),
                ('mov', 'ecx, ' + counter),
                ('add', 'ecx, 1'),
                ('mov', counter + ', ecx'),
                ('cmp', counter + ', 0xe'),
                ('jge', '0xa2aa3d'),
            ]
            and block[-1] == ('jmp', '0xa2a9f2')
            and loop == {0}
            and fields == [4] * 7,
            '7072 PE loop',
        )
        length = 14 * fields[0] + sum(fields[1:])
        alternatives = '4×14,4×6'
    else:
        alternatives = ''
    if options:
        if all(isinstance(x, int) for v in options for x in v):
            sizes = set(map(sum, options))
            if length is not None:
                require(sizes == {length}, 'path mismatch ' + hex(va))
            if len(sizes) == 1:
                length = next(iter(sizes))
        if conditional or len(options) > 1:
            alternatives = ' / '.join(sorted(compress(p) or '∅' for p in options))
    return Send(fn, va, dest, op, trace or '∅', length, alternatives=alternatives)


def send_sites(c, xrefs):
    rows = [describe_write(c, va, dest) for dest in (SEND, SECOND) for va in xrefs[dest]]
    labels = defaultdict(list)
    for i, line in enumerate(c.lines):
        m = re.search(r'\bsub_C6E(600|8E0)\((\w+), ', line)
        if m and line.startswith(' '):
            op = {'a1': 'arg', 'v8': 'queue'}.get(m[2]) or int(m[2])
            fn = c.fn(i)
            labels[fn, op].append((i, ida_length(c, fn, i)))
    # Hex-Rays reorders some blocks. Match groups by (function, ID, size), not line order alone.
    for row in sorted(rows, key=lambda r: (r.length is None, r.va)):
        if row.va in {0x6729B8, 0x6941E6, 0x6942C8, 0x7F9929}:
            continue
        bucket = labels[row.fn, row.op]
        pair = next((p for p in bucket if p[1] == row.length), bucket[0])
        bucket.remove(pair)
        row.line, size = pair
        if size is not None and row.length is not None:
            require(size == row.length, f'{row.line}: IDA={size} PE={row.length}')
            row.checked = True
    require(not any(labels.values()), 'unmatched IDA sends')
    require(len(xrefs[ERROR]) == len(xrefs[SEND]) - 1, 'report cross-check')
    for pc in xrefs[ERROR]:
        require(c.pe[pc - 5 - 0x400000 : pc - 0x400000] == b'\x68\x76\x7d\0\0', f'{pc:x}: report ID')
    return rows


@cache
def reads(c, fn, arg):
    """Find memcpy(…, cursor, width); cursor += width on *the packet argument*.

    Can miss inlined reads, pointer-to-pointer helpers, and second-level parsers.
    Returns physical order, not an assertion of unconditional execution.
    """
    code = c.asm(fn)
    argref = f'dword ptr [ebp + {4 * (arg + 1):#x}]' if arg > 1 else 'dword ptr [ebp + 8]'
    slots = set()
    for j, (_, ins, text) in enumerate(code[:-1]):
        if ins == 'mov' and text.endswith(', ' + argref):
            reg = text.split(', ')[0]
            _, following, assignment = code[j + 1]
            if (
                following == 'mov'
                and assignment.startswith('dword ptr [ebp - ')
                and assignment.endswith(', ' + reg)
            ):
                slots.add(assignment.split(', ')[0])
    events = []
    for j, (va, ins, addr) in enumerate(code):
        if (ins, addr) != ('call', COPY):
            continue
        args = push_args(code, j, 3)
        if len(args) != 3:
            continue
        # The second push (src) must be a load of the tracked pointer, not another local.
        at = next(
            (
                k
                for k in range(j - 1, max(-1, j - 25), -1)
                if code[k][1] == 'push' and sum(b == 'push' for _, b, _ in code[k:j]) == 2
            ),
            None,
        )
        if not at or code[at - 1][1] != 'mov':
            continue
        reg, _, slot = code[at - 1][2].partition(', ')
        if reg != args[1] or slot not in slots:
            continue
        size = integer(args[2])
        moved = next(
            (
                k
                for k in range(j + 2, min(len(code), j + 9))
                if code[k][1] == 'mov' and code[k][2].startswith(slot + ', ')
            ),
            None,
        )
        if size is not None and (not moved or cursor_add(code, moved) != size):
            size = f'~{size}'
        events.append((va, str(size or 'n')))
    # A loop marker is a local syntactic hint (direct backward edge only).
    loops = [
        (integer(target), pc)
        for pc, ins, target in code
        if ins.startswith('j') and integer(target) and fn <= integer(target) < pc
    ]
    return [(va, ('↻' if any(lo <= va < hi for lo, hi in loops) else '') + s) for va, s in events]
